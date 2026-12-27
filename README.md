# v2ray-sub

自动聚合公开 V2ray 订阅源：抓取 → 解码 → 解析 → 去重 → TCP 初筛 → sing-box 真实测速（延迟 + 下载速度）→ 综合排序截断。每 6 小时由 GitHub Actions 自动更新，无需人工干预。

> 本项目只聚合公开分享的节点链接，不托管、不运营任何节点。公开免费节点安全性未知，请勿用于登录账号、支付等敏感操作；使用前请自行评估风险，并遵守所在地区的法律法规。

## 订阅地址

把下面的链接直接填进客户端（内容为 base64 编码的订阅，按延迟与下载速度综合排序，越靠前越好）：

| 文件 | 内容 | 链接 |
| --- | --- | --- |
| all.txt | 全部存活节点 | [https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt) |
| vmess.txt | 仅 vmess | [vmess.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vmess.txt) |
| vless.txt | 仅 vless | [vless.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vless.txt) |
| trojan.txt | 仅 trojan | [trojan.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/trojan.txt) |
| ss.txt | 仅 ss | [ss.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/ss.txt) |

## 当前状态

- 最后更新：2026-12-27T05:37:41Z
- 输出节点：500 条（上限 500）
- 存活率：10622 / 15092（70.4%）
- 真实测速：选取 2000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 863 个
- 订阅源：15 个，成功 15 个

| 协议 | 节点数 |
| --- | --- |
| vmess | 289 |
| vless | 91 |
| trojan | 1 |
| ss | 119 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- |
| 1 | US 🇺🇸 / @Raydikalx / B9C130 | vmess | 45.86.49.17:1270 | 54 ms | 161.2 MB/s |
| 2 | 🇺🇸US_1680/2.9MB/s/A004-260618 [477cf968… | vmess | 45.86.49.15:11371 | 52 ms | 88.2 MB/s |
| 3 | US 🇺🇸 / @Raydikalx / E8FECA | vless | 146.235.213.231:8443 | 49 ms | 61.7 MB/s |
| 4 | 🇺🇸US_2/1.0MB/s | ss | 185.116.173.18:19999 | 54 ms | 73.2 MB/s |
| 5 | 🇺🇸[www.v2nodes.com] ss-US-1626... #3 | ss | 158.173.4.9:19999 | 55 ms | 74.5 MB/s |
| 6 | 🇺🇸US_736/3.0MB/s/A004-260618 [84d4972b2… | vmess | 45.86.49.17:1270 | 57 ms | 114.5 MB/s |
| 7 | US 🇺🇸 / @Raydikalx / 6DD040 | vmess | 167.88.61.119:1270 | 54 ms | 66.0 MB/s |
| 8 | US 🇺🇸 / @Raydikalx / 3B5C9D | ss | 45.86.49.9:19999 | 53 ms | 51.5 MB/s |
| 9 | 🇺🇸US_220/2.2MB/s/A004-260618 [ac94830bf… | vmess | 169.197.142.68:1270 | 55 ms | 53.2 MB/s |
| 10 | US 🇺🇸 / @Raydikalx / 933A5F | ss | 169.197.142.21:19999 | 44 ms | 40.2 MB/s |
| 11 | 🇬🇧 英国 / GBR 3 | vmess | 176.126.192.15:11371 | 58 ms | 60.0 MB/s |
| 12 | US 🇺🇸 / @Raydikalx / 8EBCE8 | ss | 172.252.128.45:19999 | 58 ms | 48.7 MB/s |
| 13 | US 🇺🇸 / @Raydikalx / CEB60E | ss | 158.173.4.209:19999 | 47 ms | 38.5 MB/s |
| 14 | US 🇺🇸 / @Raydikalx / A92B42 | vmess | 158.173.4.8:1270 | 59 ms | 48.6 MB/s |
| 15 | @fastkanfig | vmess | 185.122.130.24:11371 | 61 ms | 47.8 MB/s |
| 16 | US 🇺🇸 / @Raydikalx / 76D7E8 | ss | 172.252.128.36:19999 | 64 ms | 53.7 MB/s |
| 17 | 🇺🇸 美国 / USA #2 | vless | 146.235.213.231:8443 | 69 ms | 121.3 MB/s |
| 18 | US 🇺🇸 / @Raydikalx / 0F74B9 | vmess | 172.252.128.42:11371 | 57 ms | 39.5 MB/s |
| 19 | US 🇺🇸 / @Raydikalx / D37729 | ss | 167.88.61.119:19999 | 35 ms | 32.8 MB/s |
| 20 | US 🇺🇸 / @Raydikalx / E3DFE2 | ss | 45.43.192.18:19999 | 67 ms | 60.4 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
