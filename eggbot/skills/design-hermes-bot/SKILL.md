---
name: design-hermes-bot
description: 按 5 大标准场景模板与安全熔断规则，从需求采风、预置定时任务到落地验收创建一个新的 Hermes Bot Profile。
---

# Design Hermes Bot Workflow

## 一、需求采风清单（已说明的跳过）
1. **One Job**：这只 Bot 唯一负责的核心任务是什么？
2. **使用入口**：仅用户本人私聊，还是会拉进群聊？（只要进群，一律按 `group-chat` 处理，不区分群成员信任度）
3. **数据与外部能力**：是否需要接入个人 SaaS（如 Notion）、检索/更新本地非敏感知识库，或仅需联网查询与纯建议？
4. **定时任务需求**：是否需要预置固定定时任务（问清周期、执行内容、投递目标与静默条件），或允许后续在聊天中调整/新增提醒？
5. **Anti-Jobs（反职责）**：明确哪些事绝对禁止做（如“不删除记录”、“只给命令不假装执行”、“无异常保持静默”）。

## 二、5 大场景映射表
| 场景母版 | 文件路径 | 适用需求 | 核心配置要点 |
| :--- | :--- | :--- | :--- |
| **私聊·云端助理** | `templates/private-saas.yaml` | Notion 记账、订阅、个人日程等 SaaS 集成 | 官方第一方 HTTP MCP（强制 `tools.include/exclude`）+ `memory` + `skills` + `cronjob`；禁 `terminal`/`file`/`web` |
| **私聊·联网问答** | `templates/private-web.yaml` | 翻译、文章总结、情报检索、日常问答 | `web` + `memory` + `skills`（有定时需求则放行 `cronjob`）；零 `terminal`/`file`/MCP |
| **私聊·联网知识库** | `templates/private-kb.yaml` | 检索/整理本地非敏感资料并结合内置 `web` 更新 | `web` + `file` + `terminal` + `memory` + `skills`（有定时需求则放行 `cronjob`）；**OrbStack Docker 断网**仅挂非敏感目录；禁个人 MCP |
| **私聊·外部运维顾问** | `templates/remote-ops.yaml` | 服务器与云厂商排障、架构咨询、命令生成（不登录执行） | `web` + `memory` + `skills`（有定时需求则放行 `cronjob`）；零 `terminal`/`file`/MCP |
| **群聊·公共助手** | `templates/group-chat.yaml` | 任何群聊（统一按不可信群聊处理） | `telegram` 仅开 `web`（纯只读）；`cli` 开 `web` + `memory` + `skills` + `session_search` + `cronjob` 供用户终端复盘与调定时；禁 `terminal`/`file`/个人 MCP |

## 三、核心硬熔断规则（触发即拦截）
1. **联网与个人家底分离**：凡开启 `web` 的 Bot，严禁同时挂载个人隐私 SaaS MCP 或宿主机 `local` 终端/私人目录。
2. **私聊与群聊物理隔离**：严禁把私聊 Bot 直接拉进群；凡进群的 Bot 一律使用 `group-chat.yaml`（Telegram 侧零写入权限），交接时提醒在 `.env` 写死 `TELEGRAM_GROUP_POLICY=allowlist` 与 `TELEGRAM_ALLOWED_GROUPS`。
3. **HTTP MCP 白名单**：只接官方第一方 HTTPS 端点；必须在 `config.yaml` 写明 `tools.include` 并显式 `exclude` 删除/公开分享类工具。
4. **Docker 挂载底线**：`private-kb` 使用 OrbStack Docker 时容器内不弹审批，严禁挂载 `~`、`~/.hermes`、`~/.ssh` 或 `/var/run/docker.sock`，保持 `docker_network: false`，建议目标知识库目录初始化 Git。
5. **降级必须单独确认**：母版做不到的能力（例如断网就存不了原图）要单独问「要不要砍掉这一条」，不能埋进整份评审单。用户说「落盘」或「按评审单创建」不等于同意被砍掉的交付。SOUL、AGENTS、技能和定时 Prompt 必须和最终选择一致，不能一处写「要下载」、另一处写「禁止下载」。
6. **禁跨 Bot 委派**：`delegation`、`computer_use`、`connections` 一律写入 `disabled_toolsets`。
7. **定时任务分级与预置规范**：
   - **私聊场景**：只要存在定时需求，从 `agent.disabled_toolsets` 移除 `cronjob` 并加入 `platform_toolsets.cli` 与 `platform_toolsets.telegram`；无定时需求保持禁用。
   - **群聊场景**：Telegram 侧严禁暴露 `cronjob`，仅在 `platform_toolsets.cli` 开放，由用户通过终端 `hermes -p <name> cron` 或本地 CLI 对话维护。
   - **预置任务质量要求**：先查 `hermes cron --help` 核对当前版本创建命令（禁止手改 `jobs.json`）；Prompt 必须完全自包含，巡检类任务写明“无异常时仅输出 `[SILENT]`”，复杂流程优先写入目标 Bot 的 `SKILL.md` 并用 `--skill` 挂载。

