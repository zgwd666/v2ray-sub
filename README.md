# v2ray-sub

自动聚合公开 V2ray 订阅源：抓取 → 解码 → 解析 → 去重 → TCP 初筛 → sing-box 真实测速（延迟 + 下载速度）→ 综合排序截断。每 6 小时由 GitHub Actions 自动更新，无需人工干预。

> 本项目只聚合公开分享的节点链接，不托管、不运营任何节点。公开免费节点安全性未知，请勿用于登录账号、支付等敏感操作；使用前请自行评估风险，并遵守所在地区的法律法规。

## 订阅地址

把下面的链接直接填进客户端（内容为 base64 编码的订阅，按延迟与下载速度综合排序，越靠前越好）：

每个节点名称末尾都带实测标签，例如 "原名 | 🇺🇸 美国 75ms 39.53MB/s"（地区取节点出口 IP 经 Cloudflare trace 查到的国家/地区，延迟为 sing-box 真实延迟，速度为 10MB 文件实测下载速度，统一用 MB/s 保留两位小数）；只过了 TCP 初筛、未实测的节点标 "未测速"。

| 文件 | 内容 | 链接 |
| --- | --- | --- |
| all.txt | 全部存活节点 | [https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt) |
| vmess.txt | 仅 vmess | [vmess.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vmess.txt) |
| vless.txt | 仅 vless | [vless.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vless.txt) |
| trojan.txt | 仅 trojan | [trojan.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/trojan.txt) |
| ss.txt | 仅 ss | [ss.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/ss.txt) |

## 当前状态

- 最后更新：2026-12-30T03:53:28Z
- 输出节点：750 条（上限 750）
- 存活率：11281 / 15678（72.0%）
- 真实测速：选取 5000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 2104 个
- 订阅源：15 个，成功 15 个
- 排序优先级：云端实测通过（非 Cloudflare 在前；端口档 443/8443/8080/2053 > 其余标准端口 > 末档，再按国内可用性打分（域名入口、grpc/ws、443/8443、vless 等）降序，再 vless 先于 vmess、非裸 tcp 先于裸 tcp，最后才按实测延迟/速度）> 非 Cloudflare 且 TCP 可达（按同套打分）> Cloudflare 入口补位；末档端口（1270、52014、>=10000）不用于补齐；Cloudflare 入口最多 150 条（本次 22 条，实测统计见 src/china.py）

| 协议 | 节点数 |
| --- | --- |
| vmess | 33 |
| vless | 702 |
| trojan | 2 |
| ss | 13 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CH 🇨🇭 / @Raydikalx / 4B9B00 | 🇨🇭 瑞士 | vless | ch3.skskks.top:8443 | 502 ms | 6.73 MB/s |
| 2 | KR 🇰🇷 / @Raydikalx / 3A670A | 🇩🇪 德国 | vless | 4dc0acg.de3.brisbyne.shop:443 | 604 ms | 9.11 MB/s |
| 3 | 🌀 CYBERPORTAL / CIDR White All RU / 🇫🇮 … | 🇫🇮 芬兰 | vless | ss.u1.1tut1.click:443 | 702 ms | 6.93 MB/s |
| 4 | 🇳🇴 Norway / 🌐 / [*CIDR] t.me/rjsxrd | 🇳🇴 挪威 | vless | ns.u1.1tut1.click:443 | 978 ms | 6.23 MB/s |
| 5 | RU 🇷🇺 / @Raydikalx / 86C90A | 🇺🇸 美国 | vless | us.u1.1tut1.click:443 | 1410 ms | 5.67 MB/s |
| 6 | KR 🇰🇷 / @Raydikalx / 6C2464 | 🇵🇱 波兰 | vless | dc56f0g.pl6.hopnode.icu:443 | 699 ms | 0.80 MB/s |
| 7 | IL 🇮🇱 / @Raydikalx / 5BA849 | 🇪🇸 西班牙 | vless | ec5a2bg.es2.hopnode.icu:443 | 1926 ms | 3.24 MB/s |
| 8 | IL 🇮🇱 / @Raydikalx / 802740 | 🇪🇸 西班牙 | vless | ec5a2bg.es2.hopnode.icu:443 | 1919 ms | 3.13 MB/s |
| 9 | 🇵🇱 Poland / 🌐 / [*CIDR] t.me/rjsxrd | 🇵🇱 波兰 | vless | pl.u1.1tut1.click:443 | 1155 ms | 0.30 MB/s |
| 10 | IL 🇮🇱 / @Raydikalx / D3FD69 | 🇳🇱 荷兰 | vless | 15b171g.nl7.h1clayd.click:443 | 1669 ms | 0.37 MB/s |
| 11 | 🇺🇿 [VL] Узбекистан #5235 / РосТуннель t… | 未知地区 | vless | 3ac64dg.msk5.hopnode.icu:443 | 967 ms | 0.06 MB/s |
| 12 | KR 🇰🇷 / @Raydikalx / FC45DD | 🇵🇱 波兰 | vless | bcfac2g.pl4.fernpath.top:443 | 1013 ms | 0.02 MB/s |
| 13 | IL 🇮🇱 / @Raydikalx / F59C9F | 未知地区 | vless | 717252g.nl8.h1clayd.click:443 | 5634 ms | 0.21 MB/s |
| 14 | Бесплатный VPN tg:VLESSFORU 🇩🇪 t.me/rjs… | 🇩🇪 德国 | vless | de4.seliora.ru:8443 | 428 ms | 8.25 MB/s |
| 15 | US 🇺🇸 / @Raydikalx / 177435 | 🇺🇸 美国 | vless | aws26-31bb.ir-learn.com:443 | 180 ms | 23.25 MB/s |
| 16 | US 🇺🇸 / @Raydikalx / 477FD8 | 🇺🇸 美国 | vless | aws25-1c33.ir-learn.com:443 | 210 ms | 22.33 MB/s |
| 17 | CA 🇨🇦 / @Raydikalx / 371439 | 🇨🇦 加拿大 | vless | aws21-d83b.ir-learn.com:443 | 193 ms | 20.36 MB/s |
| 18 | 🌀 CYBERPORTAL / White Keys #908 t.me/rj… | 🇨🇦 加拿大 | vless | aws21-d83b.ir-learn.com:443 | 196 ms | 19.69 MB/s |
| 19 | US 🇺🇸 / @Raydikalx / A929BE | 🇺🇸 美国 | vless | aws27-a0b2.ir-learn.com:443 | 393 ms | 10.27 MB/s |
| 20 | IE 🇮🇪 / @Raydikalx / 6BB74A | 🇮🇪 爱尔兰 | vless | aws23-5f99.ir-learn.com:443 | 442 ms | 8.12 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
