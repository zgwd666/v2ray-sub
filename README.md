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
| [local/all.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/local/all.txt) | 本机网络实测版：由本机运行 `src/local_update.py` 生成，节点在本机网络里实测可连、按本机延迟与速度排序（其余文件在云端测速，国内网络可能连不上） | [https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/local/all.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/local/all.txt) |

## 当前状态

- 最后更新：2026-12-29T23:08:31Z
- 输出节点：500 条（上限 500）
- 存活率：10513 / 14944（70.3%）
- 真实测速：选取 2000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 1171 个
- 订阅源：15 个，成功 15 个

| 协议 | 节点数 |
| --- | --- |
| vmess | 133 |
| vless | 87 |
| trojan | 0 |
| ss | 280 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | US 🇺🇸 / @Raydikalx / ADDC5A | 🇺🇸 美国 | ss | 172.111.38.151:19999 | 30 ms | 66.56 MB/s |
| 2 | US 🇺🇸 / @Raydikalx / 0FE68C | 🇺🇸 美国 | vmess | 185.230.230.6:11371 | 40 ms | 75.79 MB/s |
| 3 | US 🇺🇸 / @Raydikalx / E1DF45 | 🇺🇸 美国 | vmess | 185.230.230.17:1270 | 42 ms | 103.15 MB/s |
| 4 | US 🇺🇸 / @Raydikalx / 936931 | 🇺🇸 美国 | vmess | 45.86.51.15:11371 | 40 ms | 63.25 MB/s |
| 5 | US 🇺🇸 / @Raydikalx / 062D69 | 🇺🇸 美国 | vmess | 172.111.38.232:1270 | 41 ms | 67.43 MB/s |
| 6 | US 🇺🇸 / @Raydikalx / 30D206 | 🇺🇸 美国 | vmess | 185.230.230.8:1270 | 45 ms | 98.22 MB/s |
| 7 | US 🇺🇸 / @Raydikalx / FE0D35 | 🇺🇸 美国 | vmess | 185.230.230.15:11371 | 47 ms | 76.32 MB/s |
| 8 | US 🇺🇸 / @Raydikalx / 943FAE | 🇺🇸 美国 | vmess | 38.107.226.5:1270 | 45 ms | 52.43 MB/s |
| 9 | 南非_123005001+M52 | 🇺🇸 美国 | ss | 185.230.230.9:19999 | 48 ms | 77.76 MB/s |
| 10 | US 🇺🇸 / @Raydikalx / 983B1B | 🇺🇸 美国 | ss | 142.202.49.107:19999 | 38 ms | 42.03 MB/s |
| 11 | 美国_1230055913+H89 | 🇺🇸 美国 | ss | 172.111.38.71:19999 | 31 ms | 39.21 MB/s |
| 12 | US 🇺🇸 / @Raydikalx / 6DB7D4 | 🇺🇸 美国 | vless | 185.230.230.16:52014 | 48 ms | 69.96 MB/s |
| 13 | US 🇺🇸 / @Raydikalx / D57224 | 🇺🇸 美国 | vmess | 172.111.38.246:1270 | 47 ms | 56.30 MB/s |
| 14 | US 🇺🇸 / @Raydikalx / 5511A9 | 🇺🇸 美国 | vless | 38.107.226.140:52014 | 43 ms | 42.08 MB/s |
| 15 | 🌀 CYBERPORTAL / White Keys #291 t.me/rj… | 🇺🇸 美国 | ss | 38.107.226.37:19999 | 42 ms | 38.48 MB/s |
| 16 | US 🇺🇸 / @Raydikalx / DC59BD | 🇺🇸 美国 | ss | 23.154.136.104:19999 | 48 ms | 48.09 MB/s |
| 17 | US 🇺🇸 / @Raydikalx / F0D5C6 | 🇺🇸 美国 | vless | 23.21.78.224:443 | 54 ms | 74.85 MB/s |
| 18 | US 🇺🇸 / @Raydikalx / 6BCF84 | 🇺🇸 美国 | vmess | 38.107.226.205:1270 | 45 ms | 40.07 MB/s |
| 19 | US 🇺🇸 / @Raydikalx / E1AD96 | 🇺🇸 美国 | ss | 157.254.25.9:19999 | 50 ms | 47.93 MB/s |
| 20 | US 🇺🇸 / @Raydikalx / CF9068 | 🇺🇸 美国 | ss | 67.220.95.38:19999 | 43 ms | 36.06 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
