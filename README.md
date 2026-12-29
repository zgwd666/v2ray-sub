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
| ss.txt | 仅 ss | [ss.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/ss.txt) |

## 当前状态

- 最后更新：2026-12-29T14:32:37Z
- 输出节点：500 条（上限 500）
- 存活率：10351 / 14786（70.0%）
- 真实测速：选取 2000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 1090 个
- 订阅源：15 个，成功 15 个

| 协议 | 节点数 |
| --- | --- |
| vmess | 98 |
| vless | 96 |
| trojan | 0 |
| ss | 306 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | US 🇺🇸 / @Raydikalx / D0250E | 🇺🇸 美国 | vless | 5.161.29.23:443 | 38 ms | 112.99 MB/s |
| 2 | US 🇺🇸 / @Raydikalx / C232C4 | 🇺🇸 美国 | ss | 185.230.230.9:19999 | 34 ms | 66.07 MB/s |
| 3 | US 🇺🇸 / @Raydikalx / F4EE7D | 🇺🇸 美国 | vmess | 185.230.230.15:11371 | 42 ms | 75.73 MB/s |
| 4 | US 🇺🇸 / @Raydikalx / 4B6512 | 🇺🇸 美国 | vmess | 185.230.230.15:11371 | 43 ms | 94.49 MB/s |
| 5 | 🇺🇸[www.v2nodes.com] ss-US-1627... #5 | 🇺🇸 美国 | ss | 216.106.176.112:19999 | 33 ms | 49.66 MB/s |
| 6 | US 🇺🇸 / @Raydikalx / 7245EF | 🇺🇸 美国 | vmess | 142.202.49.106:11371 | 40 ms | 53.53 MB/s |
| 7 | US 🇺🇸 / @Raydikalx / FE0D35 | 🇺🇸 美国 | vmess | 185.230.230.15:11371 | 46 ms | 93.25 MB/s |
| 8 | US 🇺🇸 / @Raydikalx / B1DC5A | 🇺🇸 美国 | ss | 67.220.95.27:19999 | 35 ms | 46.12 MB/s |
| 9 | US 🇺🇸 / @Raydikalx / 30D206 | 🇺🇸 美国 | vmess | 185.230.230.8:1270 | 49 ms | 98.04 MB/s |
| 10 | 美国_1229216186+L25 | 🇺🇸 美国 | ss | 172.111.38.47:19999 | 36 ms | 43.79 MB/s |
| 11 | 🌀 CYBERPORTAL / White Keys #291 t.me/rj… | 🇺🇸 美国 | ss | 38.107.226.37:19999 | 41 ms | 46.26 MB/s |
| 12 | 美国_122921539+H | 🇺🇸 美国 | ss | 172.111.38.103:19999 | 46 ms | 52.64 MB/s |
| 13 | US 🇺🇸 / @Raydikalx / C24D0A | 🇺🇸 美国 | ss | 45.86.51.9:19999 | 44 ms | 49.39 MB/s |
| 14 | US 🇺🇸 / @Raydikalx / F4829E | 🇺🇸 美国 | vmess | 45.86.51.6:11371 | 52 ms | 91.59 MB/s |
| 15 | US 🇺🇸 / @Raydikalx / 3028A2 | 🇺🇸 美国 | ss | 216.106.176.239:19999 | 40 ms | 42.70 MB/s |
| 16 | US 🇺🇸 / @Raydikalx / A7773E | 🇺🇸 美国 | vless | 142.202.49.74:52014 | 46 ms | 47.42 MB/s |
| 17 | US 🇺🇸 / @Raydikalx / 86CE23 | 🇺🇸 美国 | vmess | 67.220.95.43:1270 | 49 ms | 49.91 MB/s |
| 18 | US 🇺🇸 / @Raydikalx / ACA1AF | 🇺🇸 美国 | ss | 66.163.122.95:19999 | 42 ms | 41.74 MB/s |
| 19 | 🇺🇸 United States (сервер) / 🇺🇸 United S… | 🇺🇸 美国 | ss | 40.160.86.43:8388 | 43 ms | 42.36 MB/s |
| 20 | US 🇺🇸 / @Raydikalx / 6CFE43 | 🇺🇸 美国 | ss | 38.86.135.39:19999 | 33 ms | 38.35 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
