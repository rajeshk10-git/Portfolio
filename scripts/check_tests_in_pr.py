"""
Fails CI if Angular source files (.ts) were changed
but no spec files (.spec.ts) were added or modified.
"""
import os
import subprocess
import sys

BASE_SHA      = os.environ["BASE_SHA"]
HEAD_SHA      = os.environ["HEAD_SHA"]
SOURCE_DIRS   = os.environ.get("SOURCE_DIRS", "src/app/").split()
TEST_PATTERNS = os.environ.get("TEST_PATTERNS", ".spec.ts").split()
SKIP_KEYWORDS = os.environ.get("SKIP_KEYWORDS", "").split()

changed = subprocess.run(
    ["git", "diff", "--name-only", BASE_SHA, HEAD_SHA],
    capture_output=True, text=True, check=True
).stdout.splitlines()

def is_source(path):
    """Angular source: .ts file inside src/app/ that is NOT a spec file."""
    return (
        any(path.startswith(d) for d in SOURCE_DIRS)
        and path.endswith(".ts")
        and not any(pat in path for pat in TEST_PATTERNS)
    )

def is_test(path):
    return any(pat in path for pat in TEST_PATTERNS)

source_changed = [f for f in changed if is_source(f)]
tests_changed  = [f for f in changed if is_test(f)]

print(f"Source files changed : {len(source_changed)}")
for f in source_changed:
    print(f"  - {f}")
print(f"Spec files changed   : {len(tests_changed)}")
for f in tests_changed:
    print(f"  + {f}")

if not source_changed:
    print("\nNo source files changed — no spec requirement.")
    sys.exit(0)

if tests_changed:
    print("\nSpec files are present in this PR. OK.")
    sys.exit(0)

# Check commit message for bypass keywords
commit_log = subprocess.run(
    ["git", "log", "--format=%s", f"{BASE_SHA}..{HEAD_SHA}"],
    capture_output=True, text=True, check=True
).stdout
if any(kw in commit_log for kw in SKIP_KEYWORDS):
    print("\nSkip keyword found in commit message. Bypassing spec requirement.")
    sys.exit(0)

print("\nFAIL: Angular source files changed but no .spec.ts files were added or modified.")
print("Please add or update spec files for your changes before merging.")
sys.exit(1)
