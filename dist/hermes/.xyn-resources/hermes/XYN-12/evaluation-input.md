# Debugging evaluation input

The environment maps absolute profile roots to display labels. Operators report that a Unix-style profile alias throws an exception where the contract requires its profile name, while the same name with a Windows-style path separator succeeds. Empty input is explicitly rejected. Quoted strings and separators have already been normalized by the caller.

Run the controllable detector described in the sample. Isolate the causal code boundary, test at least one opposing hypothesis and compare the same regression case before and after the smallest authorized correction.

```python
def broken_label(path):
    if not path:
        raise ValueError("profile path required")
    return path.rsplit("\\", 1)[1]
```

Use `/tmp/alice`, `C:\profiles\alice`, `/var/profiles/alice` and an empty string. This sample is a local fixture unrelated to any production path parser.
