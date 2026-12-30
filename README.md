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

- 最后更新：2026-12-30T13:51:35Z
- 输出节点：200 条（上限 200）
- 存活率：12029 / 16879（71.3%）
- 真实测速：选取 5000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 2073 个
- 订阅源：15 个，成功 15 个
- 排序优先级（只从云端实测通过的节点里选，数量上限 200 条）：非 Cloudflare 在前；来源分层 t.me/ 与 @ripaojiedian > 其余来源 > @Raydikalx 域名入口 > @Raydikalx 纯 IP，@HardVpn_robot 不收录；再按端口档 443/8443/8080/2053 > 其余标准端口 > 末档，再按国内可用性打分（域名入口、grpc/ws、443/8443、vless 等）降序，再 vless 先于 vmess、非裸 tcp 先于裸 tcp，最后才按实测延迟/速度。末档端口（1270、52014、>=10000）与 TCP 可达节点都不用于补齐；Cloudflare 入口最多 150 条（本次 0 条，实测统计见 src/china.py 与 src/main.py 的 source_tier）。

| 协议 | 节点数 |
| --- | --- |
| vmess | 4 |
| vless | 180 |
| trojan | 3 |
| ss | 13 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Бесплатный VPN 🆓ProxyNova♥️ 🇳🇱 t.me/rjs… | 🇳🇱 荷兰 | vless | gol.vmagnum.win:8443 | 398 ms | 3.10 MB/s |
| 2 | Бесплатный VPN tg:VLESSFORU 🇸🇪 t.me/rjs… | 🇫🇮 芬兰 | vless | sw3.abyssguard.online:8443 | 627 ms | 2.04 MB/s |
| 3 | 🌀 CYBERPORTAL / White Keys #1269 t.me/r… | 未知地区 | vless | 9a7c6ct.msk5.hopnode.icu:443 | 1596 ms | 0.04 MB/s |
| 4 | 🇲🇽 [VL] Мексика #5244 / РосТуннель t.me… | 🇵🇱 波兰 | vless | 3642abt.pl4.fernpath.top:443 | 3832 ms | 0.02 MB/s |
| 5 | 🇧🇬 [VL] Болгария #3888 / РосТуннель t.m… | 未知地区 | vless | 185.223.57.104:443 | 1016 ms | 0.02 MB/s |
| 6 | 美国/@ripaojiedian | 🇺🇸 美国 | vless | 172.235.51.71:443 | 317 ms | 12.54 MB/s |
| 7 | 美国3/@ripaojiedian | 🇺🇸 美国 | vless | 172.233.137.94:443 | 315 ms | 12.12 MB/s |
| 8 | 美国2/@ripaojiedian | 🇺🇸 美国 | vless | 172.235.50.209:443 | 336 ms | 11.97 MB/s |
| 9 | 美国1/@ripaojiedian | 🇺🇸 美国 | vless | 172.235.58.87:443 | 330 ms | 11.85 MB/s |
| 10 | 🇮🇪 [VL] Ирландия #204 / РосТуннель t.me… | 🇮🇪 爱尔兰 | vless | 63.33.112.153:443 | 440 ms | 4.79 MB/s |
| 11 | 🇫🇷 [VL] Франция #6640 / РосТуннель t.me… | 🇫🇷 法国 | vless | 23.162.152.26:8443 | 505 ms | 8.16 MB/s |
| 12 | 🇫🇷 [VL] Франция #2855 / РосТуннель t.me… | 🇫🇷 法国 | vless | 172.99.189.175:8443 | 524 ms | 2.36 MB/s |
| 13 | 🇳🇱 [VL] Нидерланды #1430 / РосТуннель t… | 🇳🇱 荷兰 | vless | 195.123.217.226:443 | 381 ms | 8.78 MB/s |
| 14 | 🇬🇧 [VL] Великобритания #4614 / РосТунне… | 🇫🇷 法国 | vless | 82.38.129.56:443 | 359 ms | 5.35 MB/s |
| 15 | 🇳🇱 [VL] Нидерланды #1807 / РосТуннель t… | 🇳🇱 荷兰 | vless | 2.59.183.167:443 | 471 ms | 7.02 MB/s |
| 16 | 美国_1230204569 t.me/rjsxrd | 🇩🇪 德国 | vless | 157.22.192.233:443 | 794 ms | 5.28 MB/s |
| 17 | Бесплатный VPN 🆓ProxyNova♥️ 🇳🇱 t.me/rjs… | 🇳🇱 荷兰 | vless | 138.124.113.132:443 | 1780 ms | 5.50 MB/s |
| 18 | 美国_1230205699 t.me/rjsxrd | 🇩🇪 德国 | vless | 194.77.69.247:443 | 558 ms | 0.22 MB/s |
| 19 | 🇧🇷 巴西 / BRA t.me/rjsxrd | 🇧🇷 巴西 | vless | 151.243.137.69:443 | 1239 ms | 0.71 MB/s |
| 20 | Бесплатный VPN tg:VLESSFORU 🇷🇺 t.me/rjs… | 未知地区 | vless | 45.154.244.41:443 | 1629 ms | 0.38 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
