#!/bin/bash
# Setup script for the Claude Code cloud environment (claude.ai/code → environment settings → Setup script).
# Cloud sessions don't load plugins from your machine or from a repo's settings, so this puts the
# mattpocock skills on the VM, and CLAUDE_CODE_PLUGIN_DIRS in cloud/env loads them from this path.
set -euo pipefail
git clone --depth 1 https://github.com/mattpocock/skills.git /opt/mattpocock-skills
