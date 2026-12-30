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
| trojan.txt | 仅 trojan | [trojan.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/trojan.txt) |
| ss.txt | 仅 ss | [ss.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/ss.txt) |

## 当前状态

- 最后更新：2026-12-30T03:16:05Z
- 输出节点：1500 条（上限 1500）
- 存活率：11365 / 15767（72.1%）
- 真实测速：选取 5000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 2085 个
- 订阅源：15 个，成功 15 个
- 排序优先级：云端实测通过（非 Cloudflare 在前；再按端口分层 443/8443/8080/2053 > 其余标准端口 > 1270 与高位端口，同档 vless 先于 vmess、ws/grpc/xhttp/raw 先于裸 tcp，同档再按实测延迟/速度）> 非 Cloudflare 且 TCP 可达（按特征打分）> Cloudflare 入口补位；Cloudflare 入口最多 150 条（本次 0 条，实测统计见 src/china.py）

| 协议 | 节点数 |
| --- | --- |
| vmess | 10 |
| vless | 1486 |
| trojan | 2 |
| ss | 2 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | US 🇺🇸 / @Raydikalx / 879454 | 🇺🇸 美国 | vless | 54.148.89.32:443 | 124 ms | 43.17 MB/s |
| 2 | US 🇺🇸 / @Raydikalx / D39A6D | 🇺🇸 美国 | vless | 44.227.253.200:443 | 122 ms | 31.65 MB/s |
| 3 | US 🇺🇸 / @Raydikalx / A929BE | 🇺🇸 美国 | vless | aws27-a0b2.ir-learn.com:443 | 124 ms | 40.63 MB/s |
| 4 | 美国/@ripaojiedian | 🇺🇸 美国 | vless | 172.235.51.71:443 | 171 ms | 22.20 MB/s |
| 5 | 美国3/@ripaojiedian | 🇺🇸 美国 | vless | 172.233.137.94:443 | 179 ms | 22.74 MB/s |
| 6 | 美国2/@ripaojiedian | 🇺🇸 美国 | vless | 172.235.50.209:443 | 189 ms | 22.83 MB/s |
| 7 | 美国1/@ripaojiedian | 🇺🇸 美国 | vless | 172.235.58.87:443 | 164 ms | 20.46 MB/s |
| 8 | Бесплатный VPN tg:VLESSFORU 🇺🇸 t.me/rjs… | 🇺🇸 美国 | vless | amberglen.hobbybroken.com:443 | 225 ms | 16.93 MB/s |
| 9 | US 🇺🇸 / @Raydikalx / DFE459 | 🇺🇸 美国 | vless | 5.161.16.83:443 | 260 ms | 12.72 MB/s |
| 10 | US 🇺🇸 / @Raydikalx / D78149 | 🇺🇸 美国 | vless | 13.59.179.165:443 | 351 ms | 12.46 MB/s |
| 11 | US 🇺🇸 / @Raydikalx / 372CA7 | 🇺🇸 美国 | vless | 77.112.179.209:443 | 353 ms | 12.20 MB/s |
| 12 | US 🇺🇸 / @Raydikalx / 6006DB | 🇺🇸 美国 | vless | 100.62.176.71:443 | 329 ms | 11.45 MB/s |
| 13 | US 🇺🇸 / @Raydikalx / 477FD8 | 🇺🇸 美国 | vless | aws25-1c33.ir-learn.com:443 | 351 ms | 11.94 MB/s |
| 14 | 🇨🇦 Canada / TG: @HardVpn_robot t.me/rjs… | 🇨🇦 加拿大 | vless | 209.200.246.148:443 | 314 ms | 10.19 MB/s |
| 15 | US 🇺🇸 / @Raydikalx / D873A5 | 🇺🇸 美国 | vless | 162.35.101.177:443 | 413 ms | 12.13 MB/s |
| 16 | US 🇺🇸 / @Raydikalx / 177435 | 🇺🇸 美国 | vless | aws26-31bb.ir-learn.com:443 | 342 ms | 10.69 MB/s |
| 17 | US 🇺🇸 / @Raydikalx / F0D5C6 | 🇺🇸 美国 | vless | 23.21.78.224:443 | 340 ms | 10.52 MB/s |
| 18 | CA 🇨🇦 / @Raydikalx / 6F7DE8 | 🇨🇦 加拿大 | vless | 3.96.230.43:443 | 362 ms | 10.22 MB/s |
| 19 | CA 🇨🇦 / @Raydikalx / 371439 | 🇨🇦 加拿大 | vless | aws21-d83b.ir-learn.com:443 | 367 ms | 10.34 MB/s |
| 20 | CA 🇨🇦 / @Raydikalx / 203BDF | 🇨🇦 加拿大 | vless | 3.97.54.16:443 | 365 ms | 10.16 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
