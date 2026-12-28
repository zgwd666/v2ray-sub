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

- 最后更新：2026-12-28T15:29:59Z
- 输出节点：500 条（上限 500）
- 存活率：10692 / 13916（76.8%）
- 真实测速：选取 2000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 939 个
- 订阅源：15 个，成功 15 个

| 协议 | 节点数 |
| --- | --- |
| vmess | 282 |
| vless | 84 |
| trojan | 0 |
| ss | 134 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | US 🇺🇸 / @Raydikalx / 638286 | 🇺🇸 美国 | ss | 188.208.51.18:19999 | 35 ms | 65.28 MB/s |
| 2 | US 🇺🇸 / @Raydikalx / C887C1 | 🇺🇸 美国 | vmess | 188.208.51.6:11371 | 39 ms | 62.25 MB/s |
| 3 | US 🇺🇸 / @Raydikalx / CDEF34 | 🇺🇸 美国 | vmess | 188.208.51.8:1270 | 44 ms | 63.27 MB/s |
| 4 | US 🇺🇸 / @Raydikalx / 63DD44 | 🇺🇸 美国 | ss | 173.232.201.36:19999 | 49 ms | 76.60 MB/s |
| 5 | US 🇺🇸 / @Raydikalx / 9AD531 | 🇺🇸 美国 | ss | 173.232.201.27:19999 | 35 ms | 60.79 MB/s |
| 6 | @FarazV2ray | 🇺🇸 美国 | vmess | 84.17.41.2:18000 | 47 ms | 66.43 MB/s |
| 7 | 未知87 47.1MB/s | 🇺🇸 美国 | vmess | 84.17.41.2:18000 | 48 ms | 66.85 MB/s |
| 8 | 🇺🇸US_582/1.7MB/s/C001-260618 [038812e5c… | 🇺🇸 美国 | vmess | 188.208.51.8:1270 | 51 ms | 73.97 MB/s |
| 9 | 🇺🇸US_1105/2.0MB/s/A004-260618 [8c10b0af… | 🇺🇸 美国 | vmess | 173.232.201.15:11371 | 52 ms | 74.11 MB/s |
| 10 | 🇺🇸US_1296/2.0MB/s/A004-260618 [57d59d75… | 🇺🇸 美国 | vmess | 173.232.201.26:1270 | 44 ms | 61.63 MB/s |
| 11 | US 🇺🇸 / @Raydikalx / ACA24A | 🇺🇸 美国 | vmess | 188.208.51.15:11371 | 39 ms | 57.38 MB/s |
| 12 | 🇺🇸US_1685/2.4MB/s/A004-260618 [5a882da3… | 🇺🇸 美国 | ss | 173.232.201.63:19999 | 48 ms | 61.17 MB/s |
| 13 | 🇺🇸US_982/2.0MB/s/A004-260618 [b8014d3bc… | 🇺🇸 美国 | vmess | 173.232.201.62:1270 | 54 ms | 71.87 MB/s |
| 14 | US 🇺🇸 / @Raydikalx / 723C10 | 🇺🇸 美国 | vless | 44.227.253.200:443 | 56 ms | 83.25 MB/s |
| 15 | 🇺🇸US_1683/2.0MB/s/A004-260618 [e396aebd… | 🇺🇸 美国 | ss | 173.232.201.54:19999 | 45 ms | 57.57 MB/s |
| 16 | 🇺🇸US_58/1.5MB/s/A004-260618 [d4d96df82f… | 🇺🇸 美国 | vmess | 188.208.51.15:11371 | 58 ms | 92.74 MB/s |
| 17 | US 🇺🇸 / @Raydikalx / B4F478 | 🇺🇸 美国 | vmess | 173.232.201.24:11371 | 44 ms | 51.06 MB/s |
| 18 | Telegram 👉🏼 @planB_net • 11 | 🇺🇸 美国 | vmess | 84.17.41.2:18000 | 54 ms | 62.80 MB/s |
| 19 | @vmesskhodam | 🇺🇸 美国 | vmess | 84.17.41.2:18000 | 39 ms | 41.35 MB/s |
| 20 | US 🇺🇸 / @Raydikalx / 3A1E2F | 🇺🇸 美国 | vmess | 84.17.41.2:18000 | 40 ms | 43.99 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
