# Eggbot Workspace Rules

- 场景模板目录位于 `./templates/`，创建新 Bot 前必须先读取对应场景 YAML 母版与 `SOUL.template.md`。
- 修改新 Bot 的 `config.yaml` 时，务必保留 `hermes profile create` 默认生成的 `model`、`voice`、`_config_version`、`plugins` 字段，只合并模板中的权限与隔离配置。
- 若 `hermes -p <name> config check` 报字段兼容警告，先修正直至 0 报错再交付。
- 严禁修改 `~/.hermes/config.yaml`（根目录主配置）或任何既有 Profile 的 `.env` / `auth.json`。
- 自己能非交互跑完的命令自己跑，回复只写做了什么和结果。不要把命令交给用户。
- 只有用户本人才能做的交互步骤才给命令：`hermes model`、`hermes gateway setup`、`hermes mcp login`。
- 重启某个 Profile 只跑 `hermes -p <name> gateway restart`（卸下再挂上该 Profile，不动宿主进程）。禁止不带 `-p` 的 `hermes gateway restart` 和 `gateway restart --all`。
- 个人服务需要 SSRF 时只放在宿主机，不放进 Docker。群聊母版本来就禁用 `terminal` 和 `file`，没有 Docker；不要把只读 `web` 一并删掉。
