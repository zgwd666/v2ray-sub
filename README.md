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

- 最后更新：2026-12-31T23:23:56Z
- 输出节点：200 条（上限 200）
- 存活率：12025 / 16806（71.6%）
- 真实测速：选取 5000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 2131 个
- 订阅源：15 个，成功 15 个
- 排序优先级（只从云端实测通过的节点里选，数量上限 200 条）：非 Cloudflare 在前；来源分层 t.me/ 与 @ripaojiedian > 其余来源 > @Raydikalx 域名入口 > @Raydikalx 纯 IP，@HardVpn_robot 不收录；再按端口档 443/8443/8080/2053 > 其余标准端口 > 末档，再按国内可用性打分（域名入口、grpc/ws、443/8443、vless 等）降序，再 vless 先于 vmess、非裸 tcp 先于裸 tcp，最后才按实测延迟/速度。末档端口（1270、52014、>=10000）与 TCP 可达节点都不用于补齐；Cloudflare 入口最多 150 条（本次 0 条，实测统计见 src/china.py 与 src/main.py 的 source_tier）。

| 协议 | 节点数 |
| --- | --- |
| vmess | 2 |
| vless | 188 |
| trojan | 6 |
| ss | 4 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 🌀 CYBERPORTAL / White Keys #1063 t.me/r… | 🇨🇦 加拿大 | vless | aws21-d83b.ir-learn.com:443 | 149 ms | 27.41 MB/s |
| 2 | 🇳🇱 Нидерланды #14 t.me/rjsxrd | 🇩🇪 德国 | vless | ger.xatabvpn.cc:8443 | 539 ms | 0.14 MB/s |
| 3 | AetrisVPN White list ┃ ✅ SNI: www.googl… | 🇳🇱 荷兰 | vless | panel.eblisnet.ir:8080 | 744 ms | 5.48 MB/s |
| 4 | Бесплатный VPN tg:VLESSFORU 🇸🇪 t.me/rjs… | 🇸🇪 瑞典 | vless | app2.mdstm.com:443 | 1080 ms | 5.58 MB/s |
| 5 | Бесплатный VPN tg:VLESSFORU 🇫🇮 t.me/rjs… | 🇫🇮 芬兰 | vless | fi-341-alge.tunel-to-russia.site:443 | 2817 ms | 6.30 MB/s |
| 6 | Бесплатный VPN tg:VLESSFORU 🇸🇪 t.me/rjs… | 🇸🇪 瑞典 | vless | block.krepmet.top:443 | 1188 ms | 1.47 MB/s |
| 7 | Бесплатный VPN tg:VLESSFORU 🇵🇱 t.me/rjs… | 🇵🇱 波兰 | vless | raskur.stroy-comp.site:443 | 1023 ms | 0.27 MB/s |
| 8 | 10 🇵🇱 🆓ProxyNova♥️ t.me/rjsxrd | 🇫🇷 法国 | vless | jkqlsq.store-mkqls.wiki:443 | 3695 ms | 1.89 MB/s |
| 9 | Бесплатный VPN tg:VLESSFORU 🇫🇮 t.me/rjs… | 🇫🇮 芬兰 | vless | home.xatabvpn.cc:443 | 1916 ms | 0.20 MB/s |
| 10 | 美国3/@ripaojiedian | 🇺🇸 美国 | vless | 172.233.137.94:443 | 333 ms | 12.45 MB/s |
| 11 | 美国2/@ripaojiedian | 🇺🇸 美国 | vless | 172.235.50.209:443 | 333 ms | 10.72 MB/s |
| 12 | 美国/@ripaojiedian | 🇺🇸 美国 | vless | 172.235.51.71:443 | 415 ms | 12.33 MB/s |
| 13 | [428ms Швейцария CH 🇨🇭 @vlesstrojan] [u… | 🇬🇧 英国 | vless | 51.24.252.205:443 | 395 ms | 9.81 MB/s |
| 14 | 美国1/@ripaojiedian | 🇺🇸 美国 | vless | 172.235.58.87:443 | 417 ms | 10.71 MB/s |
| 15 | [293ms Эстония EE 🇪🇪 @vlesstrojan] [unv… | 🇮🇹 意大利 | vless | 82.118.16.187:443 | 497 ms | 6.79 MB/s |
| 16 | 1888 / 🇫🇷 France / 🏳️ SNI-Yandex / VLES… | 🇫🇷 法国 | vless | 161.97.160.224:443 | 586 ms | 5.42 MB/s |
| 17 | Бесплатный VPN tg:VLESSFORU 🇷🇺 t.me/rjs… | 🇷🇺 俄罗斯 | vless | 193.233.89.39:443 | 670 ms | 5.56 MB/s |
| 18 | 🇺🇸 США #145 t.me/rjsxrd | 🇺🇸 美国 | vless | 216.167.116.99:8443 | 352 ms | 12.70 MB/s |
| 19 | 🇫🇷 [VL] Франция #522 / РосТуннель t.me/… | 🇫🇷 法国 | vless | 172.99.189.151:8443 | 530 ms | 7.28 MB/s |
| 20 | 🇳🇱 Нидерланды #15 t.me/rjsxrd | 🇩🇪 德国 | vless | 213.189.9.208:8443 | 806 ms | 0.61 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
