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

- 最后更新：2026-12-29T01:32:57Z
- 输出节点：500 条（上限 500）
- 存活率：11523 / 16067（71.7%）
- 真实测速：选取 2000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 1082 个
- 订阅源：15 个，成功 15 个

| 协议 | 节点数 |
| --- | --- |
| vmess | 227 |
| vless | 70 |
| trojan | 0 |
| ss | 203 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 🇺🇸US_1749/2.0MB/s/M003-260806 [11a32897… | 🇺🇸 美国 | ss | 173.232.182.153:19999 | 60 ms | 54.98 MB/s |
| 2 | US 🇺🇸 / @Raydikalx / 0DA704 | 🇺🇸 美国 | ss | 173.232.182.81:19999 | 62 ms | 56.58 MB/s |
| 3 | 🇺🇸US_2078/2.0MB/s/A004-260618 [cc0ef096… | 🇺🇸 美国 | ss | 173.232.182.180:19999 | 65 ms | 56.12 MB/s |
| 4 | US 🇺🇸 / @Raydikalx / B7B1E7 | 🇺🇸 美国 | ss | 173.232.182.135:19999 | 59 ms | 45.09 MB/s |
| 5 | US 🇺🇸 / @Raydikalx / 3FF4F8 | 🇺🇸 美国 | vmess | 173.232.182.143:1270 | 74 ms | 50.88 MB/s |
| 6 | US 🇺🇸 / @Raydikalx / 505053 | 🇺🇸 美国 | ss | 173.232.182.72:19999 | 56 ms | 41.67 MB/s |
| 7 | US 🇺🇸 / @Raydikalx / 3BF4A3 | 🇺🇸 美国 | vmess | 173.232.182.168:11371 | 71 ms | 50.05 MB/s |
| 8 | 🇺🇸US_618/2.1MB/s/A004-260618 [3409ee0a5… | 🇺🇸 美国 | ss | 173.232.182.162:19999 | 69 ms | 47.70 MB/s |
| 9 | @v2ray313 کانالمون 🇩🇪 | 🇺🇸 美国 | vmess | 173.232.182.80:1270 | 77 ms | 52.01 MB/s |
| 10 | US 🇺🇸 / @Raydikalx / 052353 | 🇺🇸 美国 | vmess | 173.232.182.44:1270 | 79 ms | 55.23 MB/s |
| 11 | US 🇺🇸 / @Raydikalx / 103DA0 | 🇺🇸 美国 | vmess | 173.232.182.179:1270 | 78 ms | 53.24 MB/s |
| 12 | US 🇺🇸 / @Raydikalx / AFB3C9 | 🇺🇸 美国 | vmess | 173.232.182.170:1270 | 78 ms | 51.68 MB/s |
| 13 | [OpenRay] 🇺🇸US-1837 | 🇺🇸 美国 | vmess | 173.232.182.51:11371 | 79 ms | 52.13 MB/s |
| 14 | US 🇺🇸 / @Raydikalx / 1E2D83 | 🇺🇸 美国 | vmess | 173.232.182.42:11371 | 79 ms | 51.20 MB/s |
| 15 | US 🇺🇸 / @Raydikalx / 6BC5FB | 🇺🇸 美国 | vmess | 173.232.182.125:1270 | 81 ms | 54.68 MB/s |
| 16 | 🇺🇸US_1725/2.0MB/s/A004-260618 [4933e4aa… | 🇺🇸 美国 | ss | 173.232.182.171:19999 | 61 ms | 37.95 MB/s |
| 17 | US 🇺🇸 / @Raydikalx / 0C4A32 | 🇺🇸 美国 | vmess | 173.232.182.60:11371 | 80 ms | 51.87 MB/s |
| 18 | US 🇺🇸 / @Raydikalx / 25D5A2 | 🇺🇸 美国 | vless | 173.232.182.142:52014 | 75 ms | 43.20 MB/s |
| 19 | US 🇺🇸 / @Raydikalx / A38D49 | 🇺🇸 美国 | vmess | 173.232.182.33:11371 | 82 ms | 54.31 MB/s |
| 20 | US 🇺🇸 / @Raydikalx / A18B9F | 🇺🇸 美国 | ss | 38.68.134.29:19999 | 62 ms | 37.39 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
