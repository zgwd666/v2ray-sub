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

## 当前状态

- 最后更新：2026-12-30T02:34:05Z
- 输出节点：1500 条（上限 1500）
- 存活率：11362 / 15758（72.1%）
- 真实测速：选取 5000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 2135 个
- 订阅源：15 个，成功 15 个
- 排序优先级：云端实测通过（非 Cloudflare 在前）> 非 Cloudflare 且 TCP 可达（按域名入口、ws、TLS、443/80 等特征打分）> Cloudflare 入口补位；Cloudflare 入口最多 150 条（本次 0 条，实测统计见 src/china.py）

| 协议 | 节点数 |
| --- | --- |
| vmess | 1141 |
| vless | 359 |
| trojan | 0 |
| ss | 0 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | US 🇺🇸 / @Raydikalx / 65D33B | 🇺🇸 美国 | vmess | 45.86.51.17:1270 | 39 ms | 107.89 MB/s |
| 2 | US 🇺🇸 / @Raydikalx / E1DF45 | 🇺🇸 美国 | vmess | 185.230.230.17:1270 | 39 ms | 99.34 MB/s |
| 3 | US 🇺🇸 / @Raydikalx / 0FE68C | 🇺🇸 美国 | vmess | 185.230.230.6:11371 | 37 ms | 66.12 MB/s |
| 4 | US 🇺🇸 / @Raydikalx / F4829E | 🇺🇸 美国 | vmess | 45.86.51.6:11371 | 37 ms | 64.49 MB/s |
| 5 | US 🇺🇸 / @Raydikalx / D57224 | 🇺🇸 美国 | vmess | 172.111.38.246:1270 | 38 ms | 58.77 MB/s |
| 6 | US 🇺🇸 / @Raydikalx / 062D69 | 🇺🇸 美国 | vmess | 172.111.38.232:1270 | 39 ms | 62.92 MB/s |
| 7 | 🇿🇦 [VL] ЮАР #2167 / РосТуннель t.me/rjs… | 🇺🇸 美国 | vless | 185.230.230.16:52014 | 43 ms | 83.44 MB/s |
| 8 | 🏳️ ShatakVPN 952966 | 🇺🇸 美国 | vmess | 45.86.51.17:1270 | 46 ms | 84.91 MB/s |
| 9 | US 🇺🇸 / @Raydikalx / 2AF617 | 🇺🇸 美国 | vless | 45.86.51.7:52014 | 48 ms | 101.26 MB/s |
| 10 | US 🇺🇸 / @Raydikalx / 177435 | 🇺🇸 美国 | vless | aws26-31bb.ir-learn.com:443 | 51 ms | 90.60 MB/s |
| 11 | US 🇺🇸 / @Raydikalx / 2314F7 | 🇺🇸 美国 | vmess | 67.220.95.49:1270 | 44 ms | 52.30 MB/s |
| 12 | US 🇺🇸 / @Raydikalx / 91D949 | 🇺🇸 美国 | vless | 45.86.51.16:52014 | 49 ms | 70.16 MB/s |
| 13 | US 🇺🇸 / @Raydikalx / 6006DB | 🇺🇸 美国 | vless | 100.62.176.71:443 | 53 ms | 93.81 MB/s |
| 14 | US 🇺🇸 / @Raydikalx / 943FAE | 🇺🇸 美国 | vmess | 38.107.226.5:1270 | 47 ms | 53.68 MB/s |
| 15 | US 🇺🇸 / @Raydikalx / 09174D | 🇺🇸 美国 | vmess | 38.86.135.210:1270 | 52 ms | 58.63 MB/s |
| 16 | US 🇺🇸 / @Raydikalx / 30D206 | 🇺🇸 美国 | vmess | 185.230.230.8:1270 | 54 ms | 59.81 MB/s |
| 17 | US 🇺🇸 / @Raydikalx / D3AF35 | 🇺🇸 美国 | vmess | 142.202.49.105:1270 | 39 ms | 36.73 MB/s |
| 18 | US 🇺🇸 / @Raydikalx / 14836B | 🇺🇸 美国 | vmess | 67.220.95.49:1270 | 52 ms | 52.55 MB/s |
| 19 | US 🇺🇸 / @Raydikalx / E3BE8A | 🇺🇸 美国 | vless | 67.220.95.38:52014 | 41 ms | 36.87 MB/s |
| 20 | US 🇺🇸 / @Raydikalx / FE0D35 | 🇺🇸 美国 | vmess | 185.230.230.15:11371 | 67 ms | 90.24 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
