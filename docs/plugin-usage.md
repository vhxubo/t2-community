# T2 Community 插件 · 使用与安装说明

T2 = Third Party 社区客户端。在 WorkBuddy 中浏览社区的侧边栏全部列表：首页（含节点筛选）、今日/近期热议、新发表、最新评论、社区讨论、动态、评分榜、节点与热门标签，并支持可选的 OAuth PKCE 登录。品牌名统一用 `t2`（与 `t2-desktop`、`t2-web-extension` 同一家族），项目主页：`https://vhxubo.com`。

## 组成

- 连接器 `t2`：本地 stdio MCP 服务（`server/t2_mcp.py`，Python 3，无第三方依赖）
- 技能 `t2-reader`：规定何时调用哪些工具，以及展示内容的合规要求
- OAuth 公开客户端 ID 与回环重定向 URI 内置在服务端常量中，**使用者无需配置**；不携带 `client_secret`
- 令牌使用 Windows DPAPI 加密保存在插件数据目录的 `t2_tokens.bin`

## 安装步骤

1. **安装依赖**：本机需有 Python 3，并已加入 `PATH`。运行 `python --version` 确认。
2. **解压插件包**：放到插件市场目录：
   ```
   ~/.workbuddy/plugins/marketplaces/workbuddy-plugins-local/t2-community/
   ```
   目录内应直接包含 `mcp.json`，不要多套一层。
3. **注册插件**：通过 WorkBuddy 插件面板导入，或运行注册脚本：
   ```
   python <WorkBuddy 安装目录>/resources/plugins/workbuddy-builtin/skills/plugin-creator/scripts/register_plugin.py <插件目录>
   ```
4. **重启 WorkBuddy**，使连接器与技能生效。
5. **验证**：问一句“看看 T2 热榜”。能返回帖子列表即安装成功。
6. **（可选）登录**：说“登录 T2”“登录 2libra”“授权 2libra”。`t2_login` 立刻返回 `authorization_url`（不阻塞），把链接发给用户在浏览器确认，随后 `t2_login_status` 查结果、`t2_me` 验证身份。只读公开内容无需登录。

## 内置授权配置（维护者说明）

- `CLIENT_ID`：`e3cf9b14c5104d85af2c2b2a8ce2da36`，来自 T2 家族的公开客户端，可公开、无 secret。
- `REDIRECT_URI`：`http://127.0.0.1:9999/cb`，本机回环地址。
- `SCOPES`：默认 `read profile read:me`（`read:me` 供侧边栏「动态」使用）。评分榜等经济类读端点需 `read:economy`，由 `t2_login(scopes="read:economy")` 按需补充，不默认申请。
- 若 OAuth 应用后台未登记该回环地址，维护者需先到「设置 → OAuth 应用」把它加入重定向 URI 列表（一个应用可登记多个回调地址）。**这是发布前的一次性维护动作，使用者永远不用填配置。**
- 数据 API 仍使用社区官方域名 `https://2libra.com/api`，这是功能依赖，不属于品牌展示；对外名称、文档与链接统一用 T2 / `vhxubo.com`。

## 数据边界

- 展示内容必须保留作者昵称与原文链接。
- 禁止批量存档、站外镜像、转售或用于模型训练。
- T2 为第三方独立客户端，与社区运营方无隶属或合作关系。

## 侧边栏列表浏览（对齐 t2-desktop 主窗口）

侧边栏每个入口都有一个对应工具；`t2_sidebar` 会返回同一份对照表。

| 侧边栏入口 | 工具 | 关键参数 | 登录 |
| --- | --- | --- | --- |
| 首页 | `t2_home_topics` | `parent_slug` / `node_id` / `sort=value|latest` / `page` / `limit≤100` | 否 |
| 今日热议 | `t2_hot_topics` | `period=24h` | 否 |
| 近期热议 | `t2_hot_topics` | `period=7d` | 否 |
| 新发表 | `t2_latest_topics` | `page` / `limit≤50` | 否 |
| 最新评论 | `t2_latest_comments` | `limit≤50`（服务端不翻页） | 否 |
| 社区讨论 | `t2_community_topics` | `page` / `limit≤100` | 否 |
| 动态 | `t2_following_timeline` | `page` / `limit≤50` | 是（`read:me`） |
| 评分榜 | `t2_scores`、`t2_score_categories` | `sort=all|high|low`、`category`、`limit≤30` | 需 `read:economy` |
| 节点 | `t2_nodes` | `parent` / `page` / `limit≤50` | 否 |

