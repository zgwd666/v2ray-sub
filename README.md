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

- 最后更新：2026-12-27T03:55:35Z
- 输出节点：371 条（上限 500）
- 存活率：371 / 405（91.6%）
- 订阅源：7 个，成功 5 个

| 协议 | 节点数 |
| --- | --- |
| vmess | 39 |
| vless | 150 |
| trojan | 17 |
| ss | 165 |

## 延迟最低的 20 个节点

| # | 名称 | 协议 | 地址 | 延迟 |
| --- | --- | --- | --- | --- |
| 1 | 🇸🇬[www.v2nodes.com] vless-SG-1... #2 | vless | 172.64.150.17:443 | 5 ms |
| 2 | 🇸🇬[www.v2nodes.com] vless-SG-1... #5 | vless | 104.18.37.154:443 | 6 ms |
| 3 | 🇸🇬[www.v2nodes.com] vless-SG-1... #8 | vless | 162.159.153.209:443 | 6 ms |
| 4 | 🇸🇬[www.v2nodes.com] vless-SG-1... #3 | vless | 172.66.0.172:443 | 6 ms |
| 5 | 🇺🇸US_2/2.3MB/s | vless | 188.114.98.0:443 | 6 ms |
| 6 | 🏳[www.v2nodes.com] vless- | vless | 104.18.109.147:2052 | 6 ms |
| 7 | 🇸🇬[www.v2nodes.com] vless-SG-4... | vless | 104.21.70.21:8080 | 6 ms |
| 8 | 🇸🇬[www.v2nodes.com] vless-SG-2... | vless | 104.26.13.31:8080 | 6 ms |
| 9 | github.com/freefq - 美国CloudFlare公司CDN节点… | vmess | 104.21.82.183:8880 | 6 ms |
| 10 | github.com/freefq - 美国Fastly全球Anycast节点… | vmess | gov.uk:443 | 8 ms |
| 11 | 🇸🇬[www.v2nodes.com] vless-SG-1... #7 | vless | www.hltv.org:443 | 13 ms |
| 12 | 🇸🇬[www.v2nodes.com] trojan-SG-... #1 | trojan | www.wto.org:8443 | 14 ms |
| 13 | 🇺🇸 美国 / USA | vless | piracy-android.video-streams.org:443 | 16 ms |
| 14 | 🇺🇸 美国 / USA #3 | vless | 152.67.255.223:443 | 19 ms |
| 15 | 🇺🇸 美国 / USA #2 | vless | 146.235.213.231:8443 | 19 ms |
| 16 | 🇺🇸[www.v2nodes.com] ss-US-1627... #2 | ss | 66.163.114.246:19999 | 21 ms |
| 17 | 🇺🇸 美国 / USA | ss | 185.116.173.18:19999 | 22 ms |
| 18 | 美国6/@ripaojiedian | vless | 137.175.6.36:443 | 23 ms |
| 19 | 🇺🇸[www.v2nodes.com] vless-US-1... #2 | vless | 45.43.206.79:52014 | 24 ms |
| 20 | 🇸🇬[www.v2nodes.com] vless-SG-1... #6 | vless | www.garmin.com:443 | 26 ms |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、测活开关与超时、最低存活阈值。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
