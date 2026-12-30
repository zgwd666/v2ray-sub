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

- 最后更新：2026-12-30T00:59:54Z
- 输出节点：500 条（上限 500）
- 存活率：11370 / 15746（72.2%）
- 真实测速：选取 2000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 1037 个
- 订阅源：15 个，成功 15 个

| 协议 | 节点数 |
| --- | --- |
| vmess | 278 |
| vless | 86 |
| trojan | 0 |
| ss | 136 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 美国_123005893+M48 | 🇺🇸 美国 | ss | 173.232.201.9:19999 | 39 ms | 109.84 MB/s |
| 2 | US 🇺🇸 / @Raydikalx / EB9D6F | 🇺🇸 美国 | vmess | 173.232.201.26:1270 | 42 ms | 77.71 MB/s |
| 3 | US 🇺🇸 / @Raydikalx / B4F478 | 🇺🇸 美国 | vmess | 173.232.201.24:11371 | 37 ms | 74.08 MB/s |
| 4 | US 🇺🇸 / @Raydikalx / C30A19 | 🇺🇸 美国 | vmess | 173.232.201.60:11371 | 46 ms | 94.42 MB/s |
| 5 | US 🇺🇸 / @Raydikalx / 537AD8 | 🇺🇸 美国 | vmess | 173.232.201.33:11371 | 50 ms | 102.18 MB/s |
| 6 | US 🇺🇸 / @Raydikalx / 643D84 | 🇺🇸 美国 | vmess | 173.232.201.6:11371 | 43 ms | 73.96 MB/s |
| 7 | US 🇺🇸 / @Raydikalx / 9AD531 | 🇺🇸 美国 | ss | 173.232.201.27:19999 | 54 ms | 115.41 MB/s |
| 8 | US 🇺🇸 / @Raydikalx / FFB095 | 🇺🇸 美国 | vmess | 173.232.201.8:1270 | 44 ms | 73.44 MB/s |
| 9 | US 🇺🇸 / @Raydikalx / A6AF60 | 🇺🇸 美国 | vmess | 173.232.201.15:11371 | 46 ms | 75.89 MB/s |
| 10 | US 🇺🇸 / @Raydikalx / CE90F9 | 🇺🇸 美国 | vmess | 173.232.201.62:1270 | 44 ms | 72.21 MB/s |
| 11 | US 🇺🇸 / @Raydikalx / 5A10D5 | 🇺🇸 美国 | vmess | 173.232.201.26:1270 | 45 ms | 70.91 MB/s |
| 12 | US 🇺🇸 / @Raydikalx / 1A7FD6 | 🇺🇸 美国 | vmess | 173.232.201.8:1270 | 43 ms | 66.67 MB/s |
| 13 | US 🇺🇸 / @Raydikalx / 94351B | 🇺🇸 美国 | vmess | 45.86.50.8:1270 | 44 ms | 66.94 MB/s |
| 14 | US 🇺🇸 / @Raydikalx / 0FF398 | 🇺🇸 美国 | vmess | 45.86.50.6:11371 | 42 ms | 59.83 MB/s |
| 15 | US 🇺🇸 / @Raydikalx / B6D4C8 | 🇺🇸 美国 | vmess | 173.232.201.15:11371 | 48 ms | 70.09 MB/s |
| 16 | US 🇺🇸 / @Raydikalx / 2FDC42 | 🇺🇸 美国 | ss | 173.232.201.63:19999 | 49 ms | 70.46 MB/s |
| 17 | US 🇺🇸 / @Raydikalx / D18BAE | 🇺🇸 美国 | vmess | 173.232.201.6:11371 | 51 ms | 71.79 MB/s |
| 18 | US 🇺🇸 / @Raydikalx / EB9D6F | 🇺🇸 美国 | vmess | 173.232.201.26:1270 | 63 ms | 79.89 MB/s |
| 19 | US 🇺🇸 / @Raydikalx / C30A19 | 🇺🇸 美国 | vmess | 173.232.201.60:11371 | 65 ms | 107.49 MB/s |
| 20 | US 🇺🇸 / @Raydikalx / BA922B | 🇺🇸 美国 | ss | 45.86.50.18:19999 | 60 ms | 76.66 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
