"""Count operations rather than delivered observation rows; synthetic data only."""
import io
import unittest
import polars as pl
from polars.testing import assert_frame_equal

SCHEMA={"event_id":pl.String,"operation_id":pl.String,"verdict":pl.String,"effect":pl.String}
FIXTURE='''{"event_id":"e1","operation_id":"opA","verdict":"ALLOW","effect":"CHANGED"}
{"event_id":"e1","operation_id":"opA","verdict":"ALLOW","effect":"CHANGED"}
{"event_id":"e2","operation_id":"opB","verdict":"ALLOW","effect":null}
{"event_id":"e3","operation_id":"opC","verdict":"ALLOW","effect":"UNCHANGED"}
{"event_id":"e4","operation_id":"opD","verdict":"DENY","effect":"NOT_ATTEMPTED"}'''

def count_by_ops(rows):
    if rows.schema != SCHEMA: raise ValueError("unexpected schema")
    for field in ("event_id","operation_id","verdict"):
        if rows[field].null_count(): raise ValueError(f"{field} must be present")
    if rows.filter(~pl.col("verdict").is_in(["ALLOW","DENY"])).height:
        raise ValueError("unrecognized verdict")
    rows=rows.with_columns(pl.col("effect").fill_null("UNKNOWN"))
    if rows.filter(~pl.col("effect").is_in(["CHANGED","UNCHANGED","UNKNOWN","NOT_ATTEMPTED"])).height:
        raise ValueError("unrecognized observation")
    same_event=rows.unique()
    if same_event["event_id"].n_unique()!=same_event.height:
        raise ValueError("event ID reused with different content")
    conflicts=same_event.group_by("operation_id").agg(pl.struct("verdict","effect").n_unique().alias("v"))
    if conflicts.filter(pl.col("v")!=1).height: raise ValueError("conflicting observations need reconciliation")
    return (same_event.unique(subset=["operation_id"]).group_by(["verdict","effect"])
              .len(name="operations").sort("verdict","effect"))

class AuditCount(unittest.TestCase):
    def setUp(self): self.raw=pl.read_ndjson(io.BytesIO(FIXTURE.encode()),schema=SCHEMA)
    def test_duplicates_and_null(self):
        expected=pl.DataFrame({"verdict":["ALLOW","ALLOW","ALLOW","DENY"],
            "effect":["CHANGED","UNCHANGED","UNKNOWN","NOT_ATTEMPTED"],"operations":[1,1,1,1]},
            schema={"verdict":pl.String,"effect":pl.String,"operations":pl.UInt32})
        assert_frame_equal(count_by_ops(self.raw),expected)
        self.assertEqual(self.raw.height,5)
    def test_conflict_for_same_operation(self):
        bad=pl.DataFrame({"event_id":["e5"],"operation_id":["opA"],"verdict":["ALLOW"],"effect":["UNCHANGED"]},schema=SCHEMA)
        with self.assertRaisesRegex(ValueError,"conflicting observations"): count_by_ops(pl.concat([self.raw,bad]))
    def test_event_id_reused_with_different_content(self):
        bad=pl.DataFrame({"event_id":["e1"],"operation_id":["opZ"],"verdict":["ALLOW"],"effect":["CHANGED"]},schema=SCHEMA)
        with self.assertRaisesRegex(ValueError,"event ID reused"): count_by_ops(pl.concat([self.raw,bad]))
if __name__=="__main__":
    print(count_by_ops(pl.read_ndjson(io.BytesIO(FIXTURE.encode()),schema=SCHEMA)),flush=True)
    unittest.main()