列表返回值统一为 `{tab, items, count, total, page, limit, total_pages, has_more, disclaimer}`；帖子行带 `author` / `node` / `tags` / `comment_count` / `last_replied_by` / `url`，评论行带 `excerpt` / `floor` / `post_title` / `post_short_id` / `url`，评分行带 `target` / `score` / `category` / `url`。

草稿箱与稍后再看是桌面端本地数据，没有服务端接口，插件不暴露。

## 更多只读能力（同样对齐 t2-desktop）

| 分组 | 工具 | 说明 |
| --- | --- | --- |
| 帖子讨论 | `t2_topic_replies`、`t2_topic_participants`、`t2_topic_extra` | 回复（含置顶、`flat` 楼中楼）、参与者名单、投票结果/竞猜/金币池/付费墙/竞拍 |
| 用户与合集 | `t2_user`、`t2_collection_topics` | `kind=profile/about/topics/replies/collections/badges/equipped_badges`；合集内帖子 |
| 我的（需 `read:me`） | `t2_me_lists`、`t2_me_notifications`、`t2_me_follows` | 收藏/书签/我的帖子/我的合集、通知与未读分项、关注与粉丝 |
| 金币（需 `read:economy`） | `t2_coins` | `balance`/`transactions`/`ranking`/`sign`/`redeem_codes` |
| 元数据 | `t2_meta` | 守护者名单、表情表 |

`t2_topic_extra` 的投票/竞猜/付费墙字段随站点迭代变化，按接口原样返回；单块失败只影响该块（带 `error` 说明）。

## 可用的 MCP 工具

完整清单（参数、权限、返回字段、桌面端对应）见 [docs/tools.md](docs/tools.md)。

`t2_login`、`t2_login_status`、`t2_logout`、`t2_me`、`t2_sidebar`、`t2_home_topics`、`t2_hot_topics`、`t2_latest_topics`、`t2_latest_comments`、`t2_community_topics`、`t2_following_timeline`、`t2_scores`、`t2_score_categories`、`t2_list_topics`、`t2_topic_detail`、`t2_topic_replies`、`t2_topic_participants`、`t2_topic_extra`、`t2_user`、`t2_collection_topics`、`t2_me_lists`、`t2_me_notifications`、`t2_me_follows`、`t2_coins`、`t2_meta`、`t2_hot_tags`、`t2_nodes`、`t2_search`。

## 常见问题

**Q：WorkBuddy 里看不到插件？**
确认解压路径与目录名正确，且 `marketplace.json` 已由注册脚本写入。重启 WorkBuddy 后重试。

**Q：提示找不到 `python`？**
安装 Python 3 并加入 `PATH`，或在 `mcp.json` 的 `command` 中改用本机 Python 绝对路径。

**Q：接口返回 403 / Unexpected response shape？**
服务端会拒绝默认 User-Agent。代码已内置 `T2-WorkBuddy-Connector/2.1 (+https://vhxubo.com)`，不要删除 `http_json` 里的 `User-Agent` 头。

**Q：换令牌报 `public client 不应携带 client_secret`？**
本插件是公开客户端，绝不传 secret。若服务端认为该 client 是机密客户端，需在后台另建公开客户端并更新内置 `CLIENT_ID`。

**Q：浏览器授权后一直等待 / 超时？**
确认回环回调 `http://127.0.0.1:9999/cb` 已在 OAuth 应用后台登记，且 180 秒内完成浏览器授权。

**Q：出现 429 限流？**
降低调用频率。搜索接口单独限流（匿名 5 次/分、登录 20 次/分）；不要并发拉取列表。

**Q：登录状态保存在哪，如何退出？**
令牌加密保存在插件数据目录的 `t2_tokens.bin`。说“退出 T2 登录”即可清除。

**Q：读帖子详情会计数吗？**
默认不携带令牌（`anonymous=true`），不会计入浏览量和阅读活跃度；仅显式要求时才会计数。

**Q：能看到私人内容吗？**
只能读到授权范围内的内容：默认 `read profile read:me`，即本人身份与「动态」；通知、收藏、金币等其它私有数据不读取。评分榜需额外授权 `read:economy`。
