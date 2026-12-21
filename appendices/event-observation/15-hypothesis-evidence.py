"""Stateful exercise for a synthetic observer; not a test of AIGov Core."""
from hypothesis import settings, strategies as st
from hypothesis.stateful import RuleBasedStateMachine, invariant, rule

def report(events):
    grouped={}
    for operation,observation in events:
        grouped.setdefault(operation,set()).add(observation)
    return {k:"UNKNOWN" if values=={None} else next(iter(values-{None}))
            for k,values in grouped.items() if len(values-{None})<=1}, {
            k for k,values in grouped.items() if len(values-{None})>1}

class EvidenceMachine(RuleBasedStateMachine):
    def __init__(self):
        super().__init__()
        self.events=[]
        self.latest={}
    @rule(op=st.integers(1,8), value=st.sampled_from([None,"CHANGED","UNCHANGED"]))
    def observe(self, op, value):
        self.events.append((op,value))
        self.latest.setdefault(op,set())
        if value is not None: self.latest[op].add(value)
    @rule()
    def replay_deliveries(self):
        self.events+=self.events[:5]
    @invariant()
    def dedup_and_uncertainty(self):
        known,conflicts=report(self.events)
        assert set(known)|conflicts==set(self.latest)
        assert not set(known)&conflicts
        assert report(list(dict.fromkeys(self.events)))==(known,conflicts)
        for k,values in self.latest.items():
            if not values: assert known[k]=="UNKNOWN"
            elif len(values)==1: assert known[k] in values
            else: assert k in conflicts
TestEvidenceMachine=EvidenceMachine.TestCase
TestEvidenceMachine.settings=settings(max_examples=150,stateful_step_count=40,derandomize=True,deadline=None)
if __name__=="__main__":
    import unittest
    unittest.main()
