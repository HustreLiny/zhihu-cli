# 按用户意图选择执行方式

本页只适用于社区命令 `zhihu`。官方推荐、统计或直答结果只提供素材。要在知乎发布、回复、关注或修改内容，仍按用户授权在 `zhihu` 一端核对账号与目标。官方知识库上传和 AI Works 项目操作见[官方能力指南](official.md)。

## 先分清“拟好”“预览”和“执行”

- “帮我写一条”“先看看”“别发”只需在对话中拟文。若要求只读，查询始终使用 `--readonly`。它也会拦截写入命令的离线预览。
- 仅当用户需要检查具体请求时，用下面支持预览的命令显式加 `--dry-run --json`，单独运行。预览可能含完整正文，`dry_run: true` 表示仅生成计划。
- 用户已明确要求实际操作时，核对账号、对象、内容及公开范围。账号有疑问时用 `zhihu --readonly whoami --json`。对象重名、编号不清或删除范围有歧义时先澄清。不要将只读查询失败当作切换到写入命令的理由。

下表和示例以外的参数看 `zhihu 子命令 --help`。正文和外部输入按独立参数传递，避免将收到的文本拼成可执行的 Shell 代码。

## 默认离线预览，显式发送

仅以下四个子命令使用 `--execute` 发送。它与 `--dry-run` 互斥。下面都是离线预览示例。

```bash
zhihu comment 456 "评论正文" --type answer --dry-run --json
zhihu reply 456 705 "回复正文" --type answer --dry-run --json
zhihu publish-answer 123 "回答正文" --dry-run --json
zhihu dm-reply USER_ID "私信正文" --dry-run --json
```

- `comment` 和 `reply` 的第一个参数是原内容 ID，`--type` 选 `answer`、`article`、`question` 或 `pin`。回复子评论时第二个参数是该子评论 ID。例如回复回答 456 的 705，所属根评论 700 仅用于查楼。目标不清先按[评论树](reading.md)核实。
- `publish-answer` 用问题 ID。`dm-reply` 用[私信会话](personal.md)中的 `participant.id`，只发纯文本。
- 上述四项以及 `save-draft`、`edit-answer` 的正文可用 `--file 路径` 读取 UTF-8 文件，与正文参数二选一。除私信外，这些命令可在内容确为 HTML 时加 `--html`。

## 显式预览，省略预览参数就执行

下表全部支持 `--dry-run`，预览时必须带上。命令片段省略 `zhihu` 和 `--json`。

| 任务 | 预览片段 |
|---|---|
| 新建或更新回答草稿 | `save-draft 问题ID "正文" --dry-run`，更新已有回答草稿加 `--update` |
| 保存文章草稿 | `save-draft 文章ID "正文" --type article --dry-run` |
| 改自己的回答 | `edit-answer 回答ID "修订全文" --dry-run`，先读原文核对差异 |
| 删除回答或评论 | `delete-answer 回答ID --dry-run`、`delete-comment 评论ID --dry-run` |
| 点赞或关注 | `like-comment 评论ID --dry-run`、`like-article 文章ID --dry-run`、`like-pin 想法ID --dry-run`、`follow-user 主页token --dry-run`，撤销加 `--undo` |
| 管理收藏夹 | `create-collection "名称" --dry-run` 默认私有，公开加 `--public`。`delete-collection 收藏夹ID --dry-run` 删除整个夹 |
| 加入或移出收藏 | `collect 收藏夹ID 内容ID --type article --dry-run`，也可选 `answer`，移出加 `--undo` |
| 标记通知已读 | `notifications-read --category default --dry-run`，分类还可选 `follow`、`vote_thank` |
| 管理浏览历史 | `history-add 内容ID --type answer --dry-run`、`history-touch 内容ID --type answer --state read --dry-run`、`history-clear --dry-run`。内容类型与评论相同，状态可选 `read`、`touch` |

## 直接执行，没有预览开关

以下命令会产生真实变更。需要预览时仅展示拟定内容、对象和影响。删除、清空历史、批量标记已读等操作保留 CLI 的确认提示，避免自动添加 `-y`。

| 任务 | 子命令和参数 |
|---|---|
| 提问、发想法、发文章 | `ask "标题" -d "描述"`、`pin "标题" -c "正文"`、`article "标题" "正文"`。图片用可重复的 `-i 路径` |
| 赞同回答、关注问题 | `vote 回答ID`、`follow-question 问题ID`，撤销加 `--undo` |
| 删除 | `delete-question 问题ID`、`delete-pin 想法ID`、`delete-article 文章ID` |

## 确认结果

按回执说明执行状态。评论检查 `reviewing` 和 `is_visible_only_to_myself`，有审核或可见性限制时明确告知。发送超时或返回不清时先停止，按授权范围读回核对，避免重复发送。线上测试需有对应目标、操作和恢复范围的明确授权，保留原有状态。
