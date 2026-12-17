# VPS 代理（截至 2026-12-07 交接）

不记录私钥、UUID、授权密钥。密钥只在 VPS 文件里，不要显示。

## 运行中

- Docker 容器 xray-ws（Xray 26.11.9），网络 xray-ws_default。VPS 上目前只有这个容器在跑。wg-easy 已删除。
- 宿主机配置 /root/xray-ws/xray-config.json，单文件只读挂载到容器内 /etc/xray/config.json。
- 改配置用 `cat 新文件 > 原文件` 覆盖，不要用 mv。mv 会换掉文件本身，容器还会继续读旧文件。
- 入站：VLESS + Reality，端口 443，flow xtls-rprx-vision，伪装 SNI www.samsung.com，minClientVer "0.0.0"（兼容 mihomo 和 Shadowrocket）。旧的 WS+CDN 入站已删除。
- 客户端节点名 VPS-Reality：server 198.44.7.203，SNI www.samsung.com，reality-opts 加 support-x25519mlkem768: true，dialer-proxy DIRECT。Mac 和 iOS 都已验证可用。
- 出站：第一个 tag "warp"，Xray 自带 WireGuard 连 Cloudflare WARP（2026-12-07 从 wireproxy 换过来）。endpoint 写死 IPv4 162.159.192.1:2408（没 IPv6，用域名会解析到 IPv6 后不可达）。address 为 172.16.0.2 和一个 WARP IPv6，mtu 1280，noKernelTun true，remoteDNS 为 1.1.1.1 和 1.0.0.1。第二个出站 freedom，tag "direct"。没有 routing 和 dns，全部流量默认走 warp。
- WARP 账号用 wgcf 注册的免费账号，文件在 /opt/warp/（wgcf-account.toml、wgcf-profile.conf）。不要显示这些文件的内容。

## wireproxy

- systemd 服务已停止并取消开机自启（inactive、disabled）。程序和 /opt/warp/wireproxy.conf 还在。
- 和 Xray WireGuard 出站用同一份 wgcf 密钥。同时运行会互相顶掉 WARP 会话，网页打不开。任何时候只能开其中一个。

## 备份与回滚

- /root/xray-ws/xray-config.json.bak-before-wg（换 WireGuard 前，出站是 socks 指向 wireproxy 172.19.0.1:40000）
- /root/xray-ws/xray-config.json.bak-20261203-111433
- /root/xray-ws/xray-config.json.bak-before-samsung
- 回滚到 wireproxy 三步缺一不可：先用 bak-before-wg 覆盖配置，再 docker restart xray-ws，最后 systemctl enable --now wireproxy。

## 验证

用 VPS-Reality 打开 https://www.cloudflare.com/cdn-cgi/trace，看到 warp=on 即正常。或看 docker logs xray-ws，新连接应显示 [vless-reality >> warp]。

2026-12-07 换完后用户反馈关掉 wireproxy 网页能开。2026-12-14 用户取消 warp=on 实测，不再追。

## 2026-12-07 故障结论

北京时间 18:00–18:16 wireproxy 内存泄漏（被杀前约 720MB 物理内存 + 约 945MB 交换），1GB VPS 内存和交换耗尽，Reality 和 SSH 都不可用。18:16:44 内核 OOM 杀掉 wireproxy，systemd 重启后恢复。证据是内核日志（Out of memory、Killed process wireproxy）和 journald 内存压力日志。这是改用 Xray 自带 WireGuard 的原因。换完后内存可用约 599MB，交换只用了 75MB。

当时 SSH 连不上，起初怀疑 Shadowrocket 拦截，后来查明是 VPS 卡死。Shadowrocket 里可以加 `IP-CIDR,198.44.7.203/32,DIRECT`（必须在最终规则 FINAL 之上；GEOIP 类型只认国家代码，不能填 IP）。这条无害，但不是那次故障的原因。

## 2026-12-11 地址登记

198.44.7.203 在 ARIN 的 198.44.0.0/17，Organization HostPapa (HOSTP-7)，NetName HOSTWINDS-17-4。RADB 同时有 AS36352 与 Hostwinds/AS54290。流媒体脚本显示 HostPapa (198.44.*.*) 就是这台 VPS 的本机 IPv4，不是另一台机器，也不是 WARP。

## Clash Verge 脚本

- 增强脚本里有 198.44.7.203/32 的 DIRECT 规则，并把这个 IP 排除出 TUN。用户已接受脚本里出现 VPS IP。
- Intel Mac 的脚本把 192.168.0.0/16、10.0.0.0/8、172.16.0.0/12、169.254.0.0/16 设为 DIRECT 并排除出 TUN，保证开 TUN 时仍能访问路由器后台和局域网。
- 脚本追加 customNodes 时，同名节点必须按名称覆盖，不能跳过，否则改过的参数不会生效。
- 改脚本永远给 diff。
