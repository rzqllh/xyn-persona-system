# Refactoring evaluation input

The sample service has two helpers that both trim ASCII spaces, preserve case and convert whitespace-only input into an empty string. It also has an `old_entry` handler that is invoked only through a plugin registry. A new requirement asks for a maintenance cleanup with preserved behavior. Separate unused candidates from registry callers and show before and after proof for a small consolidation. Invalid input must continue to raise `AttributeError`.

```python
def normalize_query(value):
    return value.strip(" ")

def normalize_saved(value):
    return value.strip(" ")

def old_entry(value):
    return normalize_saved(value)

registry = {"legacy-search": old_entry}
```

Compare expected outputs under both direct helpers and the legacy entry, including tabs, whitespace-only text and an invalid value. Fixtures model only this local surface.
