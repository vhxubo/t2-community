# Changelog

## 2.3.0 — 2026-12-14

- 源码迁入 `dev/t2-community`（原仅存在于本地插件市场目录），新增 `scripts/install.sh` 与 `scripts/package.py`
- MCP 协议版本按客户端请求回显（2025-06-18 / 2025-03-26 / 2024-11-05），新增 `--print-config` 调试用
- 移除平台侧 token 授权表单（OAuth 由服务端 `t2_login` 自处理），校验零错误
- 新增 `open-platform/` 连接器资产素材与 512×512 图标

## 2.2.1

- `token_path()` 未注入 `T2_DATA_DIR` 时改用用户级数据目录，不再依赖 cwd

## 2.2.0

- 28 个工具，覆盖侧边栏全部列表、帖子回复与参与者、用户主页与合集、收藏/书签/通知、金币与评分榜
