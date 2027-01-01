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

- 最后更新：2027-01-01T05:18:11Z
- 输出节点：200 条（上限 200）
- 存活率：12370 / 17013（72.7%）
- 真实测速：选取 5000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 2110 个
- 订阅源：15 个，成功 15 个
- 排序优先级（只从云端实测通过的节点里选，数量上限 200 条）：非 Cloudflare 在前；来源分层 t.me/ 与 @ripaojiedian > 其余来源 > @Raydikalx 域名入口 > @Raydikalx 纯 IP，@HardVpn_robot 不收录；再按端口档 443/8443/8080/2053 > 其余标准端口 > 末档，再按国内可用性打分（域名入口、grpc/ws、443/8443、vless 等）降序，再 vless 先于 vmess、非裸 tcp 先于裸 tcp，最后才按实测延迟/速度。末档端口（1270、52014、>=10000）与 TCP 可达节点都不用于补齐；Cloudflare 入口最多 150 条（本次 0 条，实测统计见 src/china.py 与 src/main.py 的 source_tier）。

| 协议 | 节点数 |
| --- | --- |
| vmess | 1 |
| vless | 192 |
| trojan | 4 |
| ss | 3 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 🇹🇯 [VL] Таджикистан #5311 / РосТуннель … | 🇩🇪 德国 | vless | ger.xatabvpn.cc:8443 | 660 ms | 6.70 MB/s |
| 2 | 美国_0101051859 t.me/rjsxrd | 🇺🇸 美国 | vless | adheres-scruple.quick-cdn.net:443 | 257 ms | 12.27 MB/s |
| 3 | 美国_0101052537 t.me/rjsxrd | 🇺🇸 美国 | vless | wryly-messiest.video-streams.org:443 | 306 ms | 15.36 MB/s |
| 4 | Бесплатный VPN tg:VLESSFORU 🇩🇪 t.me/rjs… | 🇩🇪 德国 | vless | hl-api-01.cloudpeak.hosting:443 | 614 ms | 7.38 MB/s |
| 5 | Бесплатный VPN tg:VLESSFORU 🇫🇮 t.me/rjs… | 🇫🇮 芬兰 | vless | hl-api-04.please-ne-bante.site:443 | 576 ms | 7.12 MB/s |
| 6 | Бесплатный VPN tg:VLESSFORU 🇷🇴 t.me/rjs… | 🇷🇴 罗马尼亚 | vless | hl-api-02.cloudpeak.hosting:443 | 686 ms | 5.70 MB/s |
| 7 | 🇸🇪 Sweden / [*CIDR] VK t.me/rjsxrd | 🇸🇪 瑞典 | vless | app2.mdstm.com:443 | 626 ms | 2.75 MB/s |
| 8 | 🇵🇱 [VL] Польша #5686 / РосТуннель t.me/… | 🇵🇱 波兰 | vless | raskur.stroy-comp.site:443 | 1006 ms | 2.03 MB/s |
| 9 | 🇭🇰 [VL] Гонконг #3818 / РосТуннель t.me… | 🇸🇪 瑞典 | vless | block.krepmet.top:443 | 896 ms | 0.73 MB/s |
| 10 | AetrisVPN White list ┃ ✅ SNI: www.micro… | 🇺🇸 美国 | vless | webdisk.jaggyslawa.org:443 | 1518 ms | 0.64 MB/s |
| 11 | 🇺🇸 [VL] США #232 / РосТуннель t.me/rjsx… | 🇺🇸 美国 | vless | webdisk.jaggyslawa.org:443 | 1526 ms | 0.64 MB/s |
| 12 | 🇬🇧 [VL] Великобритания #501 / РосТуннел… | 🇺🇸 美国 | vless | xray1-direct-mci1-fs-ce.freesocks.work:443 | 210 ms | 16.34 MB/s |
| 13 | 美国_0101055370 t.me/rjsxrd | 🇺🇸 美国 | vless | hostelers-vocatives.freevideochats.org:443 | 248 ms | 10.77 MB/s |
| 14 | Бесплатный VPN tg:VLESSFORU 🇳🇱 t.me/rjs… | 🇳🇱 荷兰 | vless | nl02.oasisv.su:443 | 482 ms | 6.20 MB/s |
| 15 | AetrisVPN White list ┃ ✅ SNI: storage.y… | 🇪🇸 西班牙 | vless | de.axolab.org:443 | 5404 ms | 8.52 MB/s |
| 16 | 🇸🇪 Sweden [*CIDR] VK t.me/rjsxrd | 🇸🇪 瑞典 | vless | app2.mdstm.com:443 | 623 ms | 6.14 MB/s |
| 17 | Бесплатный VPN tg:VLESSFORU 🇷🇺 t.me/rjs… | 🇩🇪 德国 | vless | ru-royale-2.eurocast.work:443 | 691 ms | 5.22 MB/s |
| 18 | 🇬🇷 [VL] Греция #1144 / РосТуннель t.me/… | 🇺🇸 美国 | vless | 04535dt.us8.h1clayd.click:443 | 1214 ms | 3.96 MB/s |
| 19 | Бесплатный VPN tg:VLESSFORU 🇷🇺 t.me/rjs… | 🇵🇱 波兰 | vless | raskur.stroy-comp.site:443 | 1142 ms | 1.99 MB/s |
| 20 | LTE/5G Все операторы 🇪🇺 t.me/rjsxrd | 🇳🇱 荷兰 | vless | 81.163.22.118:443 | 1872 ms | 6.36 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
