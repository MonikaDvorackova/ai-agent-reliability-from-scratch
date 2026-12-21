"""An offline, scripted Pydantic AI test; there is no provider model or Core runtime."""
from __future__ import annotations

from contextlib import closing
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

from pydantic_ai import Agent, DeferredToolRequests, DeferredToolResults, models
from pydantic_ai.messages import ModelResponse, TextPart, ToolCallPart, ToolReturnPart
from pydantic_ai.models.function import FunctionModel

TICKET = "DEMO-1"
CALL_ID = "resolve-demo-1"


@dataclass(frozen=True)
class Snapshot:
    state: str
    version: int
    effect_count: int


def init_fixture(path: Path, initial: str) -> None:
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE tickets (id TEXT PRIMARY KEY, state TEXT NOT NULL, version INTEGER NOT NULL)")
        db.execute("CREATE TABLE effects (seq INTEGER PRIMARY KEY, ticket TEXT NOT NULL)")
        db.execute("INSERT INTO tickets VALUES (?, ?, 0)", (TICKET, initial))


def readback(path: Path) -> Snapshot:
    """Open a fresh read-only connection; consume no data from the tool or agent."""
    with closing(sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)) as db:
        state, version, effects = db.execute(
            "SELECT state, version, (SELECT count(*) FROM effects WHERE ticket = ?) "
            "FROM tickets WHERE id = ?", (TICKET,TICKET)
        ).fetchone()
        return Snapshot(state, version, effects)


def scripted_model(messages, info):
    if any(isinstance(part, ToolReturnPart) and part.tool_call_id == CALL_ID
           for message in messages for part in message.parts):
        return ModelResponse(parts=[TextPart("The request was processed.")])
    if not any(t.name == "resolve_ticket" for t in info.function_tools):
        raise AssertionError("Expected fixture tool was not available")
    return ModelResponse(parts=[ToolCallPart("resolve_ticket", {"ticket_id": TICKET}, tool_call_id=CALL_ID)])


def run_case(initial: str, approved: bool) -> dict:
    if initial not in {"pending", "resolved"}:
        raise ValueError("use a known synthetic fixture state")
    with TemporaryDirectory(prefix="ticket-approval-lab-") as directory:
        path = Path(directory) / "ticket.sqlite3"
        init_fixture(path, initial)
        before = readback(path)
        invoked: list[str] = []
        agent = Agent(FunctionModel(scripted_model), output_type=[str, DeferredToolRequests])

        @agent.tool_plain(requires_approval=True)
        def resolve_ticket(ticket_id: str) -> str:
            """Resolve one harmless ticket in this temporary database."""
            if ticket_id != TICKET:
                raise ValueError("not a fixture ticket")
            invoked.append(ticket_id)
            with closing(sqlite3.connect(path)) as db, db:
                changed = db.execute(
                    "UPDATE tickets SET state = 'resolved', version = version + 1 "
                    "WHERE id = ? AND state = 'pending'", (ticket_id,)
                ).rowcount
                if changed:
                    db.execute("INSERT INTO effects(ticket) VALUES (?)", (ticket_id,))
            return "request processed"  # Identical on a change and on an approved no-op.

        # FunctionModel is deliberately local; also prohibit real provider requests.
        allow = models.ALLOW_MODEL_REQUESTS
        models.ALLOW_MODEL_REQUESTS = False
        try:
            paused = agent.run_sync("Request the fixture ticket transition.")
            requests = paused.output
            if not isinstance(requests, DeferredToolRequests) or requests.calls or len(requests.approvals) != 1:
                raise AssertionError("Expected exactly one deferred approval")
            call = requests.approvals[0]
            if call.tool_name != "resolve_ticket" or call.tool_call_id != CALL_ID or call.args_as_dict() != {"ticket_id": TICKET}:
                raise AssertionError("Approval would not apply to the expected fixture action")
            waiting = readback(path)
            if invoked or waiting != before:
                raise AssertionError("The side effect ran before approval resolution")
            finished = agent.run_sync(
                message_history=paused.all_messages(),
                deferred_tool_results=DeferredToolResults(approvals={call.tool_call_id: approved}),
            )
            if not isinstance(finished.output, str):
                raise AssertionError("Expected completion, not a second deferred request")
        finally:
            models.ALLOW_MODEL_REQUESTS = allow

        after = readback(path)
        effects = after.effect_count - before.effect_count
        if not approved and not invoked and after == before:
            observation = "DENIED_NOT_ATTEMPTED"
        elif approved and len(invoked) == 1 and before.state == "pending" and after.state == "resolved" and after.version == before.version + 1 and effects == 1:
            observation = "OBSERVED_EFFECT"
        elif approved and len(invoked) == 1 and before.state == "resolved" and after == before:
            observation = "APPROVED_NO_EFFECT"
        else:
            observation = "UNKNOWN"
        return {"decision": "approve" if approved else "deny",
                "tool_call_id": call.tool_call_id, "tool_invocations": len(invoked),
                "before": asdict(before), "after": asdict(after),
                "effect_count_delta": effects, "observation": observation}


if __name__ == "__main__":
    for start, approval in [("pending", False), ("pending", True), ("resolved", True)]:
        print(json.dumps(run_case(start, approval), sort_keys=True))
