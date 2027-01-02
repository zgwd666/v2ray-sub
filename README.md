# v2ray-sub

自动聚合公开 V2ray 订阅源：抓取 → 解码 → 解析 → 去重 → TCP 初筛 → sing-box 真实检测（延迟 + 出口地区 + ChatGPT 等 AI 可用性）→ 国内可用优先、亚洲纯净节点优先排序截断。每 6 小时由 GitHub Actions 自动更新，无需人工干预。

> 本项目只聚合公开分享的节点链接，不托管、不运营任何节点。公开免费节点安全性未知，请勿用于登录账号、支付等敏感操作；使用前请自行评估风险，并遵守所在地区的法律法规。

## 订阅地址

把下面的链接直接填进客户端（内容为 base64 编码的订阅，优中选优：按“国内可用第一、AI 纯净度第二、实测延迟第三、亚洲出口第四”排序，越靠前越好）：

节点名称直接使用简洁标签，例如 "🇯🇵 日本 85ms AI 5/7"（不再保留冗长的原始名称）：地区取节点出口 IP 经 Cloudflare trace 查到的国家/地区；延迟为 sing-box 经该节点访问 gstatic generate_204 的实测耗时；AI x/7 为该节点实际访问 7 项 AI 服务检测地址的通过数（OpenAI/ChatGPT 为必检项，不通的节点不收录；Claude、Gemini、Google AI Studio、Grok、Copilot、Anthropic 为加分项，通过越多越纯）。本订阅不再检测下载速度。

| 文件 | 内容 | 链接 |
| --- | --- | --- |
| all.txt | 全部存活节点 | [https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt) |
| vmess.txt | 仅 vmess | [vmess.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vmess.txt) |
| vless.txt | 仅 vless | [vless.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vless.txt) |
| trojan.txt | 仅 trojan | [trojan.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/trojan.txt) |

## 当前状态

- 最后更新：2027-01-02T05:10:14Z
- 输出节点：200 条（上限 200）
- 存活率：11871 / 16731（71.0%）
- 真实检测：选取 5000 个节点经 sing-box 实测，延迟 204 通过且必检 AI（OpenAI/ChatGPT）通过的纯净节点 2491 个
- AI 纯净度分布（输出节点，通过 x/7 项）：7 项 126 条，6 项 39 条，5 项 29 条，4 项 5 条，2 项 1 条
- 出口地区：亚洲节点 56 条（其中日/新/韩/台 50 条），非亚洲 144 条
- 国内可用性构成：高置信来源（t.me/、@ripaojiedian）85 条，其余来源 14 条，@Raydikalx 101 条；域名入口 121 条，纯 IP 入口 79 条
- 订阅源：15 个，成功 15 个
- 排序优先级（只从云端实测通过的节点里选，数量上限 200 条）：① 非 Cloudflare 入口在前（CF 入口国内真代理成功率约 0.9%）；② 国内可用性综合分降序：域名入口 +30、非 CF +30、grpc +25 / ws +15 / xhttp、raw +10、TLS +5、8443 +25 / 443 +15、vless/trojan +5、ss -25，t.me/ 与 @ripaojiedian 高置信来源再加 40（依据多轮国内真代理复核：域名入口命中 26.3% 对纯 IP 4.1%，t.me/ 来源 33/66 对其余来源 3/55）；③ AI 纯净度：7 项 AI 服务检测通过数越多越靠前（OpenAI/ChatGPT 必检，不通过不收录）；④ 实测延迟越低越靠前；⑤ 亚洲分档：日本/新加坡/韩国/台湾 > 其余亚洲 > 非亚洲（出口地区取 Cloudflare trace 的 loc，前三项都相同时才生效）；⑥ 同分细化：端口档（443/8443/8080/2053 > 其余标准端口 > 末档）→ vless/trojan 先于 vmess、非裸 tcp 先于裸 tcp。不检测下载速度；末档端口（1270、52014、>=10000）整条不收录、@HardVpn_robot 剔除、TCP 可达节点不用于补齐；Cloudflare 入口最多 150 条（本次 0 条）。

