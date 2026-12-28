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

- 最后更新：2026-12-28T04:29:22Z
- 输出节点：500 条（上限 500）
- 存活率：10941 / 13858（79.0%）
- 真实测速：选取 2000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 1275 个
- 订阅源：15 个，成功 15 个

| 协议 | 节点数 |
| --- | --- |
| vmess | 210 |
| vless | 77 |
| trojan | 0 |
| ss | 213 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | US 🇺🇸 / @Raydikalx / 9D1C60 | 🇺🇸 美国 | ss | 173.232.182.180:19999 | 53 ms | 59.02 MB/s |
| 2 | US 🇺🇸 / @Raydikalx / 84719E | 🇺🇸 美国 | ss | 173.232.182.117:19999 | 53 ms | 55.88 MB/s |
| 3 | US 🇺🇸 / @Raydikalx / 14F758 | 🇺🇸 美国 | ss | 173.232.182.126:19999 | 59 ms | 53.90 MB/s |
| 4 | 美国_1228076001+M48 | 🇺🇸 美国 | ss | 173.232.182.72:19999 | 52 ms | 49.85 MB/s |
| 5 | 🇺🇸US_734/1.4MB/s/A004-260618 [e609d84f8… | 🇺🇸 美国 | ss | 67.220.73.222:19999 | 57 ms | 48.38 MB/s |
| 6 | US 🇺🇸 / @Raydikalx / C6E575 | 🇺🇸 美国 | vmess | 173.232.182.107:1270 | 71 ms | 53.83 MB/s |
| 7 | US 🇺🇸 / @Raydikalx / 434118 | 🇺🇸 美国 | ss | 173.232.182.54:19999 | 57 ms | 46.96 MB/s |
| 8 | US 🇺🇸 / @Raydikalx / B8135A | 🇺🇸 美国 | vmess | 173.232.182.62:1270 | 72 ms | 54.56 MB/s |
| 9 | US 🇺🇸 / @Raydikalx / 3492A7 | 🇺🇸 美国 | ss | 216.106.178.169:19999 | 50 ms | 42.36 MB/s |
| 10 | US 🇺🇸 / @Raydikalx / A9752C | 🇺🇸 美国 | vmess | 173.232.182.62:1270 | 71 ms | 51.61 MB/s |
| 11 | US 🇺🇸 / @Raydikalx / 5F853B | 🇺🇸 美国 | vmess | 173.232.182.53:1270 | 76 ms | 54.75 MB/s |
| 12 | 美国_1228076074+H75 | 🇺🇸 美国 | ss | 38.64.138.149:19999 | 61 ms | 42.97 MB/s |
| 13 | US 🇺🇸 / @Raydikalx / 14767B | 🇺🇸 美国 | vmess | 173.232.182.161:1270 | 73 ms | 50.92 MB/s |
| 14 | US 🇺🇸 / @Raydikalx / 8FBB0C | 🇺🇸 美国 | vmess | 173.232.182.123:11371 | 74 ms | 51.28 MB/s |
| 15 | US 🇺🇸 / @Raydikalx / 1AE7EA | 🇺🇸 美国 | vmess | 173.232.182.35:1270 | 76 ms | 53.60 MB/s |
| 16 | US 🇺🇸 / @Raydikalx / EFBF00 | 🇺🇸 美国 | ss | 173.232.182.162:19999 | 59 ms | 41.18 MB/s |
| 17 | US 🇺🇸 / @Raydikalx / 51EFBC | 🇺🇸 美国 | vmess | 173.232.182.80:1270 | 74 ms | 51.14 MB/s |
| 18 | US 🇺🇸 / @Raydikalx / 39F69F | 🇺🇸 美国 | vless | 173.232.182.151:52014 | 69 ms | 45.78 MB/s |
| 19 | 🇺🇸US_1099/1.8MB/s/A004-260618 [09ffda86… | 🇺🇸 美国 | vless | 173.232.182.115:52014 | 71 ms | 48.14 MB/s |
| 20 | 🇺🇸US_470/1.4MB/s/F003-260618 [3fbe1c4f4… | 🇺🇸 美国 | ss | 38.114.121.185:19999 | 59 ms | 39.78 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