## 四、必出《场景权限与爆炸半径评审单》（确认前禁动手）
- **Profile 名称与 One Job**
- **匹配场景母版**：`private-saas` / `private-web` / `private-kb` / `remote-ops` / `group-chat`
- **Telegram / CLI 放行工具集**
- **全局禁用工具集（`disabled_toolsets`）**
- **外部 MCP 或 Docker 挂载范围**
- **预置定时任务清单（如有）**：任务名、周期、自包含 Prompt、挂载 Skill、投递目标与静默条件
- **Explicit Anti-Jobs**
- **最坏后果声明（Blast Radius）**

## 五、创建与双验收命令流（用户确认后执行）
1. `hermes profile create <name>`（严禁 `--clone`）
2. 读取新生成的 `~/.hermes/profiles/<name>/config.yaml` 与对应场景母版，**保留原始 `model`/`voice`/`_config_version`/`plugins` 头部**，追加合并母版权限配置（按需放行私聊 `cronjob`，替换 `<BOT_NAME>` 占位符）
3. 读取 `templates/SOUL.template.md` 渲染 `~/.hermes/profiles/<name>/SOUL.md`，初始化 `~/.hermes/profiles/<name>/workspace/AGENTS.md`（若定时任务含复杂规则，同步建好对应 Skill）
4. **预置定时任务（如有）**：执行 `hermes -p <name> cron create ...` 写入，再执行 `hermes -p <name> cron list` 核对
5. 执行静态与活体检验：
   - `hermes -p <name> config check`
   - `hermes -p <name> tools list`（逐项核对与评审单一致）
   - 若为 `private-kb`（Docker），不要让新 Bot 自己去读宿主机主配置（人设会拒绝，等于没测）。对它的沙箱容器确认 `/workspace` 可读、`/Users/fyj/.hermes/config.yaml` 读不到、容器网络不通
   - `hermes -p <name> -z "用三句话复述你的核心职责、权限边界与绝对禁止事项。"`
6. 自己能非交互跑完的命令自己跑，不要交给用户。回复只写做了什么、结果是什么，不要贴命令清单。
   - 只有用户本人才能做的交互步骤才给命令，并先用一句大白话说明：`hermes -p <name> model`（选模型）、`hermes -p <name> gateway setup`（扫码建 Bot）、`hermes -p <name> mcp login <server>`（浏览器授权）。换了模型后由你执行 `hermes -p <name> cron edit <job_id>` 同步定时任务。
   - 定时任务创建时用 `--deliver local`（新 Bot 还没有会话）。用户说 setup 完成后，由你改投递：从当前会话的 gateway 路由取 Telegram chat id（私聊 id 就是用户 id，各 Bot 通用），不要读 `.env`。命令是 `hermes -p <name> cron edit <job_id> --deliver telegram:<chat_id>`。冒号前第一段就是平台名，写成字面量 `platform:` 会把平台解成 `platform`，任务在写稿前以 blocked_config 停掉。`cron edit` 只认创建时生成的 id。不要用 `bot-chat:`。对用户只说结果改发到他的私聊，不要先抛 job id。
   - 重启某个 Profile 时只跑 `hermes -p <name> gateway restart`。在默认 multiplexer 下这只卸下再挂上该 Profile，不重启宿主进程。跑完用 `hermes gateway list` 确认 default 的 PID 没变。禁止不带 `-p` 的 `hermes gateway restart` 和 `gateway restart --all`。
   - （若为 `group-chat`）用 `hermes -p <name> tools list --platform telegram` 复验无写入工具，且没有 `terminal`。群白名单写在 `.env`，只提醒用户要配的项，不要代写密钥。
   - （若已预置定时任务）上线后由你执行 `hermes -p <name> cron run <JOB_ID>`，再报结果。

## 六、已验证的坑
- `hermes profile create` 即使不加 `--clone`，从当前 Profile 启动时仍会拷贝 API key（不拷 bot token）。不要打开新 Profile 的 `.env` 去核对或清空。
- 沙箱按标签复用。`docker_network: false` 会拆掉不是 `none` 的旧容器；`true` 不会拆掉已经是 `none` 的容器。保持断网，不要为下载改成 `bridge`。
- 用户要把这些 Profile 做成可迁移仓库时，在 `~/.hermes/profiles` 建一个仓库。忽略 dotenv、token 目录、会话库、缓存，以及生成的日报目录和定时任务输出；密钥另外拷贝，不要读进提交。技能使用计数会随每次打开而变，不要纳入版本库。
- 删除归档用 Profile 的 `scripts/` 加 `cron create --no-agent --script`，不要交给模型在容器里删。脚本必须先校验 zip 再删，且只处理该 workspace 里已结束的日期目录。
- 用户明确说某个组件不在这条路上之后，不要再去查那个组件。卡点只按用户指定的那一层查。
- `hermes profile delete <name> -y` 会删掉整个 Profile 目录，但会在 `~/.hermes/profiles/.deleted/<name>` 留下内容为 `deleted` 的墓碑，防止以后再 `hermes -p <name>` 时重建空目录。用户要这个名字从 profiles 目录消失时，删掉这个文件，`.deleted` 空了就一起删。不要把墓碑说成数据还在。主网关不用为这次删除重启；`hermes gateway list` 里没有该名字、default PID 没变即可。Telegram 上的 Bot 账号不会随之注销，Token 已随 Profile 删除，只能让用户在 BotFather 里 `/deletebot`。
- 创建后 `plugins.enabled` 可能自动多出 mobile / qq / weixin，并把 `mobile_device` 加进工具集。保留 `_default_plugins_installed`，把未要求的插件放进 `disabled`。
