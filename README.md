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

- 最后更新：2026-12-30T05:01:22Z
- 输出节点：200 条（上限 200）
- 存活率：11563 / 15983（72.3%）
- 真实测速：选取 5000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 2047 个
- 订阅源：15 个，成功 15 个
- 排序优先级（只从云端实测通过的节点里选，数量上限 200 条）：非 Cloudflare 在前；来源分层 t.me/ 与 @ripaojiedian > 其余来源 > @Raydikalx 域名入口 > @Raydikalx 纯 IP，@HardVpn_robot 不收录；再按端口档 443/8443/8080/2053 > 其余标准端口 > 末档，再按国内可用性打分（域名入口、grpc/ws、443/8443、vless 等）降序，再 vless 先于 vmess、非裸 tcp 先于裸 tcp，最后才按实测延迟/速度。末档端口（1270、52014、>=10000）与 TCP 可达节点都不用于补齐；Cloudflare 入口最多 150 条（本次 0 条，实测统计见 src/china.py 与 src/main.py 的 source_tier）。

| 协议 | 节点数 |
| --- | --- |
| vmess | 1 |
| vless | 197 |
| trojan | 1 |
| ss | 1 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 🌀 CYBERPORTAL / CIDR White All RU / 🇫🇮 … | 🇫🇮 芬兰 | vless | ss.u1.1tut1.click:443 | 721 ms | 7.27 MB/s |
| 2 | 🇳🇴 Norway / 🌐 / [*CIDR] t.me/rjsxrd | 🇳🇴 挪威 | vless | ns.u1.1tut1.click:443 | 957 ms | 6.69 MB/s |
| 3 | 🇵🇱 Poland / 🌐 / [*CIDR] t.me/rjsxrd | 🇵🇱 波兰 | vless | pl.u1.1tut1.click:443 | 998 ms | 2.56 MB/s |
| 4 | Бесплатный VPN tg:VLESSFORU 🇩🇪 t.me/rjs… | 🇩🇪 德国 | vless | de4.seliora.ru:8443 | 515 ms | 8.91 MB/s |
| 5 | 🌀 CYBERPORTAL / White Keys #908 t.me/rj… | 🇨🇦 加拿大 | vless | aws21-d83b.ir-learn.com:443 | 186 ms | 21.87 MB/s |
| 6 | Бесплатный VPN tg:VLESSFORU 🇫🇮 t.me/rjs… | 🇫🇮 芬兰 | vless | fl7919.cdn-video.pro:443 | 795 ms | 6.15 MB/s |
| 7 | Бесплатный VPN tg:VLESSFORU 🇺🇸 t.me/rjs… | 🇺🇸 美国 | vless | amberglen.hobbybroken.com:443 | 195 ms | 22.63 MB/s |
| 8 | Бесплатный VPN tg:VLESSFORU 🇩🇪 t.me/rjs… | 🇩🇪 德国 | vless | reedstone.hobbybroken.com:443 | 407 ms | 7.78 MB/s |
| 9 | Бесплатный VPN tg:VLESSFORU 🇳🇱 t.me/rjs… | 🇳🇱 荷兰 | vless | mapleloom.hobbybroken.com:443 | 428 ms | 7.89 MB/s |
| 10 | Бесплатный VPN tg:VLESSFORU 🇩🇪 t.me/rjs… | 🇩🇪 德国 | vless | ge1.jokervpn.space:443 | 550 ms | 8.44 MB/s |
| 11 | Бесплатный VPN tg:VLESSFORU 🇳🇱 t.me/rjs… | 🇩🇪 德国 | vless | 723670t.de25.rushfield.top:443 | 597 ms | 8.16 MB/s |
| 12 | Бесплатный VPN tg:VLESSFORU 🇪🇸 t.me/rjs… | 🇪🇸 西班牙 | vless | escdn-a1.msemse.ru:443 | 854 ms | 8.18 MB/s |
| 13 | Бесплатный VPN tg:VLESSFORU 🇳🇱 t.me/rjs… | 🇵🇱 波兰 | vless | 4d6052t.pl9.pellwick.top:443 | 660 ms | 5.39 MB/s |
| 14 | Бесплатный VPN tg:VLESSFORU 🇳🇱 t.me/rjs… | 🇪🇸 西班牙 | vless | 582c4bt.es2.marrowby.pics:443 | 968 ms | 4.70 MB/s |
| 15 | Бесплатный VPN tg:VLESSFORU 🇩🇪 t.me/rjs… | 🇩🇪 德国 | vless | clayfield.hobbybroken.com:443 | 721 ms | 0.04 MB/s |
| 16 | Бесплатный VPN tg:VLESSFORU 🇩🇪 t.me/rjs… | 🇩🇪 德国 | vless | snaked.puffixhosting.com:443 | 882 ms | 0.04 MB/s |
| 17 | Бесплатный VPN tg:VLESSFORU 🇫🇮 t.me/rjs… | 🇫🇮 芬兰 | vless | iprofbuh.ru:443 | 5004 ms | 0.60 MB/s |
| 18 | Бесплатный VPN tg:VLESSFORU 🇩🇪 t.me/rjs… | 🇩🇪 德国 | vless | gmb2.bachidze.com:443 | 412 ms | 9.05 MB/s |
| 19 | Бесплатный VPN tg:VLESSFORU 🇺🇸 t.me/rjs… | 🇦🇹 奥地利 | vless | app.streamru33.net:443 | 1014 ms | 8.07 MB/s |
| 20 | Бесплатный VPN tg:VLESSFORU 🇳🇱 t.me/rjs… | 🇳🇱 荷兰 | vless | edge.shadowshine.cc:443 | 743 ms | 5.53 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
