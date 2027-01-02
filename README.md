# v2ray-sub

自动聚合公开 V2ray 订阅源：抓取 → 解码 → 解析 → 去重 → TCP 初筛 → sing-box 真实检测（延迟 + 出口地区 + ChatGPT 等 AI 可用性）→ 国内可用优先、亚洲纯净节点优先排序截断。每 6 小时由 GitHub Actions 自动更新，无需人工干预。

> 本项目只聚合公开分享的节点链接，不托管、不运营任何节点。公开免费节点安全性未知，请勿用于登录账号、支付等敏感操作；使用前请自行评估风险，并遵守所在地区的法律法规。

## 订阅地址

把下面的链接直接填进客户端（内容为 base64 编码的订阅，优中选优：先看“国内更可能连得上”（高置信来源、域名入口、grpc/ws、443/8443、非 Cloudflare 入口），同一档位里再优先亚洲出口、AI 可用性通过数多、实测延迟低的节点，越靠前越好）：

节点名称直接使用简洁标签，例如 "🇯🇵 日本 85ms AI 5/7"（不再保留冗长的原始名称）：地区取节点出口 IP 经 Cloudflare trace 查到的国家/地区；延迟为 sing-box 经该节点访问 gstatic generate_204 的实测耗时；AI x/7 为该节点实际访问 7 项 AI 服务检测地址的通过数（OpenAI/ChatGPT 为必检项，不通的节点不收录；Claude、Gemini、Google AI Studio、Grok、Copilot、Anthropic 为加分项，通过越多越纯）。本订阅不再检测下载速度。

| 文件 | 内容 | 链接 |
| --- | --- | --- |
| all.txt | 全部存活节点 | [https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt) |
| vmess.txt | 仅 vmess | [vmess.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vmess.txt) |
| vless.txt | 仅 vless | [vless.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vless.txt) |
| trojan.txt | 仅 trojan | [trojan.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/trojan.txt) |

## 当前状态

- 最后更新：2027-01-02T01:50:49Z
- 输出节点：200 条（上限 200）
- 存活率：12531 / 17427（71.9%）
- 真实检测：选取 5000 个节点经 sing-box 实测，延迟 204 通过且必检 AI（OpenAI/ChatGPT）通过的纯净节点 2668 个
- AI 纯净度分布（输出节点，通过 x/7 项）：7 项 137 条，6 项 42 条，5 项 15 条，4 项 5 条，2 项 1 条
- 出口地区：亚洲节点 59 条（其中日/新/韩/台 53 条），非亚洲 141 条
- 国内可用性构成：高置信来源（t.me/、@ripaojiedian）153 条，其余来源 6 条，@Raydikalx 41 条；域名入口 54 条，纯 IP 入口 146 条
- 订阅源：15 个，成功 15 个
- 排序优先级（只从云端实测通过的节点里选，数量上限 200 条）：① 非 Cloudflare 入口在前（CF 入口国内真代理成功率约 0.9%）；② 国内可用性综合分降序：域名入口 +30、非 CF +30、grpc +25 / ws +15 / xhttp、raw +10、TLS +5、8443 +25 / 443 +15、vless/trojan +5、ss -25，t.me/ 与 @ripaojiedian 高置信来源再加 40（依据多轮国内真代理复核：域名入口命中 26.3% 对纯 IP 4.1%，t.me/ 来源 33/66 对其余来源 3/55）；③ 亚洲分档：日本/新加坡/韩国/台湾 > 其余亚洲 > 非亚洲（出口地区取 Cloudflare trace 的 loc）；④ AI 纯净度：7 项 AI 服务检测通过数越多越靠前（OpenAI/ChatGPT 必检，不通过不收录）；⑤ 端口档（443/8443/8080/2053 > 其余标准端口 > 末档）→ vless/trojan 先于 vmess、非裸 tcp 先于裸 tcp；⑥ 实测延迟越低越靠前（境外测得，只作最后比较）。不检测下载速度；末档端口（1270、52014、>=10000）、@HardVpn_robot 与 TCP 可达节点都不用于补齐；Cloudflare 入口最多 150 条（本次 0 条）。

