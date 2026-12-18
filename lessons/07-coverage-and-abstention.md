# 07. Measure coverage as well as accuracy

**Question:** Is a cautious evaluator better, or is it just deciding fewer cases?

```bash
python -m agent_reliability.course coverage
```

Two policies score the same four synthetic cases with fixed ground truth. The
conservative policy abstains on two. The optimistic policy converts both
abstentions into success claims.

| Policy | Coverage | Accuracy on decided cases | False success claims |
| --- | ---: | ---: | ---: |
| Conservative | 2/4 | 2/2 | 0/1 |
| Optimistic | 4/4 | 3/4 | 1/3 |

A policy that never decides has zero coverage, not perfect accuracy. Where a
denominator is zero, the lab emits JSON `null`. These counts are an illustration,
not a performance estimate for an LLM or a deployed evaluator.

## Exercise: change the fallback

```python
from agent_reliability.advanced import score_decisions

result = score_decisions([(True, True), (False, False), (True, False), (False, False)])
print(result["coverage"], result["accuracy_when_decided"],
      result["false_successes"], result["success_claims"])
```

Expect `1.0 0.75 0 1`. Replacing abstentions with failure rather than success
keeps accuracy at 3/4 but misses a real success instead of claiming a false one.
Which error is more costly in a billing workflow? What could you measure on a
new set of examples to check that your conclusion transfers?

**Capstone:** Add one fixture that combines an intermittent observer with a lost
response. Write down the ground truth and the expected verdict before running
your code, then report coverage and errors separately.
