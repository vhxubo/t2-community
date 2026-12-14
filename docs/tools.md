# T2 连接器工具清单（v2.2.0）

28 个只读工具，覆盖 t2-desktop 主窗口的侧边栏列表，以及帖子、用户、合集、个人内容与金币的读取。写入类操作（发帖、评论、投票、关注、打赏等）不开放。

数据来自社区开放 API v1（`https://2libra.com/api`），连接器为本地 stdio MCP 服务（`server/t2_mcp.py`）。

## 分组总览

| 分组 | 工具数 | 工具 |
| --- | --- | --- |
| 认证与身份 | 4 | `t2_login`、`t2_login_status`、`t2_logout`、`t2_me` |
| 发现入口 | 1 | `t2_sidebar` |
| 侧边栏列表 | 9 | `t2_home_topics`、`t2_hot_topics`、`t2_latest_topics`、`t2_latest_comments`、`t2_community_topics`、`t2_following_timeline`、`t2_scores`、`t2_score_categories`、`t2_list_topics` |
| 帖子深化 | 4 | `t2_topic_detail`、`t2_topic_replies`、`t2_topic_participants`、`t2_topic_extra` |
| 用户与合集 | 2 | `t2_user`、`t2_collection_topics` |
| 我的 | 3 | `t2_me_lists`、`t2_me_notifications`、`t2_me_follows` |
| 金币 | 1 | `t2_coins` |
| 元数据与检索 | 4 | `t2_nodes`、`t2_hot_tags`、`t2_meta`、`t2_search` |

## 通用约定

- **权限**：`公开` 匿名可读；`登录` 需 `read:me` 令牌（`t2_login` 默认申请）；`read:economy` 需用 `t2_login(scopes="read:economy")` 补授权。
- **分页返回**：列表统一为 `{tab, items, count, total, page, limit, total_pages, has_more, timezone, disclaimer}`；`has_more` 为真时把 `page+1` 再调一次即可。
- **时间**：`created_at` 等为 UTC ISO 字符串；`*_local` 为北京时间（UTC+8）。日期筛选参数（`start_date` / `end_date`）按东八区自然日解释。
- **行字段**：帖子行有 `short_id/title/author/node/tags/comment_count/last_replied_by/url`；评论行有 `excerpt/floor/post_short_id/url`；评分行有 `target/score/category`；通知行有 `type/actor/title/excerpt/url`。
- **展示合规**：每条内容都带原作者与原文 `url`，展示时保留；`disclaimer` 需一并呈现。禁止批量存档、站外镜像、转售或用于训练。
- **错误**：`insufficient_scope` 会指出缺少的 scope 与补授权方式；`401` 在未登录时提示先 `t2_login`；`429` 按 `retry_after` 退避，不要并发重试。
- **组合调用**：`t2_sidebar` 返回入口对照表；`t2_nodes` 的 `id` 用于 `t2_home_topics.node_id`，`slug` 用于 `parent_slug`。

## 权限矩阵

| 权限 | 工具 |
| --- | --- |
| 公开（匿名可读） | `t2_login`、`t2_login_status`、`t2_logout`、`t2_sidebar`、`t2_home_topics`、`t2_hot_topics`、`t2_latest_topics`、`t2_latest_comments`、`t2_community_topics`、`t2_list_topics`、`t2_topic_detail`、`t2_topic_replies`、`t2_topic_participants`、`t2_topic_extra`、`t2_user`、`t2_collection_topics`、`t2_nodes`、`t2_hot_tags`、`t2_meta`、`t2_search` |
| 登录（`read:me`） | `t2_me`、`t2_following_timeline`、`t2_me_lists`、`t2_me_notifications`、`t2_me_follows` |
| `read:economy` | `t2_scores`、`t2_score_categories`、`t2_coins` |

## 常用组合

| 目标 | 调用顺序 |
| --- | --- |
| 逛一圈社区 | `t2_sidebar` → `t2_home_topics(limit=5)` → `t2_topic_detail(short_id)` → `t2_topic_replies(short_id)` |
| 看某个人 | `t2_user(username, kind="profile")` → `t2_user(username, kind="topics")` → `t2_collection_topics(collection_id)` |
| 处理我的消息 | `t2_me_notifications(unread_only=true)` → `t2_me_lists(kind="favorites")` → `t2_following_timeline` |
| 筛节点 | `t2_nodes(parent=slug)` → `t2_home_topics(parent_slug=slug)` 或 `t2_home_topics(node_id=uuid)` |

## 认证与身份

登录、登出与连通性验证。匿名只读不需要它们。

### `t2_login`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 无必填 |
| 返回 | authorization_url + scope + 过期秒数 |
| 桌面端对应 | 账号菜单 → 登录 |

