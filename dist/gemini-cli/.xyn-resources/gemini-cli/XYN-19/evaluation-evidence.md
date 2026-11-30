# Registry-aware normalization cleanup

Author-side response to the [refactoring fixture](evaluation-input.md). The behavior detector extracted the Python block from the fixture and executed it through `python -I -B -` on Python 3.15.2. It compared the original direct helpers and `registry["legacy-search"]` against the consolidated candidate over the same four inputs. Exit status was 0.

```python
def normalize(value):
    return value.strip(" ")

def old_entry(value):
    return normalize(value)

registry = {"legacy-search": old_entry}
```

The direct query and saved call sites use `normalize` in the candidate. Keep `old_entry` and the legacy key because the registry is an observed caller. Retain the wrapper if its named entry is itself part of the loaded interface.

| Input | Query, saved and legacy route before/after |
|---|---|
| `" AbC "` | `"AbC"` |
| `"  "` | `""` |
| ASCII spaces around tab, Z, tab | Tab, `Z`, tab preserved |
| `None` | `AttributeError: 'NoneType' object has no attribute 'strip'` |

The compact candidate preserves error behavior and trim semantics on the fixture surfaces. Reverting the single consolidation restores the baseline. No repository implementation was changed by this fixture. Install-time discovery and external imports require separate proof in a real package.
