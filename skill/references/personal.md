# 个人内容与私信

只查用户点名的范围。下列读取片段置于 `zhihu --readonly` 与 `--json` 之间，打开会话单独处理。私信正文、草稿、历史和私密收藏仅用于当前请求。

## 找收藏和浏览过的内容

- “找我收藏的那篇文章”先用 `collections --limit 10` 找收藏夹，再用 `collection-items C --limit 10` 在目标夹内匹配标题和作者。条目里的 `content` 可能是对象，取它的类型与 ID 后读原文。需要核对收藏夹本身时用 `collection-detail C`。
- “这条回答收在哪”用 `content-collections A --type answer`，文章用 `--type article`。查询他人的公开收藏夹用 `user-collections U`。
- “找之前看过的某篇内容”用 `history --limit 10`，按标题、时间和类型定位。需要更多时按[读取指南](reading.md)逐页继续。找到目标后停止遍历。

## 看创作和草稿

- 本人主页标识取自 `whoami` 的 `url_token`。已发布内容用 `user-answers U`、`user-articles U` 或 `user-pins`。
- “找我发过的文章”用上述列表。“这篇文章上个月的阅读趋势”用[官方创作统计](official.md)。同时分析正文与数据时按内容链接匹配，确认作品归属后再合并。
- 用 `drafts --type answer` 列回答草稿，也可选 `article`、`pin`。查修订记录用 `draft-versions Q --type question`，已有回答或文章改用相应对象 ID 和 `--type answer` 或 `--type article`。
- 详情用 `draft-detail D`，D 取自对应草稿或版本记录，保留原始格式。需要指定版本类型时看 `draft-detail --help`。比较两版时列新增、删改和待确认的事实，保留原文。用户明确要求保存到知乎时再转[写入指南](actions.md)。

## 通知与私信

| 用户意图 | 操作 |
|---|---|
| 查看通知 | `notifications --limit 10`，筛分类用 `notification-list --category recent`，还可选 `default`、`follow`、`vote_thank` |
| 看谁发来私信、还有几条未读 | `dm-inbox --limit 10`，读 `participant` 和 `unread_count`。保留未读时停在会话列表，按需说明统计覆盖的页数 |
| 确认私信对象 | 取 `participant.id` 或 `user U` 的 `id`，格式为 32 位小写十六进制字符串。区分会话 ID、主页 token 和对方用户 ID |
| 只想拟回复 | 按需查看列表已有的 `snippet`。若仅有摘要，标明据此起草。需保留未读且信息不足时，请用户提供愿意分享的片段 |

`dm-read` 可能将会话标记为已读。仅在用户要求打开具体会话且允许这一影响时，使用 `zhihu dm-read 对方用户ID --limit 5 --json`。用户要求只读或保留未读时，继续使用 `--readonly dm-inbox`。

消息在 `data` 中，最新在前。结合 `conversation` 和每条消息的 `user_type` 区分双方，转述时按时间顺序。用 `--after-id 消息ID` 读更早记录。已撤回消息和媒体按返回状态说明。发送前另见[写入指南](actions.md)。