发起 OAuth PKCE 授权，立即返回链接、不阻塞。默认申请 read profile read:me；scopes 可追加 read:economy。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `scopes` | string | — | — | 否 |

### `t2_login_status`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 无必填 |
| 返回 | status / authorization_url / expires_in / error |
| 桌面端对应 | — |

查询授权进度：pending / authorized / expired / error。授权完成后先用它确认，再 t2_me。

_无参数_

### `t2_logout`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 无必填 |
| 返回 | logged_out |
| 桌面端对应 | 账号菜单 → 退出 |

清除本机令牌。

_无参数_

### `t2_me`

| 项 | 内容 |
| --- | --- |
| 权限 | 登录 |
| 参数 | 无必填 |
| 返回 | 账号资料 |
| 桌面端对应 | 账号菜单 |

读取当前授权用户身份，用于连通性验证。

_无参数_

## 发现入口

不知道用哪个工具时先问它。

### `t2_sidebar`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 无必填 |
| 返回 | tabs / more / note |
| 桌面端对应 | 侧边栏 |

返回侧边栏入口与工具、参数、是否需要登录的对照表，另附扩展能力分组。

_无参数_

## 侧边栏列表

与 t2-desktop 主窗口侧边栏一一对应。

### `t2_home_topics`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 无必填 |
| 返回 | 帖子列表（author / node / tags / url） |
| 桌面端对应 | 首页 |

首页：默认全部节点、价值优先；按 parent_slug 或 node_id 筛选，sort=value|latest。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `parent_slug` | string | — | — | 否 |
| `node_id` | string | — | — | 否 |
| `sort` | string | value | value / latest | 否 |
| `page` | integer | 1 | ≥1 | 否 |
| `limit` | integer | 50 | 1–100 | 否 |

### `t2_hot_topics`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 无必填 |
| 返回 | 帖子列表 |
| 桌面端对应 | 今日热议 / 近期热议 |

period=24h 为「今日热议」，period=7d 为「近期热议」。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `period` | string | 24h | 24h / 7d | 否 |
| `page` | integer | 1 | ≥1 | 否 |
| `limit` | integer | 50 | 1–50 | 否 |

### `t2_latest_topics`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 无必填 |
| 返回 | 帖子列表 |
| 桌面端对应 | 新发表 |

按发布时间倒序。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `page` | integer | 1 | ≥1 | 否 |
| `limit` | integer | 50 | 1–50 | 否 |

### `t2_latest_comments`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 无必填 |
| 返回 | 评论列表（excerpt / floor / post_title / url） |
| 桌面端对应 | 最新评论 |

全站最新评论；服务端不翻页，page 仅用于对齐参数。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `limit` | integer | 50 | 1–50 | 否 |
| `page` | integer | 1 | ≥1 | 否 |

### `t2_community_topics`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 无必填 |
| 返回 | 帖子列表 |
| 桌面端对应 | 社区讨论 |

dimensions=special 的社区讨论，价值优先。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `page` | integer | 1 | ≥1 | 否 |
| `limit` | integer | 20 | 1–100 | 否 |

### `t2_following_timeline`

| 项 | 内容 |
| --- | --- |
| 权限 | 登录 |
| 参数 | 无必填 |
| 返回 | 混排列表（kind=post|comment） |
| 桌面端对应 | 动态 |

关注的人的帖子与评论按时间混排。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `page` | integer | 1 | ≥1 | 否 |
| `limit` | integer | 50 | 1–50 | 否 |

### `t2_scores`

| 项 | 内容 |
| --- | --- |
| 权限 | read:economy |
| 参数 | 无必填 |
| 返回 | 评分行（target / score / category / url） |
| 桌面端对应 | 评分榜 |

帖子评分榜；sort=all|high|low，可按 category 筛选，limit≤30。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `sort` | string | all | all / high / low | 否 |
| `category` | string | — | — | 否 |
| `page` | integer | 1 | ≥1 | 否 |
| `limit` | integer | 30 | 1–30 | 否 |

### `t2_score_categories`

| 项 | 内容 |
| --- | --- |
| 权限 | read:economy |
| 参数 | 无必填 |
| 返回 | categories |
| 桌面端对应 | 评分榜 |

评分分类字典，与 t2_scores 的 category 配套。

_无参数_

### `t2_list_topics`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 必填：`page`、`limit` |
| 返回 | 帖子列表 |
| 桌面端对应 | — |

