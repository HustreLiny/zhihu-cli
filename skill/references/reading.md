# 从知乎链接读到具体内容

下面的命令片段放在 `zhihu --readonly` 与 `--json` 之间。替换字母占位符，内容和评论的数字 ID 原样保留为十进制字符串。解析 JSON 用 Python 整数或其他无损方式，避免 19 位 ID 被浮点数舍入。

## 识别对象

先识别完整路径，优先取最具体的对象。去掉分享参数和片段。收到短链或裸 ID 时，先从用户上下文确认对象类型，仍有歧义就索要完整链接。

| 链接或意图 | 读取方式 |
|---|---|
| `www.zhihu.com/question/Q/answer/A` 或 `www.zhihu.com/answer/A` | `answer A` 读全文。需要题干再取 `question Q`，短路径的 Q 从回答的 `question.id` 获取 |
| `www.zhihu.com/question/Q` | `question Q` 看问题，`question Q --answers --limit 5` 同时读回答 |
| 只列该题回答 | `answers Q --limit 5`，按创建时间看用 `--sort created` |
| `https://zhuanlan.zhihu.com/p/P` | `article-detail P` 或 `article-detail "https://zhuanlan.zhihu.com/p/P"` |
| `www.zhihu.com/pin/P` | `pin-detail P` |
| `www.zhihu.com/topic/T` | `topic T` 读详情，`topic T --questions --limit 5` 附精选内容 |
| `www.zhihu.com/people/U` | `user U`，U 是主页的 `url_token` |
| `www.zhihu.com/collection/C` | `collection-detail C` 看简介，`collection-items C` 看条目 |

回答和文章的 `content` 常带 HTML。提取段落，保留代码、列表、表格和有意义的图注。明确要求读全文时，检查正文是否完整。搜索摘要、截断段落、只有图片的内容应按实际可读范围说明。

## 找内容和作者

- 先扫标题，用 `search "关键词" --answers 0 --limit 8` 或 `hot --answers 0 --limit 10`。两者默认会为命中的问题附加回答，每题最多请求 3 条。热榜是单次榜单。
- 找人用 `search "用户名" --type people --answers 0`，找话题用 `--type topic`。重名时核对主页和简介。
- `user-answers U` 和 `user-articles U` 支持 `--sort created` 或 `--sort voteups`。`followers U` 查粉丝，`following U` 查关注对象。`user-pins`、`user-questions`、`user-activities`、`user-collections` 可接 U，省略时查当前账号。
- `feed --limit 5` 快看推荐，`follow-feed --limit 5` 看关注动态。`feeds --limit 3 --comment-limit 2` 会补充正文和评论，只补正文用 `--comment-limit 0`。`--all-comments` 会逐项遍历，按明确需要使用。
- 搜索先看 `data[].object`，也有扁平条目。推荐常在 `data[].target`，热榜还可能用 `data[].question`。话题精选在 `questions.data`，可混合问题、回答、文章。取回答父问题看 `question.id`，列问题时按问题 ID 去重，同题的不同回答分别保留。

## 追一条讨论

“前五条评论”默认按接口顺序取前五条根评论。用户指定最新、某个楼层或子回复时按指定范围查。以 `https://www.zhihu.com/question/123/answer/456` 为例，一条命令可同时取得回答正文和前五条根评论。

```bash
zhihu --readonly answer 456 --comments --limit 5 --json
```

- 只要评论时用 `comments 456 --type answer --limit 5`。`--type` 也可选 `article`、`question`、`pin`，ID 与类型配套。需要逆序时使用 `--order reverse`。
- `comments --all` 遍历根评论。`answer A --comments` 默认 `--limit 0` 会遍历全部根评论。内嵌回复可能只是一部分，按需用 `replies R --limit 10` 或 `replies R --all` 展开指定根评论。
- 用 `comment-detail C` 查一条评论。`id` 是这条评论自身，`reply_comment_id` 指向它直接回复的评论，`reply_root_comment_id` 指向所在楼的根。展开整楼用根 ID，回复某条用该条自己的 ID。
- 例如回答 456 下根评论 700、子评论 705 回复了 703。追完整上下文用 `replies 700`，定位 705 用 `comment-detail 705`。用户只要拟回复时，到此直接给出文案。

## 分页与结果完整性

1. 默认看一页。`--limit` 通常控制每页数量，用户要前 N 条时按实际返回顺序截取。单页 `feed` 和 `feeds` 已按上限截断，若需连续完整遍历，用 `--all` 从头读。
2. 列表通常在 `data`，续页在同级 `paging.next`。嵌套结果分别查看 `answers.paging`、`comments.paging`、`questions.paging`。在同一查询加 `--next-url "原始游标URL"`，保留类型、父对象和必要的展开开关。只用本次 CLI 响应的游标。
3. 支持 `--all` 的命令可配 `--max-pages N`（默认 100）。它是遍历保护，超过上限会报错。想读固定两页时逐页续读。空页、结束标记及时停止，遇到重复游标或失败时说明进度。
