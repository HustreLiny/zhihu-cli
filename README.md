# zhihu-cli

知乎命令行工具，支持搜索、热榜、内容查询、评论和私信、创作、收藏夹及浏览历史。Python 分发包名为 **`pyzhihu-cli`**，终端命令为 **`zhihu`**，Python 模块为 `zhihu_cli`。

当前源码整合了 TTAWDTT/zhihu-cli-plus 0.8.0 的功能。[未发布变更](CHANGELOG.md#未发布)记录整合内容，[项目说明](docs/project-independence.md)和 [NOTICE](NOTICE)记录项目沿革及署名。

## 安装

需要 Python 3.10+。安装已发布版本可任选一种方式。

```bash
uv tool install pyzhihu-cli
pipx install pyzhihu-cli
```

使用本仓库当前源码时，在仓库根目录执行 `python -m pip install -e .`。用 `zhihu --version` 查看版本，`zhihu --help` 查看本机的命令清单，`zhihu <子命令> --help` 查看具体参数。

## 登录

```bash
zhihu login --qrcode
zhihu login --cookie "z_c0=xxx; _xsrf=yyy; d_c0=zzz"
zhihu status --json
zhihu whoami --json
zhihu logout
```

用知乎 App 扫码。二维码会保存到 `~/.zhihu-cli/login_qrcode.png`，Windows 上的目录为 `%USERPROFILE%\.zhihu-cli`。手动 Cookie 登录至少需要 `z_c0`、`_xsrf` 和 `d_c0`。登录态保存在同一目录的 `cookies.json`，请将凭证保留在本机。`status` 检查本地登录态，`whoami` 在线读取当前账号资料，`logout` 清除本地登录态。

### AI Agent Skill

使用当前源码配套的 [知乎 Skill](skill/SKILL.md) 时，复制完整的 `skill/` 目录，或将 [pyzhihu-cli.zip](skill/pyzhihu-cli.zip) 解压到技能目录下的 `zhihu-cli/`。保留 `references/` 和 `scripts/`。从 ClawHub 安装已发布的版本可用 `clawhub install pyzhihu-cli`。

Skill 默认用本项目的 `zhihu` 搜索社区、读取全文、追踪楼中楼和处理账号互动。首次使用请检查 `zhihu --help` 中的 `--readonly` 和任务所需命令，多版本共存时参见[环境选择](skill/references/setup.md)。[写入指南](skill/references/actions.md)区分拟文、预览与执行。

已安装知乎官方 `zhihu-cli` 时，Agent 可按需补充全网检索、知乎直答、选题推荐、回答摘要、创作统计、知识库及 API 额度查询。例如先用官方推荐选题，再用 `zhihu` 读同题回答和评论，最后拟稿。两端独立登录，普通社区任务只需本项目。详见[官方能力指南](skill/references/official.md)和[调研指南](skill/references/research.md)。

## 命令一览

| 用途 | 命令 |
|---|---|
| 登录与账号 | `login`、`logout`、`status`、`whoami` |
| 搜索、热榜、推荐和话题 | `search`、`hot`、`feed`、`feeds`、`topic`、`follow-feed` |
| 问题、回答、文章和想法 | `question`、`answers`、`answer`、`article-detail`、`pin-detail` |
| 用户资料和内容 | `user`、`user-answers`、`user-articles`、`user-pins`、`user-questions`、`user-activities`、`user-collections`、`followers`、`following` |
| 评论查询 | `comments`、`comment-detail`、`replies` |
| 评论互动 | `comment`、`reply`、`like-comment`、`delete-comment` |
| 赞同、点赞、关注 | `vote`、`like-article`、`like-pin`、`follow-question`、`follow-user` |
| 收藏夹 | `collections`、`collection-detail`、`collection-items`、`content-collections`、`create-collection`、`collect`、`delete-collection` |
| 创作与删除 | `ask`、`pin`、`article`、`publish-answer`、`edit-answer`、`delete-question`、`delete-pin`、`delete-article`、`delete-answer` |
| 草稿 | `drafts`、`draft-versions`、`draft-detail`、`save-draft` |
| 通知 | `notifications`、`notification-list`、`notifications-read` |
| 私信 | `dm-inbox`、`dm-read`、`dm-reply` |
| 浏览历史 | `history`、`history-add`、`history-touch`、`history-clear` |

## 只读保护与写入预览

把全局选项 `--readonly` 或 `--read-only` 放在子命令前。只读模式在加载登录态和建立客户端前拦截远端写入，以及可能将会话标为已读的 `dm-read`。拦截范围包含这些命令的预览。普通查询、登录、状态检查和登出照常可用。

```bash
zhihu --readonly search 'Python' --answers 0 --json
zhihu --read-only dm-inbox --json
```

`comment`、`reply`、`publish-answer` 和 `dm-reply` 默认离线预览。发送时显式加 `--execute`，显式预览可用 `--dry-run`。这两个参数互斥。其余新增写入命令可用 `--dry-run` 离线预览，省略时按命令执行。已有 `ask`、`pin`、`article`、`vote` 和 `follow-question` 等写入命令保留直接执行方式。删除内容、删除收藏夹、清空历史以及批量标记通知已读需要确认，`--yes`（`-y`）可跳过确认。

## 查询与分页

数据命令支持 `--json`。查询保留接口字段及 HTML 正文，失败返回非零退出码，错误和进度写入 stderr。用户资料使用主页路径中的 `url_token`，例如 `https://www.zhihu.com/people/example` 中的 `example`。

```bash
zhihu search 'Python 学习' --limit 5 --answers 0 --json
zhihu search '机器学习' --type topic --json
zhihu hot --limit 10 --answers 0 --json
zhihu question 12345678 --answers --limit 5 --json
zhihu answer 12345678 --comments --limit 5 --json
zhihu user-answers example --sort voteups --all --json
zhihu article-detail 123456789 --json
zhihu article-detail 'https://zhuanlan.zhihu.com/p/123456789' --json
zhihu feed --limit 5 --json
zhihu feeds --limit 3 --comment-limit 5 --json
zhihu topic 19550517
zhihu topic 19550517 --json
zhihu topic 19550517 --questions --all --json
```

- 支持分页的集合可用 `--all` 遍历，并通过 `--max-pages` 限制页数（默认 100）。单独续读时，将上次返回的 `paging.next` 传给 `--next-url`。提供 `--offset` 的命令也可从指定偏移或游标开始。超出页数上限、游标重复或后续请求失败时，命令会报错。
- `--limit` 通常控制每页数量。单页 `feed` 和 `feeds` 按 `--limit` 截断，`--all` 遍历服务端分页。`feeds` 加载推荐内容和评论，`--comment-limit 0` 隐藏评论，`--all-comments` 遍历每项评论。
- `question` 用 `--answers` 包含回答，`answer` 用 `--comments` 包含根评论。`answer --comments` 默认分页读取全部根评论（`--limit 0`）。
- `topic` 的终端输出默认展示热门问题，`--json` 默认查询话题详情。加 `--questions` 会包含话题精选 Feed，其中也可能有回答或文章，再加 `--all` 可遍历分页。

## 评论与私信

```bash
zhihu comments 123456789 --type article --all --json
zhihu comment-detail 123456 --json
zhihu replies 123456 --all --json
zhihu comment 123456789 '评论正文' --type article --json
zhihu reply 123456789 123457 '回复正文' --type article --dry-run --json
zhihu like-comment 123457 --undo --dry-run --json
zhihu delete-comment 123457 --dry-run --json

zhihu dm-inbox --limit 20 --json
zhihu dm-read <对方用户ID> --after-id <消息ID> --json
zhihu dm-reply <对方用户ID> --file message.txt --dry-run --json
```

`comments` 支持 `answer`、`article`、`pin`、`question` 四种内容，并保留接口返回的内嵌回复。用 `replies <根评论ID> --all` 展开子评论。`reply` 同时接收原内容 ID 和实际回复目标的评论 ID，回复子评论时请使用该子评论的 ID。点赞和删除也使用实际评论 ID。`comment` 和 `reply` 可从正文参数或 `--file` 读取 UTF-8 文本，显式使用 `--html` 时按 HTML 提交。服务端返回的审核与可见性字段保留在 JSON 中。

私信用 `dm-inbox` 返回的 `participant.id` 作为对方用户 ID。只有主页 token 时，可用 `zhihu user <url_token> --json` 获取 `id`。打开 `dm-read` 可能将会话标为已读。历史按最新在前返回，`--after-id` 可读取指定消息之前的记录，`--all` 或 `--next-url` 可继续分页。历史 JSON 中 `data` 为消息列表，`conversation` 为参与者信息。`dm-reply` 发送纯文本，正文参数与 `--file` 二选一。

核对预览后，用 `--execute` 发送评论、评论回复或私信。相关写请求只尝试一次，超时或返回不明确时，先读取相应评论或会话核对结果。签名请求按实际发送的正文编码。

## 创作、草稿与互动

```bash
zhihu ask '如何学习 Python？' -d '<p>请详细解释</p>' -t 19550517
zhihu pin '想法标题' -c '<p>想法正文</p>' -i photo.jpg
zhihu article '文章标题' '<p>文章正文</p>' -i cover.jpg
zhihu delete-pin 12345678

zhihu drafts --type article --json
zhihu draft-versions 123456789 --type article --json
zhihu draft-detail <草稿ID> --json
zhihu save-draft 12345678 --file answer.html --html --update --dry-run --json
zhihu publish-answer 12345678 '回答正文' --dry-run --json
zhihu edit-answer 123456789 --file answer.html --html --dry-run --json
zhihu delete-answer 123456789 --dry-run --json

zhihu vote 123456789 --undo --json
zhihu follow-question 12345678 --undo --json
zhihu follow-user example --dry-run --json
zhihu like-article 123456789 --dry-run --json
zhihu like-pin 12345678 --undo --dry-run --json
```

发布提问、想法、文章时，描述或正文支持 HTML，`-i` 可重复添加图片。`publish-answer` 和回答类型的 `save-draft` 使用问题 ID，`edit-answer` 和 `delete-answer` 使用回答 ID。实际发布回答时加 `--execute`。`save-draft --type article` 使用文章 ID。已有回答草稿用 `--update` 更新，`draft-versions` 可查看保留的历史版本。

## 动态、收藏夹、通知与历史

```bash
zhihu user-pins example --all --json
zhihu user-questions example --json
zhihu user-activities example --json
zhihu user-collections example --json
zhihu follow-feed --json

zhihu collections --json
zhihu collection-detail 12345678 --json
zhihu collection-items 12345678 --all --json
zhihu content-collections 123456789 --type article --json
zhihu create-collection '我的收藏夹' --dry-run --json
zhihu collect 12345678 123456789 --type article --dry-run --json
zhihu collect 12345678 123456789 --type article --undo --dry-run --json
zhihu delete-collection 12345678 --dry-run --json

zhihu notifications --json
zhihu notification-list --category follow --json
zhihu notifications-read --category default --dry-run --json
zhihu history --all --max-pages 10 --json
zhihu history-add 123456789 --type article --dry-run --json
zhihu history-touch 123456789 --type article --state read --dry-run --json
zhihu history-clear --dry-run --json
```

`user-pins`、`user-questions`、`user-activities`、`user-collections` 可省略用户参数来查询当前账号。新收藏夹默认私有，用 `--public` 显式公开。收藏夹标题最多 20 个 UTF-16 代码单元，描述最多 60 个。使用 `notifications-read` 显式标记通知已读，使用 `history-add`、`history-touch` 或 `history-clear` 显式修改浏览历史。

## 开发与许可

开发环境可用 `python -m pip install -e . pytest ruff` 安装。运行 `python -m pytest -q` 执行默认离线测试，`ruff check zhihu_cli tests` 检查代码。仓库中的线上测试需要显式启用。涉及真实账号写入的测试还需要明确批准对应目标和操作。

项目采用 [Apache-2.0](LICENSE) 许可。签名参考代码的 MIT 署名与完整许可位于 [zhihu_cli/signing.py](zhihu_cli/signing.py)。详见 [NOTICE](NOTICE)。