通用筛选：节点 / 父分类 / 标签 / 维度自由组合；首页场景优先用 t2_home_topics。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `page` | integer | — | ≥1 | 是 |
| `limit` | integer | — | 1–100 | 是 |
| `node_id` | string | — | — | 否 |
| `parent_slug` | string | — | — | 否 |
| `tag` | string | — | — | 否 |
| `sort` | string | — | latest / value | 否 |
| `dimensions` | string | — | work / life / special | 否 |
| `rss` | boolean | — | — | 否 |

## 帖子深化

从列表进到一篇帖子之后的读操作。

### `t2_topic_detail`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开（默认匿名） |
| 参数 | 必填：`short_id` |
| 返回 | 正文 / 作者 / 节点 / 标签 / access_guard / url |
| 桌面端对应 | 帖子详情 |

按 short_id 读详情；默认 anonymous=true，不带令牌，避免计入浏览量。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `short_id` | string | — | — | 是 |
| `anonymous` | boolean | true | — | 否 |

### `t2_topic_replies`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 必填：`short_id` |
| 返回 | 回复列表 + pinned |
| 桌面端对应 | 详情页评论区 |

回复按楼层分页；pinned 单独给出置顶评论；flat=true 用楼中楼平铺视图。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `short_id` | string | — | — | 是 |
| `page` | integer | 1 | ≥1 | 否 |
| `limit` | integer | 30 | 1–100 | 否 |
| `flat` | boolean | false | — | 否 |

### `t2_topic_participants`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 必填：`short_id` |
| 返回 | participants / total |
| 桌面端对应 | 详情页参与者 |

参与者全量名单，不分页。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `short_id` | string | — | — | 是 |

### `t2_topic_extra`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开（部分块需登录/权限） |
| 参数 | 必填：`short_id` |
| 返回 | blocks（逐块返回） |
| 桌面端对应 | 详情页侧块 |

投票与结果、竞猜、金币池、付费墙、竞拍与出价；单块失败只在该块带 error。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `short_id` | string | — | — | 是 |
| `include` | array<string> | 全部（不含竞拍） | vote / bets / reward_pool / restricted / auction / auction_bids | 否 |

## 用户与合集

看人和翻合集。

### `t2_user`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 必填：`username` |
| 返回 | 按 kind 返回资料或列表 |
| 桌面端对应 | 用户资料卡 / 个人主页 |

kind=profile/about/topics/replies/collections/badges/equipped_badges；帖子与评论 limit≤50。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `username` | string | — | — | 是 |
| `kind` | string | profile | profile / about / topics / replies / collections / badges / equipped_badges | 否 |
| `page` | integer | 1 | ≥1 | 否 |
| `limit` | integer | 20 | 1–50 | 否 |
| `collection` | string | — | — | 否 |

### `t2_collection_topics`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 必填：`collection_id` |
| 返回 | 帖子列表 |
| 桌面端对应 | 合集浏览 |

读取某个公开合集的帖子。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `collection_id` | string | — | — | 是 |
| `page` | integer | 1 | ≥1 | 否 |
| `limit` | integer | 50 | 1–50 | 否 |

## 我的

需要登录（read:me），只返回授权账号自己的数据。

### `t2_me_lists`

| 项 | 内容 |
| --- | --- |
| 权限 | 登录 |
| 参数 | 无必填 |
| 返回 | 帖子 / 评论 / 合集摘要 |
| 桌面端对应 | 我的 → 我的内容 |

kind=favorites（limit≤50）/ bookmarks（limit≤100）/ topics（可按合集筛选）/ collections（不分页）。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `kind` | string | favorites | favorites / bookmarks / topics / collections | 否 |
| `page` | integer | 1 | ≥1 | 否 |
| `limit` | integer | 20 | 1–100 | 否 |
| `collection` | string | — | — | 否 |

### `t2_me_notifications`

| 项 | 内容 |
| --- | --- |
| 权限 | 登录 |
| 参数 | 无必填 |
| 返回 | 通知行 + unread 分项 |
| 桌面端对应 | 标题栏铃铛 → 通知 |

支持 type、unread_only、keyword（1–50 字）、post_id 过滤；默认附未读总数与分项。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `page` | integer | 1 | ≥1 | 否 |
| `limit` | integer | 20 | 1–50 | 否 |
| `type` | string | — | reply / reply_mention / mention / reaction / favorite / comment_pin / follow / badge_unlocked / level_up / attribute_up / get_reward / pandora / content_check / system | 否 |
| `unread_only` | boolean | false | — | 否 |
| `keyword` | string | — | — | 否 |
| `post_id` | string | — | — | 否 |
| `with_counts` | boolean | true | — | 否 |

### `t2_me_follows`

| 项 | 内容 |
| --- | --- |
| 权限 | 登录 |
| 参数 | 无必填 |
| 返回 | 用户行（followed_at / url） |
| 桌面端对应 | 我的 → 关注 / 粉丝 |

