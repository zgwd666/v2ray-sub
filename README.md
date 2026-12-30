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

- 最后更新：2026-12-30T23:31:58Z
- 输出节点：200 条（上限 200）
- 存活率：11653 / 16391（71.1%）
- 真实测速：选取 5000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 2157 个
- 订阅源：15 个，成功 15 个
- 排序优先级（只从云端实测通过的节点里选，数量上限 200 条）：非 Cloudflare 在前；来源分层 t.me/ 与 @ripaojiedian > 其余来源 > @Raydikalx 域名入口 > @Raydikalx 纯 IP，@HardVpn_robot 不收录；再按端口档 443/8443/8080/2053 > 其余标准端口 > 末档，再按国内可用性打分（域名入口、grpc/ws、443/8443、vless 等）降序，再 vless 先于 vmess、非裸 tcp 先于裸 tcp，最后才按实测延迟/速度。末档端口（1270、52014、>=10000）与 TCP 可达节点都不用于补齐；Cloudflare 入口最多 150 条（本次 0 条，实测统计见 src/china.py 与 src/main.py 的 source_tier）。

| 协议 | 节点数 |
| --- | --- |
| vmess | 3 |
| vless | 178 |
| trojan | 6 |
| ss | 13 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 🌀 CYBERPORTAL / White Keys #1063 t.me/r… | 🇨🇦 加拿大 | vless | aws21-d83b.ir-learn.com:443 | 156 ms | 19.30 MB/s |
| 2 | [266ms Россия RU 🇷🇺 @vlesstrojan] [unve… | 🇷🇺 俄罗斯 | vless | russia-tcp.h1.vpnprime.ru:443 | 728 ms | 5.60 MB/s |
| 3 | 🇺🇸 [VL] США #4759 / РосТуннель t.me/rjs… | 🇪🇸 西班牙 | vless | da1c91t.es2.hopnode.icu:443 | 1169 ms | 4.27 MB/s |
| 4 | 🌀 CYBERPORTAL / White Keys #418 t.me/rj… | 🇵🇱 波兰 | vless | c739cet.pl6.hopnode.icu:443 | 627 ms | 1.77 MB/s |
| 5 | 🇧🇬 [VL] Болгария #203 / РосТуннель t.me… | 🇮🇳 印度 | vless | in.smrtai.top:443 | 1094 ms | 2.28 MB/s |
| 6 | 美国3/@ripaojiedian | 🇺🇸 美国 | vless | 172.233.137.94:443 | 314 ms | 12.41 MB/s |
| 7 | 美国/@ripaojiedian | 🇺🇸 美国 | vless | 172.235.51.71:443 | 322 ms | 12.32 MB/s |
| 8 | 美国1/@ripaojiedian | 🇺🇸 美国 | vless | 172.235.58.87:443 | 321 ms | 11.22 MB/s |
| 9 | 美国2/@ripaojiedian | 🇺🇸 美国 | vless | 172.235.50.209:443 | 382 ms | 12.34 MB/s |
| 10 | 🌀 CYBERPORTAL / White Keys #1162 t.me/r… | 🇮🇪 爱尔兰 | vless | 63.33.112.153:443 | 428 ms | 7.18 MB/s |
| 11 | 🌀 CYBERPORTAL / White Keys #1510 t.me/r… | 🇬🇧 英国 | vless | 51.24.252.205:443 | 486 ms | 2.00 MB/s |
| 12 | 🇩🇪 [VL] Германия #9319 / РосТуннель t.m… | 🇩🇪 德国 | vless | 13.33.53.47:443 | 702 ms | 3.10 MB/s |
| 13 | 🇺🇸 [VL] США #6801 / РосТуннель t.me/rjs… | 🇺🇸 美国 | vless | 154.40.137.87:443 | 169 ms | 18.06 MB/s |
| 14 | 🇳🇱 [VL] Нидерланды #1430 / РосТуннель t… | 🇳🇱 荷兰 | vless | 195.123.217.226:443 | 371 ms | 9.23 MB/s |
| 15 | 🇬🇧 [VL] Великобритания #4614 / РосТунне… | 🇫🇷 法国 | vless | 82.38.129.56:443 | 361 ms | 6.47 MB/s |
| 16 | 🇩🇪 [VL] Германия #2831 / РосТуннель t.m… | 🇩🇪 德国 | vless | 78.47.57.251:443 | 422 ms | 8.18 MB/s |
| 17 | 🇸🇦 [VL] С.Аравия #6896 / РосТуннель t.m… | 🇫🇷 法国 | vless | 185.253.118.245:443 | 545 ms | 7.87 MB/s |
| 18 | Бесплатный VPN tg:VLESSFORU 🇷🇺 t.me/rjs… | 🇷🇺 俄罗斯 | vless | 94.228.173.228:443 | 584 ms | 5.78 MB/s |
| 19 | 美国_1231054678 t.me/rjsxrd | 🇩🇪 德国 | vless | 157.22.192.233:443 | 823 ms | 5.33 MB/s |
| 20 | 🇺🇸 [VL] США #424 / РосТуннель t.me/rjsx… | 🇱🇹 立陶宛 | vless | 157.22.192.234:443 | 1132 ms | 5.13 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
