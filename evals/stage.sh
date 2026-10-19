#!/bin/sh
# Builds fixture/: the fake project in project/, with agent-config's core pack from the working tree installed the way a
# repo installs it, so each run sees the block a real repo gets. The pack sits inside the fixture, read in place by the
# import pack's path, since promptfoo copies the fixture elsewhere for each run and a folder beside it wouldn't come along.
set -e
cd "$(dirname "$0")"
rm -rf fixture
cp -R project fixture
mkdir -p fixture/agent-config/packs
cp -R ../packs/core fixture/agent-config/packs/core
../bin/context-packs --dir fixture