kind=following / followers，limit≤50。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `kind` | string | following | following / followers | 否 |
| `page` | integer | 1 | ≥1 | 否 |
| `limit` | integer | 50 | 1–50 | 否 |

## 金币

只读，写入类操作一律不开放。

### `t2_coins`

| 项 | 内容 |
| --- | --- |
| 权限 | read:economy |
| 参数 | 无必填 |
| 返回 | 按 kind 返回余额 / 流水 / 榜 / 状态 |
| 桌面端对应 | 金币窗口 |

kind=balance（余额+名次）/ transactions（日期与 reason 过滤）/ ranking（limit≤200）/ sign（签到状态）/ redeem_codes。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `kind` | string | balance | balance / transactions / ranking / sign / redeem_codes | 否 |
| `page` | integer | 1 | ≥1 | 否 |
| `limit` | integer | 20 | 1–200 | 否 |
| `start_date` | string | — | — | 否 |
| `end_date` | string | — | — | 否 |
| `reason` | string | — | — | 否 |

## 元数据与检索

站点字典与搜索。

### `t2_nodes`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 无必填 |
| 返回 | 节点树或子节点分页 |
| 桌面端对应 | 节点筛选 / 节点页 |

不传 parent 返回完整节点树；传 parent 返回子节点（分页，limit≤50）。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `parent` | string | — | — | 否 |
| `page` | integer | 1 | ≥1 | 否 |
| `limit` | integer | 50 | 1–50 | 否 |

### `t2_hot_tags`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 无必填 |
| 返回 | tags |
| 桌面端对应 | 热门标签 |

热门标签，period=day|week|month。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `period` | string | day | day / week / month | 否 |

### `t2_meta`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 无必填 |
| 返回 | guardians / emojis |
| 桌面端对应 | 守护者页 / 表情选择器 |

守护者名单、站点表情表。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `kind` | string | guardians | guardians / emojis | 否 |

### `t2_search`

| 项 | 内容 |
| --- | --- |
| 权限 | 公开 |
| 参数 | 必填：`q`、`type` |
| 返回 | 原始搜索结果 |
| 桌面端对应 | 搜索 |

全站搜索，type=posts/users/nodes/tags/favorites/help；单独限流，禁止高频轮询。

| 参数 | 类型 | 默认 | 取值 | 必填 |
| --- | --- | --- | --- | --- |
| `q` | string | — | — | 是 |
| `type` | string | — | posts / users / nodes / tags / favorites / help | 是 |
| `page` | integer | 1 | ≥1 | 否 |
| `limit` | integer | 20 | 1–50 | 否 |

## 权限与 scope 对照

| scope | 用途 | 何时申请 |
| --- | --- | --- |
| `read` | 公开内容读取 | 默认 |
| `profile` | 个人资料与头像 | 默认 |
| `read:me` | 收藏、书签、我的帖子、通知、动态、关注 | 默认（`t2_login` 已带） |
| `read:economy` | 金币余额/流水/排行、签到状态、评分榜、付费墙 | 按需：`t2_login(scopes="read:economy")` |

`t2_coins`、`t2_scores`、`t2_score_categories`、`t2_topic_extra(include=["restricted"]/["auction"])` 依赖 `read:economy`；授权页报 scope 未开通时，需在 OAuth 应用后台为该 scope 开通。

## 未覆盖的能力

| 类别 | 内容 | 原因 |
| --- | --- | --- |
| 写操作 | 发帖、评论、编辑、投票、表态、关注、收藏、打赏、投注、佩戴徽章、上传、解锁、兑换、签到、盲盒 | 插件定位只读，不把账号写权限交给模型 |
| 桌面本地数据 | 草稿箱、稍后再看、阅读历史、离线与图片缓存 | 无服务端接口 |
| 推送 | 通知 SSE 实时推送 | MCP stdio 无长连接；用 `t2_me_notifications` 轮询未读 |
| 桌面专属 | 窗口/分屏、托盘、老板键、主题字体、代理设置、命令面板、Markdown 渲染 | 客户端实现，不是数据能力 |

## 版本

| 版本 | 变化 |
| --- | --- |
| 2.2.0 | 新增帖子回复/参与者/附加块、用户与合集、我的收藏与通知与关注、金币与元数据，共 10 个工具（18 → 28） |
| 2.1.0 | 侧边栏列表补齐：首页、最新评论、社区讨论、动态、评分榜、节点分页；统一分页结构与北京时间 |
| 2.0.0 | 首个版本：登录、热榜、最新帖、筛选、详情、标签、节点、搜索 |
