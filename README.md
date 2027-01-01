# v2ray-sub

自动聚合公开 V2ray 订阅源：抓取 → 解码 → 解析 → 去重 → TCP 初筛 → sing-box 真实测速（延迟 + 下载速度）→ 综合排序截断。每 6 小时由 GitHub Actions 自动更新，无需人工干预。

> 本项目只聚合公开分享的节点链接，不托管、不运营任何节点。公开免费节点安全性未知，请勿用于登录账号、支付等敏感操作；使用前请自行评估风险，并遵守所在地区的法律法规。

## 订阅地址

把下面的链接直接填进客户端（内容为 base64 编码的订阅，优中选优：按来源分层、端口档、国内可用性特征综合排序，越靠前越好）：

每个节点名称末尾都带实测标签，例如 "原名 | 🇺🇸 美国 75ms 39.53MB/s"（地区取节点出口 IP 经 Cloudflare trace 查到的国家/地区，延迟为 sing-box 真实延迟，速度为 10MB 文件实测下载速度，统一用 MB/s 保留两位小数）；只过了 TCP 初筛、未实测的节点标 "未测速"。

| 文件 | 内容 | 链接 |
| --- | --- | --- |
| all.txt | 全部存活节点 | [https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt) |
| vmess.txt | 仅 vmess | [vmess.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vmess.txt) |
| vless.txt | 仅 vless | [vless.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vless.txt) |
| trojan.txt | 仅 trojan | [trojan.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/trojan.txt) |
| ss.txt | 仅 ss | [ss.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/ss.txt) |

## 当前状态

- 最后更新：2027-01-01T14:42:30Z
- 输出节点：200 条（上限 200）
- 存活率：12467 / 17219（72.4%）
- 真实测速：选取 5000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 1785 个
- 订阅源：15 个，成功 15 个
- 排序优先级（只从云端实测通过的节点里选，数量上限 200 条）：非 Cloudflare 在前；来源分层 t.me/ 与 @ripaojiedian > 其余来源 > @Raydikalx 域名入口 > @Raydikalx 纯 IP，@HardVpn_robot 不收录；再按端口档 443/8443/8080/2053 > 其余标准端口 > 末档，再按国内可用性打分（域名入口、grpc/ws、443/8443、vless 等）降序，再 vless 先于 vmess、非裸 tcp 先于裸 tcp，最后才按实测延迟/速度。末档端口（1270、52014、>=10000）与 TCP 可达节点都不用于补齐；Cloudflare 入口最多 150 条（本次 0 条，实测统计见 src/china.py 与 src/main.py 的 source_tier）。

| 协议 | 节点数 |
| --- | --- |
| vmess | 1 |
| vless | 193 |
| trojan | 4 |
| ss | 2 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 🇺🇸 [VL] США #3302 / РосТуннель t.me/rjs… | 🇸🇪 瑞典 | vless | aws20-a6b4.ir-learn.com:443 | 706 ms | 5.23 MB/s |
| 2 | AetrisVPN White list ┃ ✅ SNI: www.micro… | 🇺🇸 美国 | vless | webdisk.jaggyslawa.org:443 | 1679 ms | 0.63 MB/s |
| 3 | 🇧🇬 [VL] Болгария #198 / РосТуннель t.me… | 🇮🇳 印度 | vless | in.smrtai.top:443 | 1240 ms | 0.35 MB/s |
| 4 | 🇲🇽 [VL] Мексика #5194 / РосТуннель t.me… | 🇵🇱 波兰 | vless | 3642abt.pl4.fernpath.top:443 | 994 ms | 0.02 MB/s |
| 5 | 美国1/@ripaojiedian | 🇺🇸 美国 | vless | 172.235.58.87:443 | 249 ms | 14.69 MB/s |
| 6 | 美国_0101124023 t.me/rjsxrd | 🇺🇸 美国 | vless | 146.75.37.242:443 | 331 ms | 12.44 MB/s |
| 7 | 🇬🇧 United Kingdom (сервер) / 🇬🇧 United … | 🇬🇧 英国 | vless | 51.24.252.205:443 | 543 ms | 6.75 MB/s |
| 8 | 瑞典_010112013 t.me/rjsxrd | 🇸🇪 瑞典 | vless | 13.61.204.146:443 | 1939 ms | 2.97 MB/s |
| 9 | 🌀 CYBERPORTAL / White Keys #1162 t.me/r… | 🇮🇪 爱尔兰 | vless | 63.33.112.153:443 | 3500 ms | 1.38 MB/s |
| 10 | AetrisVPN White list ┃ ✅ SNI: dl.google… | 🇺🇸 美国 | vless | 23.191.200.206:443 | 172 ms | 18.78 MB/s |
| 11 | 🇺🇸 [VL] США #6671 / РосТуннель t.me/rjs… | 🇺🇸 美国 | vless | 154.40.137.87:443 | 183 ms | 16.11 MB/s |
| 12 | 美国_0101124874 t.me/rjsxrd | 🇺🇸 美国 | vless | 23.191.200.206:443 | 185 ms | 14.53 MB/s |
| 13 | 🇺🇸 [VL] США #3246 / РосТуннель t.me/rjs… | 🇺🇸 美国 | vless | 195.211.98.43:443 | 1107 ms | 53.99 MB/s |
| 14 | [321ms Италия IT 🇮🇹 @vlesstrojan] [unve… | 🇳🇱 荷兰 | vless | 195.123.217.226:443 | 450 ms | 7.58 MB/s |
| 15 | 🇺🇸 [VL] США #2324 / РосТуннель t.me/rjs… | 🇮🇪 爱尔兰 | vless | 149.33.28.231:443 | 492 ms | 6.98 MB/s |
| 16 | 🇬🇧 [VL] Великобритания #4569 / РосТунне… | 🇫🇷 法国 | vless | 82.38.129.56:443 | 466 ms | 5.62 MB/s |
| 17 | 🇸🇪 瑞典 / SWE t.me/rjsxrd | 🇸🇪 瑞典 | vless | 82.41.162.192:443 | 624 ms | 2.40 MB/s |
| 18 | Бесплатный VPN tg:VLESSFORU 🇩🇪 t.me/rjs… | 🇩🇪 德国 | vless | 45.8.146.172:443 | 968 ms | 3.96 MB/s |
| 19 | [464ms Италия IT 🇮🇹 @vlesstrojan] [unve… | 🇮🇳 印度 | vless | 217.217.250.170:443 | 985 ms | 2.19 MB/s |
| 20 | 🇮🇹 [VL] Италия #3077 / РосТуннель t.me/… | 🇧🇬 保加利亚 | vless | 45.137.201.245:443 | 740 ms | 0.03 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
