#!/usr/bin/env python3
"""打包发布物到 dist/。

用法：python scripts/package.py

产出：
  dist/t2-community-plugin-<version>.zip     WorkBuddy 插件包（离线分发/导入）
  dist/t2-community-connector-<version>.zip  开放平台「连接器」资产包（需企业主体才能提交）
"""

import json
import os
import shutil
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")

PLUGIN_ITEMS = [".codebuddy-plugin", "mcp.json", "ai.workbuddy", "server", "skills", "docs", "README.md"]


def version():
    with open(os.path.join(ROOT, ".codebuddy-plugin", "plugin.json"), encoding="utf-8") as f:
        return json.load(f)["version"]


def add_tree(zf, base_dir, items, prefix=""):
    for item in items:
        path = os.path.join(base_dir, item)
        if not os.path.exists(path):
            raise SystemExit("缺少必需文件：%s" % item)
        if os.path.isfile(path):
            zf.write(path, prefix + item)
            continue
        for cur, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for name in files:
                full = os.path.join(cur, name)
                rel = os.path.relpath(full, base_dir)
                zf.write(full, prefix + rel)


def build_plugin(ver):
    out = os.path.join(DIST, "t2-community-plugin-%s.zip" % ver)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        add_tree(zf, ROOT, PLUGIN_ITEMS)
    return out


def build_connector(ver):
    """按开放平台连接器规范组装：connector-meta.json + mcp.json + icon.svg + server + skills。"""
    src_meta = os.path.join(ROOT, "open-platform", "connector-meta.json")
    if not os.path.exists(src_meta):
        return None
    out = os.path.join(DIST, "t2-community-connector-%s.zip" % ver)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        meta = json.load(open(src_meta, encoding="utf-8"))
        meta["version"] = ver
        zf.writestr("connector-meta.json", json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
        zf.write(os.path.join(ROOT, "open-platform", "mcp.json"), "mcp.json")
        icon = os.path.join(ROOT, "ai.workbuddy", "assets", "icon.svg")
        if os.path.exists(icon):
            zf.write(icon, "icon.svg")
        zf.write(os.path.join(ROOT, "server", "t2_mcp.py"), "server/t2_mcp.py")
        add_tree(zf, ROOT, ["skills"])
    return out


def main():
    os.makedirs(DIST, exist_ok=True)
    ver = version()
    for builder in (build_plugin, build_connector):
        path = builder(ver)
        if not path:
            print("跳过（缺少 open-platform 素材）")
            continue
        size = os.path.getsize(path)
        print("%s  %d bytes (%.1f KB)" % (os.path.relpath(path, ROOT), size, size / 1024))
        with zipfile.ZipFile(path) as zf:
            for name in zf.namelist():
                print("  " + name)


if __name__ == "__main__":
    main()
