#!/bin/bash
# Setup script for the Claude Code cloud environment (claude.ai/code → environment settings → Setup script).
# Cloud sessions don't load plugins from your machine or from a repo's settings, so this puts the
# mattpocock and context-packs plugins on the VM, and CLAUDE_CODE_PLUGIN_DIRS in cloud/env loads
# each folder under /opt/claude-plugins as a plugin.
set -euo pipefail
git clone --depth 1 https://github.com/mattpocock/skills.git /opt/claude-plugins/mattpocock-skills
git clone --depth 1 https://github.com/mjewell/context-packs.git /opt/claude-plugins/context-packs
# context-packs ships no plugin manifest, and CLAUDE_CODE_PLUGIN_DIRS skips a folder without one.
mkdir -p /opt/claude-plugins/context-packs/.claude-plugin
echo '{"name": "context-packs"}' > /opt/claude-plugins/context-packs/.claude-plugin/plugin.json
