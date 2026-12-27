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

- 最后更新：2026-12-27T08:09:13Z
- 输出节点：500 条（上限 500）
- 存活率：11224 / 15808（71.0%）
- 真实测速：选取 2000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 1067 个
- 订阅源：15 个，成功 15 个

| 协议 | 节点数 |
| --- | --- |
| vmess | 206 |
| vless | 70 |
| trojan | 0 |
| ss | 224 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | US 🇺🇸 / @Raydikalx / FDB976 | 🇺🇸 美国 | ss | 38.64.138.59:19999 | 44 ms | 46.42 MB/s |
| 2 | US 🇺🇸 / @Raydikalx / 6D2622 | 🇺🇸 美国 | ss | 173.232.182.108:19999 | 55 ms | 47.01 MB/s |
| 3 | US 🇺🇸 / @Raydikalx / 9D1C60 | 🇺🇸 美国 | ss | 173.232.182.180:19999 | 61 ms | 51.83 MB/s |
| 4 | US 🇺🇸 / @Raydikalx / 88EF5D | 🇺🇸 美国 | ss | 162.251.60.93:19999 | 60 ms | 46.57 MB/s |
| 5 | US 🇺🇸 / @Raydikalx / 7BB52A | 🇺🇸 美国 | ss | 162.251.61.46:19999 | 51 ms | 42.27 MB/s |
| 6 | US 🇺🇸 / @Raydikalx / 84719E | 🇺🇸 美国 | ss | 173.232.182.117:19999 | 56 ms | 43.27 MB/s |
| 7 | 🇺🇸US_1968/1.8MB/s/C001-260618 [a34794be… | 🇺🇸 美国 | vmess | 173.232.182.53:1270 | 71 ms | 55.78 MB/s |
| 8 | US 🇺🇸 / @Raydikalx / BF5E00 | 🇺🇸 美国 | ss | 38.114.121.145:19999 | 46 ms | 40.96 MB/s |
| 9 | 🇺🇸US_573/1.2MB/s/F003-260618 [ed629e6c9… | 🇺🇸 美国 | ss | 67.220.73.184:19999 | 51 ms | 40.92 MB/s |
| 10 | US 🇺🇸 / @Raydikalx / 505053 | 🇺🇸 美国 | ss | 173.232.182.72:19999 | 56 ms | 42.82 MB/s |
| 11 | US 🇺🇸 / @Raydikalx / 0DA704 | 🇺🇸 美国 | ss | 173.232.182.81:19999 | 70 ms | 49.09 MB/s |
| 12 | 🇺🇸US_2456/1.7MB/s/A004-260618 [6b9a6b25… | 🇺🇸 美国 | vmess | 173.232.182.150:11371 | 73 ms | 53.84 MB/s |
| 13 | US 🇺🇸 / @Raydikalx / 6B13F3 | 🇺🇸 美国 | ss | 216.152.155.211:19999 | 53 ms | 39.62 MB/s |
| 14 | US 🇺🇸 / @Raydikalx / 47E374 | 🇺🇸 美国 | ss | 173.232.182.9:19999 | 74 ms | 56.00 MB/s |
| 15 | US 🇺🇸 / @Raydikalx / E396D4 | 🇺🇸 美国 | vmess | 173.232.182.152:1270 | 69 ms | 46.11 MB/s |
| 16 | 🇺🇸US_755/1.7MB/s/A004-260618 [d80bb3082… | 🇺🇸 美国 | vmess | 173.232.182.161:1270 | 74 ms | 53.38 MB/s |
| 17 | US 🇺🇸 / @Raydikalx / B0AF1A | 🇺🇸 美国 | vmess | 173.232.182.134:1270 | 71 ms | 46.32 MB/s |
| 18 | US 🇺🇸 / @Raydikalx / 072F29 | 🇺🇸 美国 | vmess | 162.251.61.46:1270 | 71 ms | 46.03 MB/s |
| 19 | 🇺🇸US_566/1.3MB/s/F003-260618 [4a4a7ba04… | 🇺🇸 美国 | ss | 67.220.73.27:19999 | 45 ms | 36.60 MB/s |
| 20 | US 🇺🇸 / @Raydikalx / 0A9C33 | 🇺🇸 美国 | vmess | 173.232.182.53:1270 | 71 ms | 45.99 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
