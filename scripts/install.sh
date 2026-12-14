#!/usr/bin/env bash
# 把本目录（插件源码）安装/更新到 WorkBuddy 本地插件市场，并注册。
# 用法：bash scripts/install.sh
set -euo pipefail

SRC="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${WORKBUDDY_PLUGIN_DIR:-$HOME/.workbuddy/plugins/marketplaces/workbuddy-plugins-local/t2-community}"

echo "源:   $SRC"
echo "目标: $DEST"

mkdir -p "$DEST"
for item in .codebuddy-plugin mcp.json ai.workbuddy server skills docs README.md; do
  rm -rf "$DEST/$item"
  cp -r "$SRC/$item" "$DEST/$item"
done
find "$DEST" -type d -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null || true

REG=""
for base in "$HOME/AppData/Local/Programs/WorkBuddy/versions" "$HOME/.workbuddy/binaries"; do
  [ -d "$base" ] || continue
  found=$(find "$base" -name register_plugin.py -path "*plugin-creator*" 2>/dev/null | head -1 || true)
  [ -n "$found" ] && REG="$found" && break
done

if [ -n "$REG" ]; then
  PY=$(command -v python3 || command -v python || true)
  [ -n "$PY" ] || { echo "找不到 Python，无法自动注册。请手动运行 register_plugin.py" >&2; exit 1; }
  "$PY" "$REG" "$DEST"
else
  echo "未找到 register_plugin.py，请手动注册：" >&2
  echo "  python <WorkBuddy安装目录>/resources/plugins/workbuddy-builtin/skills/plugin-creator/scripts/register_plugin.py \"$DEST\"" >&2
fi

echo
echo "完成。重启 WorkBuddy 后生效；验证：问「看看 T2 热榜」。"
