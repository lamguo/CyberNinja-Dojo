# Operations

## Diagnostic Artifact Management

### `--check-stale`

Check for stale diagnostic artifacts (artifacts from previous commits that are no longer current). Exits with code 1 if stale artifacts exceed the allowed threshold.

```bash
# Check if any stale artifacts exist (default: any stale = error)
python3 build.py --check-stale

# Allow up to 1 MB of stale artifacts
python3 build.py --check-stale --max-stale-bytes 1048576
```

This flag is read-only and does not delete any files. Use `--clean` to remove stale artifacts.

### `--max-stale-bytes <N>`

Maximum allowed bytes of stale diagnostic artifacts (default: 0). Only meaningful when used with `--check-stale`.
