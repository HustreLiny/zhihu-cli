# pyzhihu-cli 的运行环境、登录与故障处理

本页适用于 `zhihu`。本 Skill 名为 `zhihu-cli`，同名可执行文件属于知乎开放平台。官方端使用[单独的入口和登录流程](official.md)，两端无需同时登录。

## 选中有相应能力的命令

1. Windows 用 `Get-Command zhihu -All`，macOS / Linux 用 `command -v zhihu` 找入口。`zhihu --help` 列出实际命令，`zhihu 子命令 --help` 核对参数。`--version` 仅用于记录版本。
2. 在用户指定且可信的项目源码根目录工作时，优先检查已配置的项目环境。Windows 用 `.\.venv\Scripts\python.exe -m zhihu_cli.cli --help`，macOS / Linux 用 `.venv/bin/python -m zhihu_cli.cli --help`。确认后，后续示例中的 `zhihu` 全部换成选中的入口。
3. 例如全局命令和项目都显示 `0.2.4`，只有项目帮助中有 `--readonly`、`article-detail`、`dm-inbox`，就使用项目入口。若都缺少所需选项，说明缺项，保留用户要求的保护措施。仅在用户希望安装或更新时改动环境。

安装需要 Python 3.10+。已发布包用 `uv tool install pyzhihu-cli` 或 `pipx install pyzhihu-cli`，升级分别用 `uv tool upgrade pyzhihu-cli` 或 `pipx upgrade pyzhihu-cli`。需要仓库中尚未发布的功能时，在项目虚拟环境中运行 `python -m pip install -e .`。安装后重新查看帮助。

## 复用登录态

- 已有可用会话时直接做目标查询。排查登录用 `zhihu --readonly status --json`。`authenticated` 表示本地凭证存在，`verified: false` 是离线检查的固定值。缺少凭证时返回 `authenticated: false` 和退出码 1。
- 需要核对在线身份时用 `zhihu --readonly whoami --json`。只展示辨识账号所需信息。只读验收时如会话失效，报告情况，保留原登录态。
- 用户要求登录时运行 `zhihu login --qrcode`，保留同一进程等待扫码、确认或超时。展示本轮生成的 `~/.zhihu-cli/login_qrcode.png`（Windows 为 `%USERPROFILE%\.zhihu-cli\login_qrcode.png`）。换号时先结束旧的等待进程。仅按用户要求执行 `zhihu logout` 清除本机登录态。
- 用户明确指定 OpenClaw 渠道和接收人且授权发送时，才将本轮二维码复制到 OpenClaw 实际工作目录的 `media` 下，并用 `openclaw message send --channel <渠道> --target <目标> --media <图片路径>` 交付。
- 身份凭证由 CLI 管理。禁止读取、打印、复制或上传 `cookies.json`，禁止让用户粘贴 Cookie 到对话。手动登录由用户在可信本地终端自行用 `zhihu login --cookie` 完成，需要 `z_c0`、`_xsrf`、`d_c0`。

## 按失败位置处理

| 观察到的信号 | 下一步 |
|---|---|
| 找不到命令、`No such option` | 检查命令路径、帮助、全局选项位置。保留只读保护 |
| 缺少登录态或 HTTP 401 | 提示本机会话缺失或已过期。用户同意登录后再扫码 |
| HTTP 403，业务码 10003 | 请求参数被拒，核对当前 CLI 和可用修订 |
| HTTP 403，业务码 40362，或 HTTP 429 | 暂停受限请求，保留已读结果，说明受影响的入口，稍后再试 |
| 扫码遇到 40352 | 请用户在可信浏览器完成验证，保留现有会话供核对 |
| 其他 HTTP 403 | 记录受限资源与错误码，需要时用 `whoami` 区分账号问题和单个资源受限 |
| 续页失败、游标重复、超出页数上限 | 标明中断点和已成功读取的范围，详见[分页](reading.md) |

例如话题详情成功、`topic T --questions` 返回 40362 时，报告“已读话题简介，精选列表暂时受限”。若用户目标是了解该话题，可用已取得的相关搜索材料补充，注明来源和覆盖范围。
