# t2-community

[![GitHub](https://img.shields.io/badge/GitHub-vhxubo%2Ft2--community-181717?logo=github)](https://github.com/vhxubo/t2-community)

WorkBuddy 插件：在 WorkBuddy 里浏览 2libra（T2）社区。一个连接器（本地 stdio MCP，28 个工具）+ 一个技能（`t2-reader`），内置 OAuth PKCE 登录。

本目录是**插件源码**（源）；`~/.workbuddy/plugins/marketplaces/workbuddy-plugins-local/t2-community/` 是安装出来的副本。改代码只改这里，然后跑安装脚本。

使用者文档见 [`docs/plugin-usage.md`](docs/plugin-usage.md)，工具清单见 [`docs/tools.md`](docs/tools.md)。

## 目录

```
t2-community/
├── .codebuddy-plugin/plugin.json   插件清单（name / version / 展示名 / 连接器声明）
├── mcp.json                        连接器运行配置（stdio，用 ${PLUGIN_ROOT} / ${PLUGIN_DATA}）
├── ai.workbuddy/assets/icon.svg    插件图标
├── server/t2_mcp.py                MCP 服务（纯标准库，28 个工具）
├── skills/t2-reader/SKILL.md       技能说明（何时调哪个工具、输出要求）
├── docs/
│   ├── plugin-usage.md             安装步骤、侧边栏对照、数据边界
│   └── tools.md                    工具清单与参数
├── open-platform/                  开放平台「连接器」资产素材（connector-meta.json + mcp.json + 512 图标）
├── scripts/
│   ├── install.sh                  安装/更新到本地插件市场并注册
│   └── package.py                  打包 dist/*.zip
├── CHANGELOG.md
└── LICENSE (MIT)
```

## 开发循环

```bash
# 1. 改 .codebuddy-plugin/plugin.json 的 version（必须递增）
# 2. 安装到本地市场并注册
bash scripts/install.sh
# 3. 重启 WorkBuddy，问「看看 T2 热榜」验证
```

`install.sh` 覆盖目标目录后自动找 `register_plugin.py` 注册。等价的注册命令：

```bash
python "<WorkBuddy安装目录>/resources/plugins/workbuddy-builtin/skills/plugin-creator/scripts/register_plugin.py" \
  "$HOME/.workbuddy/plugins/marketplaces/workbuddy-plugins-local/t2-community"
```

清单校验：

```bash
python "<WorkBuddy安装目录>/resources/plugins/workbuddy-builtin/skills/plugin-creator/scripts/validate_plugin.py" .
```

## 打包

```bash
python scripts/package.py
```

| 产物 | 用途 |
| --- | --- |
| `dist/t2-community-plugin-<ver>.zip` | 离线分发 / 插件面板导入（根为 `.codebuddy-plugin/plugin.json`） |
| `dist/t2-community-connector-<ver>.zip` | 开放平台「连接器」资产（根为 `connector-meta.json`） |

## 上架状态

| 渠道 | 状态 |
| --- | --- |
| 本地插件市场 `workbuddy-plugins-local` | 可用 |
| 开放平台「连接器」 | **个人主体不支持**，需企业/组织机构主体 |
| 开放平台「技能」 | 个人主体可发；只读 + 可选登录的技能包与本项目共用同一套 API 逻辑，单独维护 |

## 与 dev/t2-mcp 的关系

[t2-mcp](https://github.com/vhxubo/t2-mcp) 是客户端无关版本（Claude Desktop / Cursor / VS Code / 终端 CLI 都能用）；本项目是它的 WorkBuddy 封装，服务端同源，差异在清单、`${PLUGIN_ROOT}` 变量与技能目录格式。改 API 逻辑时两边同步。

## 登录与凭证

- 公开客户端 `client_id` 内置（`e3cf9b14c5104d85af2c2b2a8ce2da36`，无 secret），使用者无需配置
- 回调 `http://127.0.0.1:9999/cb`，需已登记在 2libra OAuth 应用的重定向 URI 列表
- 令牌 Windows DPAPI 加密存插件数据目录 `t2_tokens.bin`，不上传

## 数据边界

保留作者昵称与原文链接；禁止批量存档、站外镜像、转售或用于模型训练。T2 为第三方独立客户端，与社区运营方无隶属或合作关系。

## License

MIT