| 协议 | 节点数 |
| --- | --- |
| vmess | 3 |
| vless | 194 |
| trojan | 3 |
| ss | 0 |

## 推荐前 20 个节点（国内可用 → AI 纯净度 → 延迟 → 亚洲）

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | AI 纯净度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 马来西亚/@ripaojiedian | 🇺🇸 美国 | vless | barbered-mattocks.video-streams.org:443 | 421 ms | 7/7 |
| 2 | 加拿大/@ripaojiedian | 🇺🇸 美国 | vless | anecdotal-part.video-streams.org:443 | 459 ms | 7/7 |
| 3 | 🇺🇸 [VL] США #3220 / РосТуннель t.me/rjs… | 🇸🇪 瑞典 | vless | aws20-a6b4.ir-learn.com:443 | 852 ms | 7/7 |
| 4 | 英国_010205585 t.me/rjsxrd | 未知地区 | vless | uk1.connectsuite.org:443 | 4915 ms | 5/7 |
| 5 | AetrisVPN White list ┃ ✅ SNI: www.micro… | 🇳🇱 荷兰 | vless | nl1.shemrongold.com:443 | 718 ms | 7/7 |
| 6 | 🇮🇹 t.me/V2rayngVPN | 🇧🇬 保加利亚 | vless | bl3-mwscloud.msemse.ru:443 | 885 ms | 7/7 |
| 7 | 🇧🇬 [VL] Болгария #191 / РосТуннель t.me… | 🇮🇳 印度 | vless | in.smrtai.top:443 | 963 ms | 7/7 |
| 8 | Бесплатный VPN tg:VLESSFORU 🇬🇧 t.me/rjs… | 🇫🇷 法国 | vless | 193.111.124.128:443 | 636 ms | 7/7 |
| 9 | CH 🇨🇭 / @Raydikalx / 4B9B00 | 🇨🇭 瑞士 | vless | ch3.skskks.top:8443 | 827 ms | 7/7 |
| 10 | Бесплатный VPN tg:VLESSFORU 🇷🇴 t.me/rjs… | 🇷🇴 罗马尼亚 | vless | 82.41.119.242:8443 | 1128 ms | 7/7 |
| 11 | 美国1/@ripaojiedian | 🇺🇸 美国 | vless | 172.235.58.87:443 | 209 ms | 7/7 |
| 12 | 日本5/@ripaojiedian | 🇯🇵 日本 | vless | 139.162.116.131:443 | 504 ms | 7/7 |
| 13 | 日本3/@ripaojiedian | 🇯🇵 日本 | vless | 139.162.90.40:443 | 508 ms | 7/7 |
| 14 | 日本4/@ripaojiedian | 🇯🇵 日本 | vless | 139.162.91.247:443 | 510 ms | 7/7 |
| 15 | 🇸🇪 [VL] Швеция #9478 / РосТуннель t.me/… | 🇺🇸 美国 | vless | 146.75.37.242:443 | 514 ms | 7/7 |
| 16 | 日本2/@ripaojiedian | 🇯🇵 日本 | vless | 139.162.91.182:443 | 540 ms | 7/7 |
| 17 | 日本1/@ripaojiedian | 🇯🇵 日本 | vless | 45.76.100.165:443 | 600 ms | 7/7 |
| 18 | 日本/@ripaojiedian | 🇯🇵 日本 | vless | 45.76.207.73:443 | 617 ms | 7/7 |
| 19 | LV 🇱🇻 / @Raydikalx / E74882 | 🇱🇻 拉脱维亚 | trojan | lv.bloody-vpn.fun:443 | 743 ms | 7/7 |
| 20 | NL 🇳🇱 / @Raydikalx / DF240E | 🇩🇪 德国 | vless | 025d61g.de36.garnetvale.icu:443 | 960 ms | 7/7 |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实检测（开关、并发、超时、延迟地址、出口地区地址、`ai_checks` 里的 AI 检测地址与必检/加分项）、最低存活与纯净节点阈值。
- 真实检测依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
