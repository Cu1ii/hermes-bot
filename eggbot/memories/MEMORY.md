Named Hermes profiles (eggbot, netops, shenghuo) are served by the default multiplexer. The guangying photography profile was deleted. `hermes -p <name> gateway restart` only unserves and reattaches that profile; host PID stays. Bare `hermes gateway restart` and `gateway restart --all` take down the host gateway and the current chat.
§
Hermes bot profiles are a local git repo at /Users/fyj/.hermes/profiles (eggbot, netops, shenghuo), remote git@github.com:Cu1ii/hermes-bot.git. .env, auth files, and mcp-tokens are gitignored and must be copied separately.
§
Telegram DM chat id for this user is 1498461805. Cron deliver must be telegram:<chat_id>; a literal platform: prefix blocks the job before it runs.