| 协议 | 节点数 |
| --- | --- |
| vmess | 2 |
| vless | 192 |
| trojan | 6 |
| ss | 0 |

## 推荐前 20 个节点（国内可用优先 → 亚洲 → AI 纯净度 → 延迟）

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | AI 纯净度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 马来西亚/@ripaojiedian | 🇺🇸 美国 | vless | barbered-mattocks.video-streams.org:443 | 210 ms | 7/7 |
| 2 | 加拿大/@ripaojiedian | 🇺🇸 美国 | vless | anecdotal-part.video-streams.org:443 | 214 ms | 7/7 |
| 3 | 🇺🇸 [VL] США #3220 / РосТуннель t.me/rjs… | 🇸🇪 瑞典 | vless | aws20-a6b4.ir-learn.com:443 | 634 ms | 7/7 |
| 4 | 🇧🇬 [VL] Болгария #191 / РосТуннель t.me… | 🇮🇳 印度 | vless | in.smrtai.top:443 | 819 ms | 7/7 |
| 5 | 🇮🇹 t.me/V2rayngVPN | 🇧🇬 保加利亚 | vless | bl3-mwscloud.msemse.ru:443 | 582 ms | 7/7 |
| 6 | Бесплатный VPN tg:VLESSFORU 🇳🇱 t.me/rjs… | 🇪🇸 西班牙 | trojan | 1d9764t.es14.kettlemoor.icu:443 | 636 ms | 7/7 |
| 7 | AetrisVPN White list ┃ ✅ SNI: www.micro… | 🇺🇸 美国 | vless | webdisk.jaggyslawa.org:443 | 1580 ms | 6/7 |
| 8 | 日本_010205184 t.me/rjsxrd | 🇯🇵 日本 | vless | 64.176.53.200:8443 | 889 ms | 7/7 |
| 9 | 英国_010205842 t.me/rjsxrd | 🇲🇾 马来西亚 | vless | 178.104.176.97:8443 | 584 ms | 7/7 |
| 10 | 马来西亚_010205012 t.me/rjsxrd | 🇺🇸 美国 | vless | 8.35.211.188:8443 | 64 ms | 7/7 |
| 11 | 马来西亚_010205052 t.me/rjsxrd | 🇺🇸 美国 | vless | 8.39.125.41:8443 | 72 ms | 7/7 |
| 12 | 🇳🇱 [VL] Нидерланды #1838 / РосТуннель t… | 🇺🇸 美国 | vless | 188.164.248.123:8443 | 95 ms | 7/7 |
| 13 | 美国_0102055445 t.me/rjsxrd | 🇺🇸 美国 | vless | 137.184.159.228:8443 | 118 ms | 7/7 |
| 14 | CH 🇨🇭 / @Raydikalx / 4B9B00 | 🇨🇭 瑞士 | vless | ch3.skskks.top:8443 | 440 ms | 7/7 |
| 15 | 伊拉克_010205005 t.me/rjsxrd | 🇩🇪 德国 | vless | 178.17.48.50:8443 | 546 ms | 7/7 |
| 16 | 英国_010205841 t.me/rjsxrd | 🇺🇸 美国 | vless | 178.104.227.104:8443 | 615 ms | 7/7 |
| 17 | 🇸🇬 [TR] Сингапур #2210 / РосТуннель t.m… | 🇪🇸 西班牙 | trojan | 194.9.62.42:8443 | 655 ms | 7/7 |
| 18 | 奥地利_010205093 t.me/rjsxrd | 🇺🇸 美国 | vless | 8.6.112.86:8443 | 49 ms | 6/7 |
| 19 | 🇦🇷 [VL] Аргентина #4139 / РосТуннель t.… | 🇺🇸 美国 | vless | 8.6.112.86:8443 | 66 ms | 6/7 |
| 20 | 奥地利_010205095 t.me/rjsxrd | 🇩🇪 德国 | vless | 8.6.112.4:8443 | 163 ms | 6/7 |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实检测（开关、并发、超时、延迟地址、出口地区地址、`ai_checks` 里的 AI 检测地址与必检/加分项）、最低存活与纯净节点阈值。
- 真实检测依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
