# v2ray-sub

自动聚合公开 V2ray 订阅源：抓取 → 解码 → 解析 → 去重 → TCP 测活 → 排序截断。每 6 小时由 GitHub Actions 自动更新，无需人工干预。

> 本项目只聚合公开分享的节点链接，不托管、不运营任何节点。公开免费节点安全性未知，请勿用于登录账号、支付等敏感操作；使用前请自行评估风险，并遵守所在地区的法律法规。

## 订阅地址

把下面的链接直接填进客户端（内容为 base64 编码的订阅，按延迟从低到高排序）：

| 文件 | 内容 | 链接 |
| --- | --- | --- |
| all.txt | 全部存活节点 | [https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt) |
| vmess.txt | 仅 vmess | [vmess.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vmess.txt) |
| vless.txt | 仅 vless | [vless.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vless.txt) |
| trojan.txt | 仅 trojan | [trojan.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/trojan.txt) |
| ss.txt | 仅 ss | [ss.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/ss.txt) |

## 当前状态

- 最后更新：2026-12-27T03:57:45Z
- 输出节点：461 条（上限 500）
- 存活率：461 / 524（88.0%）
- 订阅源：7 个，成功 7 个

| 协议 | 节点数 |
| --- | --- |
| vmess | 76 |
| vless | 171 |
| trojan | 41 |
| ss | 173 |

## 延迟最低的 20 个节点

| # | 名称 | 协议 | 地址 | 延迟 |
| --- | --- | --- | --- | --- |
| 1 | 🇺🇸US美国丨yoyapai.com\r | trojan | 104.16.174.6:443 | 5 ms |
| 2 | 🇫🇷FR法国丨yoyapai.com\r | trojan | 104.18.152.152:443 | 5 ms |
| 3 | 🇨🇦CA加拿大丨yoyapai.com\r | trojan | 104.18.152.204:443 | 5 ms |
| 4 | 🇨🇦CA加拿大丨yoyapai.com\r | trojan | 104.18.152.225:443 | 5 ms |
| 5 | 🇫🇷FR法國丨yoyapai.com\r | trojan | 104.18.152.50:443 | 5 ms |
| 6 | 🇫🇷FR法國丨yoyapai.com\r | trojan | 104.18.152.77:443 | 5 ms |
| 7 | 🇫🇷FR法國丨yoyapai.com\r | trojan | 104.26.15.137:443 | 5 ms |
| 8 | 🇸🇬[www.v2nodes.com] vless-SG-1... #2 | vless | 172.64.150.17:443 | 5 ms |
| 9 | 🇸🇬[www.v2nodes.com] vless-SG-1... #3 | vless | 172.66.0.172:443 | 5 ms |
| 10 | 🇺🇸US_2/2.3MB/s | vless | 188.114.98.0:443 | 5 ms |
| 11 | 🇨🇦CA加拿大丨yoyapai.com\r | trojan | 104.16.174.117:443 | 6 ms |
| 12 | FR法国丨yoyapai.com\r | trojan | 104.16.174.36:443 | 6 ms |
| 13 | 🇨🇦CA加拿大丨yoyapai.com\r | trojan | 104.16.174.44:443 | 6 ms |
| 14 | ❓未知丨yoyapai.com\r | trojan | 104.18.152.108:443 | 6 ms |
| 15 | 🇨🇦CA加拿大丨yoyapai.com\r | trojan | 104.18.152.133:443 | 6 ms |
| 16 | 🇨🇦CA加拿大丨yoyapai.com\r | trojan | 104.18.152.140:443 | 6 ms |
| 17 | 🇨🇦CA加拿大丨yoyapai.com\r | trojan | 104.18.152.187:443 | 6 ms |
| 18 | 🇨🇦CA加拿大丨yoyapai.com\r | trojan | 104.18.152.208:443 | 6 ms |
| 19 | 🇨🇦CA加拿大丨yoyapai.com\r | trojan | 104.18.152.219:443 | 6 ms |
| 20 | 🇨🇦CA加拿大丨yoyapai.com\r | trojan | 104.18.152.229:443 | 6 ms |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、测活开关与超时、最低存活阈值。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
