#!/usr/bin/env bash
set -euo pipefail
root="$HOME/.local/share/workspace-skills"
dest="$HOME/.agents/skills"
mkdir -p "$root" "$dest"
install_collection() {
  local repo="$1" rev="$2" dir="$root/$2" tmp src target
  if [[ ! -d "$dir" ]]; then
    tmp=$(mktemp -d "$root/fetch.XXXXXXXX")
    git -C "$tmp" init -q
    git -C "$tmp" fetch -q --depth=1 "https://github.com/$repo.git" "$rev"
    git -C "$tmp" checkout -q --detach "$rev"
    mv -T "$tmp" "$dir"
  fi
  test "$(git -C "$dir" rev-parse HEAD)" = "$rev"
  local paths=("$dir"/skills/*)
  if [[ "$repo" == mattpocock/skills ]]; then
    local list
    list=$(node -p "require(process.argv[1]).skills.join('\n')" "$dir/.claude-plugin/plugin.json")
    mapfile -t paths <<< "$list"
    paths=("${paths[@]/#/$dir/}")
  fi
  for src in "${paths[@]}"; do
    src=$(realpath "$src")
    [[ -d "$src" ]] || continue
    test -s "$src/SKILL.md"
    target="$dest/${src##*/}"
    if [[ -L "$target" && $(readlink "$target") == "$root/"* ]]; then
      ln -sfnT "$src" "$target"
    else
      ln -sT "$src" "$target"
    fi
  done
}
install_collection mattpocock/skills 558baad362af1352fb24c7998d758ba15ed8d581
install_collection mjewell/agent-config 55b481aef2c6edb10ed0c9f5f354a1adcd57293c
install_collection mjewell/context-packs 18cb80ce77561cb62173c80ca5e58b3a896fbdb1
cd /
npx --yes context-packs@0.13.0 --help >/dev/null
