import assert from 'node:assert/strict';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { Inngest } from 'inngest';
import { InngestTestEngine } from '@inngest/test';
const client = new Inngest({id:'local-effect-fixture',isDev:true});
async function probe(writes, drift=false) {
  const dir=mkdtempSync(join(tmpdir(),'inngest-effect-'));
  const path=join(dir,'target.db');
  const change=(sql)=>{ const db=new DatabaseSync(path); try {db.exec(sql);} finally {db.close();} };
  const observe=()=>{ const db=new DatabaseSync(path,{readOnly:true}); try {return db.prepare('select status from ticket where id=1').get().status;} finally {db.close();} };
  try {
    change("create table ticket (id integer primary key,status text); insert into ticket values (1,'open');");
    let actionCalls=0;
    const fn=client.createFunction({id:'check-ticket',triggers:{event:'demo/check.ticket'}}, async ({step})=>{
      const receipt=await step.run('close-ticket',()=>{
        actionCalls++;
        if(writes) change("update ticket set status='closed' where id=1");
        return {accepted:true};
      });
      const observed=await step.run('read-target',observe);
      return {receipt,observed,verdict:observed==='closed'?'MATCH':'MISMATCH'};
    });
    const run=new InngestTestEngine({function:fn});
    const initial=await run.execute(); assert.ok(!initial.error);
    assert.equal(initial.result.verdict,writes?'MATCH':'MISMATCH'); assert.equal(actionCalls,1);
    if(drift) change("update ticket set status='open' where id=1");
    const replay=await new InngestTestEngine({function:fn}).execute({ steps:[{id:'close-ticket',handler:()=>initial.result.receipt}] });
    assert.ok(!replay.error); assert.equal(actionCalls,1);
    assert.equal(replay.result.verdict,writes&&!drift?'MATCH':'MISMATCH');
    return { runtime:'Inngest SDK test engine; mocked resumed step, real SQLite',initial:initial.result,replay:replay.result,actionCalls };
  } finally { rmSync(dir,{recursive:true,force:true}); }
}
console.log(JSON.stringify([await probe(false),await probe(true),await probe(true,true)],null,2));
