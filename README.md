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

## 当前状态

- 最后更新：2026-12-30T01:54:56Z
- 输出节点：500 条（上限 500）
- 存活率：11307 / 15874（71.2%）
- 真实测速：选取 2000 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 108 个
- 订阅源：15 个，成功 15 个
- 国内直连倾向：482 条为高概率类型（Cloudflare 入口、ws、TLS、443/80 等，实测统计见 src/china.py），排序时优先

| 协议 | 节点数 |
| --- | --- |
| vmess | 175 |
| vless | 305 |
| trojan | 20 |
| ss | 0 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | US 🇺🇸 / @Raydikalx / D0A053 | 🇩🇪 德国 | vless | 104.21.46.87:443 | 884 ms | 4.61 MB/s |
| 2 | US 🇺🇸 / @Raydikalx / 09CFBA | 🇺🇸 美国 | vmess | 172.67.156.116:443 | 264 ms | 0.27 MB/s |
| 3 | CA 🇨🇦 / @Raydikalx / 39BCBB | 🇺🇸 美国 | vmess | 188.114.96.3:443 | 2191 ms | 15.29 MB/s |
| 4 | US 🇺🇸 / @Raydikalx / 19FFC9 | 🇺🇸 美国 | vmess | 104.17.136.198:443 | 872 ms | 1.67 MB/s |
| 5 | [524ms Австрия AT 🇦🇹 @vlesstrojan] [unv… | 🇺🇸 美国 | trojan | proxy.csctvawtfagent.com:443 | 560 ms | 0.02 MB/s |
| 6 | US 🇺🇸 / @Raydikalx / 1871C2 | 🇺🇸 美国 | vmess | 104.17.215.148:443 | 959 ms | 1.54 MB/s |
| 7 | US 🇺🇸 / @Raydikalx / 96482D | 🇺🇸 美国 | vmess | cf.0sm.com:443 | 973 ms | 1.69 MB/s |
| 8 | US 🇺🇸 / @Raydikalx / 4F3910 | 🇺🇸 美国 | vless | 162.159.249.219:443 | 1445 ms | 3.48 MB/s |
| 9 | US 🇺🇸 / @Raydikalx / 9BD7BE | 🇺🇸 美国 | vless | 188.114.99.0:443 | 1518 ms | 3.54 MB/s |
| 10 | CA 🇨🇦 / @Raydikalx / FF3840 | 🇺🇸 美国 | vless | 188.114.98.0:443 | 1492 ms | 3.42 MB/s |
| 11 | US 🇺🇸 / @Raydikalx / 6E6B54 | 🇺🇸 美国 | vless | 162.159.249.219:443 | 1548 ms | 3.46 MB/s |
| 12 | US 🇺🇸 / @Raydikalx / B7652A | 🇨🇭 瑞士 | vless | 104.18.2.92:443 | 1395 ms | 2.16 MB/s |
| 13 | US 🇺🇸 / @Raydikalx / 630875 | 🇺🇸 美国 | vless | 188.114.99.0:443 | 1614 ms | 3.17 MB/s |
| 14 | US 🇺🇸 / @Raydikalx / 125CAC | 🇺🇸 美国 | vmess | 104.16.0.1:443 | 1211 ms | 0.27 MB/s |
| 15 | US 🇺🇸 / @Raydikalx / 0C8E98 | 🇺🇸 美国 | vmess | 172.66.203.67:443 | 1287 ms | 0.32 MB/s |
| 16 | US 🇺🇸 / @Raydikalx / 68D797 | 🇺🇸 美国 | vmess | 172.66.0.1:443 | 1301 ms | 0.31 MB/s |
| 17 | US 🇺🇸 / @Raydikalx / 19806D | 🇺🇸 美国 | vmess | 172.64.229.21:443 | 1302 ms | 0.28 MB/s |
| 18 | US 🇺🇸 / @Raydikalx / 512CEF | 未知地区 | vless | 188.114.99.0:443 | 1511 ms | 0.31 MB/s |
| 19 | [219947] - 🇺🇸 United States / @freenett… | 🇺🇸 美国 | vmess | 172.67.187.145:443 | 4894 ms | 3.02 MB/s |
| 20 | US 🇺🇸 / @Raydikalx / E24359 | 🇺🇸 美国 | vmess | 172.67.187.145:443 | 4897 ms | 3.05 MB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
