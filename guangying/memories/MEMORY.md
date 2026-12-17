光影日报定时任务的 deliver 第一段是平台名：写 telegram:<chat_id>。写成 platform:telegram:<chat_id> 会把 platform 当成平台名，任务在写 HTML 之前以 blocked_config 结束。每晚日报（2511bd4b73b7，21:00 Asia/Shanghai）和月初压缩（c563dbd24b12）已改为 telegram:1498461805。
§
容器 DNS 是 OrbStack 的 0.250.250.200。Mac 上 Clash 开着 TUN 且 DNS 仍是 fake-ip 时，公网域名会解析到 198.18.0.0/15 与 2001:2::/48（TTL 约 15 秒）。抓取和看图会把这段当非公网地址拒绝，连接不会发出，TUN 接不到这次访问。
§
OrbStack 容器 DNS 是 0.250.250.200。Clash Verge 处于 TUN + fake-ip 时，它回 198.18.0.0/16（TTL 15）和 2001:2::/48。抓取和看图会把这些非公网地址当成内网，在连接前拒绝，TUN 拿不到包。下次先再解析：只有回到公网 A 记录，这道拒绝才会消失。OrbStack 的 --network host 是 Linux 虚拟机，不是 Mac，也共不了 Clash 的假 IP 表。
§
光影日报 cron 2511bd4b73b7 为每晚 21:00 Asia/Shanghai，投递 telegram:1498461805。月初压缩 cron c563dbd24b12 用同一投递地址。deliver 若以字面 platform: 开头，会把 platform 当成平台名，任务以 blocked_config 结束、不写稿。