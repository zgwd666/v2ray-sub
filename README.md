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

- 最后更新：2026-12-27T21:54:54Z
- 输出节点：500 条（上限 500）
- 存活率：9917 / 12860（77.1%）
- 真实测速：选取 2000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 1351 个
- 订阅源：15 个，成功 15 个

| 协议 | 节点数 |
| --- | --- |
| vmess | 256 |
| vless | 67 |
| trojan | 0 |
| ss | 177 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | US 🇺🇸 / @Raydikalx / C1D978 | 🇺🇸 美国 | vmess | 173.232.182.116:1270 | 57 ms | 52.67 MB/s |
| 2 | 🇺🇸US_1815/1.8MB/s/P002-260618 [acd5956d… | 🇺🇸 美国 | vmess | 173.232.182.71:1270 | 63 ms | 57.38 MB/s |
| 3 | US 🇺🇸 / @Raydikalx / 2078D3 | 🇺🇸 美国 | vmess | 173.232.182.71:1270 | 66 ms | 57.45 MB/s |
| 4 | 🇺🇸US_1520/1.3MB/s/M003-260806 [088c83f0… | 🇺🇸 美国 | vmess | 173.232.182.107:1270 | 63 ms | 48.31 MB/s |
| 5 | 🇺🇸US_2165/1.7MB/s/A004-260618 [4d6edfc1… | 🇺🇸 美国 | vmess | 173.232.182.125:1270 | 72 ms | 74.94 MB/s |
| 6 | US 🇺🇸 / @Raydikalx / EBA29F | 🇺🇸 美国 | vmess | 173.232.182.51:11371 | 69 ms | 54.02 MB/s |
| 7 | US 🇺🇸 / @Raydikalx / A9752C | 🇺🇸 美国 | vmess | 173.232.182.62:1270 | 72 ms | 57.16 MB/s |
| 8 | US 🇺🇸 / @Raydikalx / F8462F | 🇺🇸 美国 | ss | 38.68.134.94:19999 | 60 ms | 40.84 MB/s |
| 9 | US 🇺🇸 / @Raydikalx / 0C3F28 | 🇺🇸 美国 | vmess | 173.232.182.80:1270 | 56 ms | 35.95 MB/s |
| 10 | US 🇺🇸 / @Raydikalx / 1911D6 | 🇺🇸 美国 | ss | 173.232.182.144:19999 | 73 ms | 48.19 MB/s |
| 11 | US 🇺🇸 / @Raydikalx / 216301 | 🇺🇸 美国 | vmess | 173.232.182.159:11371 | 77 ms | 66.45 MB/s |
| 12 | US 🇺🇸 / @Raydikalx / 0C6F5A | 🇺🇸 美国 | ss | 173.232.182.45:19999 | 67 ms | 41.85 MB/s |
| 13 | [OpenRay] 🇺🇸US-1252 | 🇺🇸 美国 | vmess | 173.232.182.159:11371 | 53 ms | 33.21 MB/s |
| 14 | US 🇺🇸 / @Raydikalx / 98AF7D | 🇺🇸 美国 | vmess | 173.232.182.44:1270 | 73 ms | 43.35 MB/s |
| 15 | US 🇺🇸 / @Raydikalx / 47E374 | 🇺🇸 美国 | ss | 173.232.182.9:19999 | 53 ms | 31.36 MB/s |
| 16 | US 🇺🇸 / @Raydikalx / 3A1EE5 | 🇺🇸 美国 | ss | 173.232.182.153:19999 | 45 ms | 30.98 MB/s |
| 17 | 🇺🇸US_1785/1.8MB/s/A004-260618 [2d03a60c… | 🇺🇸 美国 | ss | 38.68.135.153:19999 | 68 ms | 37.37 MB/s |
| 18 | 🇺🇸US_1908/1.8MB/s/A004-260618 [5c1a165b… | 🇺🇸 美国 | vmess | 173.232.182.134:1270 | 77 ms | 46.49 MB/s |
| 19 | 🇺🇸US_1417/1.7MB/s [1190f2113e77] | 🇺🇸 美国 | vless | 173.232.182.169:52014 | 71 ms | 37.06 MB/s |
| 20 | US 🇺🇸 / @Raydikalx / 14F758 | 🇺🇸 美国 | ss | 173.232.182.126:19999 | 63 ms | 32.20 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
