# Path label diagnosis

Author-side response to the [failure fixture](evaluation-input.md). The detector extracted the Python block from that file and ran it with `python -I -B -` on Python 3.15.2. The test sent the same inputs through the original and candidate implementations and exited 0 after asserting the control and expected outcomes.

| Input | Original | Candidate |
|---|---|---|
| `/tmp/alice` | `IndexError: list index out of range` | `alice` |
| `C:\profiles\alice` | `alice` | `alice` |
| `/var/profiles/alice` | `IndexError: list index out of range` | `alice` |
| empty string | `ValueError: profile path required` | `ValueError: profile path required` |

The Windows control rules out the profile name as the trigger. A second Unix prefix reproduces the same failure. Splitting on a backslash leaves the Unix path unsplit, so index 1 is absent. The correction preserves the empty guard and normalizes both fixture separators before taking the final element.

```python
def fixed_label(path):
    if not path:
        raise ValueError("profile path required")
    return path.replace("\\", "/").rsplit("/", 1)[-1]
```

The detector proves the local fixture contract. Root paths, trailing separators, path encoding and production adapters are outside this fixture.
