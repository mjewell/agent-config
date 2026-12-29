#!/bin/bash
# Setup script for the Claude Code cloud environment (claude.ai/code → environment settings → Setup script).
# Cloud sessions don't load plugins from your machine or from a repo's settings, so this puts the
# mattpocock, context-packs and agent-config plugins on the VM, and CLAUDE_CODE_PLUGIN_DIRS in cloud/env loads
# each folder under /opt/claude-plugins as a plugin.
set -euo pipefail
git clone --depth 1 https://github.com/mattpocock/skills.git /opt/claude-plugins/mattpocock-skills
git clone --depth 1 https://github.com/mjewell/context-packs.git /opt/claude-plugins/context-packs
git clone --depth 1 https://github.com/mjewell/agent-config.git /opt/claude-plugins/agent-config
# These two ship no plugin manifest, and CLAUDE_CODE_PLUGIN_DIRS skips a folder without one.
for name in context-packs agent-config; do
  mkdir -p "/opt/claude-plugins/$name/.claude-plugin"
  echo "{\"name\": \"$name\"}" > "/opt/claude-plugins/$name/.claude-plugin/plugin.json"
done
