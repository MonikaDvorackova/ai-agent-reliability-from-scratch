"""Educational approval and observation boundary; not a production security gate."""
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
import json
from typing import Protocol

@dataclass(frozen=True)
class Action:
    action_id: str
    key: str
    value: str

    def digest(self) -> str:
        # Fixed typed schema; not a general-purpose canonical JSON standard.
        return sha256(json.dumps([self.action_id, self.key, self.value],
                                 ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()

@dataclass(frozen=True)
class Approval:
    action_digest: str
    allowed: bool

class Outcome(str, Enum):
    BLOCKED = "blocked"
    VERIFIED = "verified"
    NOT_VERIFIED = "not_verified"
    UNKNOWN = "unknown"
    ALREADY_SATISFIED = "already_satisfied"

class Store(Protocol):
    def write(self, key: str, value: str) -> None: ...
    def read(self, key: str) -> str | None: ...

class MemoryStore:
    """Controlled fake environment, with explicit fault injection."""
    def __init__(self, mode: str = "normal"):
        if mode not in {"normal", "no_op", "wrong_value", "read_failure", "raise_after_write"}:
            raise ValueError("unknown fault mode")
        self.mode = mode
        self.values: dict[str, str] = {}
        self.write_calls = 0

    def read(self, key: str) -> str | None:
        if self.mode == "read_failure" and self.write_calls:
            raise OSError("observer unavailable")
        return self.values.get(key)

    def write(self, key: str, value: str) -> None:
        self.write_calls += 1
        if self.mode == "no_op":
            return
        self.values[key] = value if self.mode != "wrong_value" else value + "!"
        if self.mode == "raise_after_write":
            raise OSError("response lost after writing")

@dataclass(frozen=True)
class Result:
    outcome: Outcome
    tool_reported_success: bool | None
    before: str | None = None
    after: str | None = None

def run(action: Action, approval: Approval, store: Store) -> Result:
    if not approval.allowed or approval.action_digest != action.digest():
        return Result(Outcome.BLOCKED, None)
    try:
        before = store.read(action.key)
    except Exception:
        return Result(Outcome.UNKNOWN, None)
    if before == action.value:
        return Result(Outcome.ALREADY_SATISFIED, None, before, before)
    try:
        store.write(action.key, action.value)
        success = True
    except Exception:
        # An error response does not imply the external write failed.
        success = False
    try:
        after = store.read(action.key)
    except Exception:
        return Result(Outcome.UNKNOWN, success, before)
    outcome = Outcome.VERIFIED if after == action.value else Outcome.NOT_VERIFIED
    return Result(outcome, success, before, after)
