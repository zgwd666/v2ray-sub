# v2ray-sub

自动聚合公开 V2ray 订阅源：抓取 → 解码 → 解析 → 去重 → TCP 初筛 → sing-box 真实测速（延迟 + 下载速度）→ 综合排序截断。每 6 小时由 GitHub Actions 自动更新，无需人工干预。

> 本项目只聚合公开分享的节点链接，不托管、不运营任何节点。公开免费节点安全性未知，请勿用于登录账号、支付等敏感操作；使用前请自行评估风险，并遵守所在地区的法律法规。

## 订阅地址

把下面的链接直接填进客户端（内容为 base64 编码的订阅，按延迟与下载速度综合排序，越靠前越好）：

每个节点名称末尾都带实测标签，例如 "原名 | 54ms 161.24MB/s"（延迟为 sing-box 真实延迟，速度为 10MB 文件实测下载速度，统一用 MB/s 保留两位小数）；只过了 TCP 初筛、未实测的节点标 "未测速"。

| 文件 | 内容 | 链接 |
| --- | --- | --- |
| all.txt | 全部存活节点 | [https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt) |
| vmess.txt | 仅 vmess | [vmess.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vmess.txt) |
| vless.txt | 仅 vless | [vless.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vless.txt) |
| ss.txt | 仅 ss | [ss.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/ss.txt) |

## 当前状态

- 最后更新：2026-12-27T07:32:26Z
- 输出节点：500 条（上限 500）
- 存活率：11305 / 15825（71.4%）
- 真实测速：选取 2000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 1129 个
- 订阅源：15 个，成功 15 个

| 协议 | 节点数 |
| --- | --- |
| vmess | 226 |
| vless | 74 |
| trojan | 0 |
| ss | 200 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- |
| 1 | US 🇺🇸 / @Raydikalx / 0DA704 | ss | 173.232.182.81:19999 | 75 ms | 39.53 MB/s |
| 2 | US 🇺🇸 / @Raydikalx / 8067A4 | ss | 38.68.134.65:19999 | 66 ms | 36.19 MB/s |
| 3 | US 🇺🇸 / @Raydikalx / A26452 | vmess | 173.232.182.107:1270 | 85 ms | 41.25 MB/s |
| 4 | US 🇺🇸 / @Raydikalx / B7B1E7 | ss | 173.232.182.135:19999 | 70 ms | 33.13 MB/s |
| 5 | US 🇺🇸 / @Raydikalx / 1911D6 | ss | 173.232.182.144:19999 | 82 ms | 37.01 MB/s |
| 6 | US 🇺🇸 / @Raydikalx / 9D1C60 | ss | 173.232.182.180:19999 | 73 ms | 32.60 MB/s |
| 7 | US 🇺🇸 / @Raydikalx / AE7B6E | vmess | 173.232.182.116:1270 | 87 ms | 39.71 MB/s |
| 8 | US 🇺🇸 / @Raydikalx / 3A1EE5 | ss | 173.232.182.153:19999 | 88 ms | 44.81 MB/s |
| 9 | US 🇺🇸 / @Raydikalx / C4B6C9 | ss | 173.232.182.36:19999 | 74 ms | 31.20 MB/s |
| 10 | 🇺🇸US_2165/1.7MB/s/A004-260618 [4d6edfc1… | vmess | 173.232.182.125:1270 | 84 ms | 36.17 MB/s |
| 11 | US 🇺🇸 / @Raydikalx / C84AB5 | ss | 173.232.182.171:19999 | 80 ms | 32.43 MB/s |
| 12 | 🇺🇸US_1829/1.8MB/s/A004-260618 [8f6adde0… | vmess | 173.232.182.116:1270 | 87 ms | 38.08 MB/s |
| 13 | US 🇺🇸 / @Raydikalx / 84719E | ss | 173.232.182.117:19999 | 62 ms | 29.97 MB/s |
| 14 | US 🇺🇸 / @Raydikalx / 51AFA4 | vmess | 173.232.182.143:1270 | 89 ms | 44.54 MB/s |
| 15 | US 🇺🇸 / @Raydikalx / C6E575 | vmess | 173.232.182.107:1270 | 87 ms | 37.97 MB/s |
| 16 | 🇺🇸US_1058/1.7MB/s/F003-260618 [043260fb… | vless | 173.232.182.43:52014 | 89 ms | 42.07 MB/s |
| 17 | US 🇺🇸 / @Raydikalx / 163FE6 | ss | 79.110.53.18:19999 | 80 ms | 32.00 MB/s |
| 18 | US 🇺🇸 / @Raydikalx / 5F853B | vmess | 173.232.182.53:1270 | 87 ms | 36.47 MB/s |
| 19 | US 🇺🇸 / @Raydikalx / 47E374 | ss | 173.232.182.9:19999 | 77 ms | 30.49 MB/s |
| 20 | US 🇺🇸 / @Raydikalx / 304E82 | vmess | 173.232.182.125:1270 | 85 ms | 33.12 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
