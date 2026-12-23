# Implementation and milestones

[Back to capstone dossier](README.md)

1. Review the current develop baseline, existing requirements and M2 evidence.
2. Trace each proposed review criterion to its existing requirement ID and verification artifact.
3. Repeat approved local tests in a controlled environment; do not advance coursework milestones through this documentation-only change.

Illustrative invariant, not an implementation or database concurrency guarantee; unexecuted here.

```python
def remaining_stock(on_hand, requested):
    assert 0 <= requested <= on_hand
    return on_hand - requested
```
