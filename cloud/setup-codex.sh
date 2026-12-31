#!/bin/bash
set -euo pipefail
cd /workspace
python3 - <<'PY'
import json, shutil, subprocess, tempfile
from pathlib import Path
repos = {
    'mjewell/agent-config':'55b481aef2c6edb10ed0c9f5f354a1adcd57293c',
    'mjewell/context-packs':'18cb80ce77561cb62173c80ca5e58b3a896fbdb1',
    'mattpocock/skills':'558baad362af1352fb24c7998d758ba15ed8d581',
}
out = Path.home()/'.agents/skills'
out.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    skills = {}
    for repo, commit in repos.items():
        root = Path(tmp)/repo.split('/')[-1]
        def git(*args):
            subprocess.run(['git','-C',root,*args],check=True)
        root.mkdir()
        git('init','-q')
        git('fetch','-q','--depth=1',f'https://github.com/{repo}.git',commit)
        git('checkout','-q','--detach',commit)
        if repo == 'mattpocock/skills':
            paths = [root/p for p in json.loads((root/'.claude-plugin/plugin.json').read_text())['skills']]
        else:
            paths = list((root/'skills').iterdir())
        for path in paths:
            if not (path/'SKILL.md').is_file() or path.name in skills:
                raise RuntimeError(path)
            skills[path.name] = path
    if len(skills)!=33:
        raise RuntimeError(len(skills))
    for name, src in skills.items():
        dest = out/name
        if dest.exists() or dest.is_symlink():
            subprocess.run(['diff','-qr',src,dest],check=True)
        else:
            shutil.copytree(src,dest)
    print('Verified',len(skills),'skills in',out)
PY
