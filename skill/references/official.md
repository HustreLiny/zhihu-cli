# 用知乎官方 CLI 补充能力

只在任务涉及下表能力或用户指定官方工具时读本页。普通搜索、热榜、正文、评论、关注、收藏和互动按[社区读取](reading.md)或[社区操作](actions.md)处理。

## 定位官方入口

`zhihu` 来自 `pyzhihu-cli`，官方程序名为 `zhihu-cli`。两端分别使用社区会话和开放平台凭证。只在需要官方能力的会话中做一次官方检查。

1. 优先采用用户指定的可信官方 Skill 根目录，确认 `manifest.json` 中 `package` 为 `zhihu-cli-skill`。Windows 上如有 CC Switch 版可使用下方示例。其他宿主换成实际的官方 `zhihu` 目录。即使 PATH 中找不到命令，也可由官方启动脚本定位程序。
2. 首次在线使用按官方 Skill 运行 `status`，它会检查远端版本。只做离线检查时跳过这一步，只对可信程序使用 `version` 和 `--help`。`auth status` 默认可离线检查凭证配置，按需使用，`--verify` 会联网。
3. 确认状态里的 `ok`、`installed`、`cli.compatible`、`auth.configured` 均为真且 `next_action` 为 `ready` 后，使用返回的 `cli.binary_path`。`update_check.status=unavailable` 表示远端更新信息未知。缺安装、升级或登录时只暂停相应步骤，用户需要配置时遵循该官方 Skill 的流程。

```powershell
$root = Join-Path $HOME '.cc-switch\skills\zhihu'
$state = & (Join-Path $root 'scripts\run.ps1') status | ConvertFrom-Json
if (-not ($state.ok -and $state.installed -and $state.cli.compatible -and
    $state.auth.configured -and $state.next_action -eq 'ready')) {
    throw "请检查官方 CLI 状态 $($state.next_action)"
}
$official = $state.cli.binary_path
& $official question recommend --help
```

macOS / Linux 用 `bash "$root/scripts/run.sh" status` 获取相同字段。只有独立官方程序时，用用户指定或已核实的安装路径，查 `version`、目标命令 `--help` 和必要的 `auth status`。默认安装位置如下，设置了 `ZHIHU_CLI_HOME` 时以该目录下的 `current` 为准。

| 平台 | 默认路径 |
|---|---|
| Windows | `%LOCALAPPDATA%\ZhihuCLI\current\zhihu-cli.exe` |
| macOS | `~/Library/Application Support/zhihu-cli/current/zhihu-cli` |
| Linux | `${XDG_DATA_HOME:-$HOME/.local/share}/zhihu-cli/current/zhihu-cli` |

## 只调用需要的能力

下表是官方程序后的参数。在 PowerShell 中使用 `& $official`，在 Bash 中使用 `"$official"` 作为命令前缀。示例基于官方 CLI 0.8.0，具体参数以本机子命令 `--help` 为准。官方端默认返回 JSON，省去社区 CLI 的 `--json` 和 `--readonly`。

| 目标 | 官方参数 | 如何使用结果 |
|---|---|---|
| 查官网、新闻或站外证据 | `search global --query "产品名 更新日志" --count 5` | 追到原始来源，核对发布时间。需要实时索引时加 `--search-db realtime` |
| 用户要知乎直答 | `answer --query "如何理解这个概念"` | 标为直答生成的综合意见。读某条真实回答用 `zhihu --readonly answer A --json` |
| 找适合回答的问题 | `question recommend --query "通勤" --count 5` | 要按本人画像推荐时省略 `--query`。从返回的问题链接取 Q，交给社区端 `question Q` 或 `answers Q` |
| 要平台提供的回答摘要 | `question answers --question-url "https://www.zhihu.com/question/123" --limit 5` | 取摘要和链接。需要全文再用社区端 `answer A`，用户限定官方渠道时遵循限制 |
| 本人创作整体趋势 | `me stats --type article` | 支持 `all`、`answer`、`article`、`pin`、`zvideo`，按实际返回指标呈现 |
| 本人单篇表现 | `me content-stats --content-url "https://zhuanlan.zhihu.com/p/123"` | 用本人作品完整 HTTPS 链接。两类统计都可成对加 `--start-date YYYY-MM-DD --end-date YYYY-MM-DD`，缺失指标标为未提供 |
| 定位知识库和条目 | `knowledge bases --scope created`、`knowledge items --base-id BASE_ID --limit 5` | 已知目标库时直接用其 ID。需要续页时传回原始 `--cursor` |
| 检索指定资料 | `knowledge search --query "保修范围" --base-id BASE_ID --limit 5` | 按用户范围指定库，或用 `--scope personal`、`subscription`、`public`。只取任务所需片段 |
| 用户询问额度或需要判断剩余调用次数 | `quota` 或 `quota --api-id creator --api-id question_discovery` | 两类统计共享 `creator`，推荐与摘要共享 `question_discovery`。日常查询省略额度预查 |

若用户明确指定用官方工具查重合能力，按官方帮助选 `search zhihu --query "关键词" --count 5`、`hot --limit 10`、`me contents`、`me favorites` 等。本人全文和评论分别用 `me content`、`me comments` 加 `--content-url`。官方端本人范围由开放平台凭证决定。

## 两端协作

- **推荐题目并拟答。** 官方 `question recommend` 给出候选。挑选贴合用户经验的题目，社区端 `zhihu --readonly question 123 --answers --limit 5 --json` 了解已有回答，再看关键评论。指出还能补充的经验，交付草稿。发布另按[社区操作](actions.md)。
- **复盘一篇文章。** 已有作品链接时直接用官方 `me content-stats` 取指定日期指标，核对 `Data.Items[]` 的 `Url` 或 `ContentToken` 与目标是否一致。按需在社区端用 `article-detail 789` 和 `comments 789 --type article` 读同篇正文及评论。按评论发表时间筛选，说明覆盖范围。若统计只给了区间总数，就报告总数，避免推测逐日趋势。
- **核对归属。** 需在官方账号内找作品时，按授权用 `me contents --type article --limit 5` 查看近期链接。核对社区身份时用 `zhihu --readonly whoami --json` 与该文作者的 `url_token` 对照。只在作品匹配后关联数据。仅凭同名或本页未找到目标，保留账号归属疑问。
- **对照资料和口碑。** 见[调研指南](research.md)。用户限定“只看知乎社区”时，直接在社区材料内完成。

## 数据与失败处理

- 只读任务限于上面的读取路径，跳过登录、安装、上传、写入和通用 `http request`。如果用户要求每条命令都由 `--readonly` 强制保护，只在社区端执行。用户明确需要知识库上传、AI Works 或其他开放平台专项操作时，读取官方 Skill 对应章节，按原授权范围办理。
- 仅传递必要的公开链接、ID 和查询词。禁止读取或互传 Cookie、Access Secret，避免将草稿、私信、私密知识库原文带入全网搜索或直答。账号配置状态与在线鉴权结果分开判断。
- 检查进程退出码及响应。常见业务响应看 `Code`、`Message` 和 `Data`，直答按其实际返回结构解析。用官方返回的 `NextOffset` 或游标翻页。社区的 `--next-url`、`shortlist.py` 仅处理社区结果。
- 创作接口返回 `Code=20001` 时，按 `Message` 提示检查官方凭证或该接口的访问授权，停止统计请求。保留社区会话，仍可分析用户指定的公开文章与评论。缺失的阅读量标为未取得。
- 遇到配额或频率错误，报告受影响的功能和错误码，停止该步骤。直答超时避免重复提交。继续完成独立的社区任务，明确缺失哪些数据。
