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

- 最后更新：2026-12-27T12:38:51Z
- 输出节点：500 条（上限 500）
- 存活率：10646 / 15235（69.9%）
- 真实测速：选取 2000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 1096 个
- 订阅源：15 个，成功 15 个

| 协议 | 节点数 |
| --- | --- |
| vmess | 204 |
| vless | 66 |
| trojan | 0 |
| ss | 230 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | US 🇺🇸 / @Raydikalx / 1911D6 | 🇺🇸 美国 | ss | 173.232.182.144:19999 | 55 ms | 55.70 MB/s |
| 2 | US 🇺🇸 / @Raydikalx / B49DFF | 🇺🇸 美国 | ss | 67.220.73.115:19999 | 54 ms | 51.49 MB/s |
| 3 | US 🇺🇸 / @Raydikalx / 02DAFC | 🇺🇸 美国 | ss | 162.251.60.31:19999 | 59 ms | 53.90 MB/s |
| 4 | 🇺🇸US_152/1.2MB/s/A004-260618 [2331041ec… | 🇺🇸 美国 | vmess | 162.251.60.97:1270 | 59 ms | 47.70 MB/s |
| 5 | US 🇺🇸 / @Raydikalx / F26EF1 | 🇺🇸 美国 | ss | 173.232.182.99:19999 | 51 ms | 42.48 MB/s |
| 6 | US 🇺🇸 / @Raydikalx / F367B9 | 🇺🇸 美国 | ss | 38.83.113.86:19999 | 61 ms | 46.33 MB/s |
| 7 | US 🇺🇸 / @Raydikalx / 806C8B | 🇺🇸 美国 | ss | 38.128.66.119:19999 | 53 ms | 41.70 MB/s |
| 8 | US 🇺🇸 / @Raydikalx / B1ABF4 | 🇺🇸 美国 | ss | 38.68.134.131:19999 | 61 ms | 43.52 MB/s |
| 9 | US 🇺🇸 / @Raydikalx / E624FB | 🇺🇸 美国 | vmess | 173.232.182.105:11371 | 70 ms | 53.48 MB/s |
| 10 | US 🇺🇸 / @Raydikalx / A638D9 | 🇺🇸 美国 | ss | 38.114.121.152:19999 | 64 ms | 44.60 MB/s |
| 11 | US 🇺🇸 / @Raydikalx / 0826FC | 🇺🇸 美国 | vless | 216.152.155.200:52014 | 72 ms | 49.40 MB/s |
| 12 | US 🇺🇸 / @Raydikalx / BA5F47 | 🇺🇸 美国 | ss | 38.68.134.239:19999 | 57 ms | 38.39 MB/s |
| 13 | US 🇺🇸 / @Raydikalx / 9D1C60 | 🇺🇸 美国 | ss | 173.232.182.180:19999 | 54 ms | 35.92 MB/s |
| 14 | 🇺🇸US_140/972KB/s/A004-260618 [78d6a59af… | 🇺🇸 美国 | vmess | 38.64.138.135:1270 | 73 ms | 44.69 MB/s |
| 15 | US 🇺🇸 / @Raydikalx / B471ED | 🇺🇸 美国 | vless | 38.64.138.224:52014 | 67 ms | 40.09 MB/s |
| 16 | US 🇺🇸 / @Raydikalx / 54BA68 | 🇺🇸 美国 | ss | 38.68.135.153:19999 | 57 ms | 36.19 MB/s |
| 17 | US 🇺🇸 / @Raydikalx / 0EC4B2 | 🇺🇸 美国 | ss | 38.128.66.32:19999 | 69 ms | 41.48 MB/s |
| 18 | US 🇺🇸 / @Raydikalx / E46FCF | 🇺🇸 美国 | vmess | 173.232.182.24:11371 | 73 ms | 43.47 MB/s |
| 19 | US 🇺🇸 / @Raydikalx / 124284 | 🇺🇸 美国 | ss | 38.64.138.241:19999 | 57 ms | 35.50 MB/s |
| 20 | 🇺🇸US_856/1.2MB/s/C001-260618 [10a49842f… | 🇺🇸 美国 | vmess | 173.232.182.132:11371 | 71 ms | 41.16 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
