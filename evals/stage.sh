#!/bin/sh
# Builds fixture/: the fake project in project/, with agent-config's core pack installed from this working tree by its
# absolute path, so its rows still point at the pack from the copy promptfoo makes for each run. The path is this
# machine's, so it's written here rather than committed in project/.
set -e
cd "$(dirname "$0")"
rm -rf fixture
cp -R project fixture
mkdir -p fixture/context-packs/core
printf -- '---\nfrom: %s\npath: packs/core\n---\n' "$(cd .. && pwd)" > fixture/context-packs/core/pack.md
../bin/context-packs --dir fixture
