Use the existing checkout. Each cloud task is isolated. Only create a Git worktree if the user requests one.

For workspace skills, check the installed files even if the skill picker is empty. Run this from /workspace to list each skill and its purpose.

```bash
python3 - <<'PY'
from pathlib import Path
root = Path.home() / ".agents/skills"
files = sorted(root.glob("*/SKILL.md"))
for file in files:
    print(file, file.read_text().split("---", 2)[1].strip())
if not files:
    raise SystemExit(f"No skills found in {root}. Check the environment install log.")
PY
```

When the user names a skill or the task matches its description, read the corresponding SKILL.md before using it. Resolve supporting files relative to that skill's directory. If a requested skill is missing, say which path you checked.
