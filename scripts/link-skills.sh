#!/usr/bin/env bash
set -euo pipefail
# Dev-only personal links. Optional skill names select a subset; --dest may repeat for isolated checks.
SKILLS_SOURCE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
exec python3 - "$SKILLS_SOURCE_DIR" "$@" <<'PY'
from pathlib import Path
import sys
repo=Path(sys.argv[1]).resolve()
args=iter(sys.argv[2:]); destinations=[]; names=[]
for arg in args:
    if arg=='--dest':
        value=next(args,None)
        if not value: raise SystemExit('--dest requires a path')
        destinations.append(Path(value).expanduser())
    elif arg.startswith('-'): raise SystemExit('unknown option: '+arg)
    else: names.append(arg)
if not names: names=sorted(p.parent.name for p in repo.glob('*/SKILL.md'))
if len(names)!=len(set(names)): raise SystemExit('duplicate skill selection')
if not destinations: destinations=[Path.home()/'.claude/skills',Path.home()/'.agents/skills']
links=[]
for name in names:
    source=repo/name
    if Path(name).name!=name or not (source/'SKILL.md').is_file(): raise SystemExit('unknown skill: '+name)
    for destination in destinations:
        if destination.resolve().is_relative_to(repo): raise SystemExit('destination must not resolve into the source repository: '+str(destination))
        target=destination/name
        if target.is_symlink() and target.resolve()==source: continue
        if target.exists() or target.is_symlink(): raise SystemExit('preserving existing skill; resolve collision before linking: '+str(target))
        links.append((target,source))
# Check every collision before creating any links. Never delete or overwrite a skill.
for target,source in links:
    target.parent.mkdir(parents=True,exist_ok=True)
    target.symlink_to(source,target_is_directory=True)
    print(f'linked {target.name} -> {source} ({target.parent})')
print(f'{len(links)} links created; existing matching links preserved')
PY
