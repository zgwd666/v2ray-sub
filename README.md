# v2ray-sub

自动聚合公开 V2ray 订阅源：抓取 → 解码 → 解析 → 去重 → TCP 初筛 → sing-box 真实检测（延迟 + 出口地区 + ChatGPT 等 AI 可用性）→ 亚洲纯净节点优先排序截断。每 6 小时由 GitHub Actions 自动更新，无需人工干预。

> 本项目只聚合公开分享的节点链接，不托管、不运营任何节点。公开免费节点安全性未知，请勿用于登录账号、支付等敏感操作；使用前请自行评估风险，并遵守所在地区的法律法规。

## 订阅地址

把下面的链接直接填进客户端（内容为 base64 编码的订阅，优中选优：亚洲纯净节点优先，再按 AI 可用性通过数与实测延迟排序，越靠前越好）：

每个节点名称末尾都带实测标签，例如 "原名 | 🇯🇵 日本 85ms AI 5/7"：地区取节点出口 IP 经 Cloudflare trace 查到的国家/地区；延迟为 sing-box 经该节点访问 gstatic generate_204 的实测耗时；AI x/7 为该节点实际访问 7 项 AI 服务检测地址的通过数（OpenAI/ChatGPT 为必检项，不通的节点不收录；Claude、Gemini、Google AI Studio、Grok、Copilot、Anthropic 为加分项，通过越多越纯）。本订阅不再检测下载速度。

| 文件 | 内容 | 链接 |
| --- | --- | --- |
| all.txt | 全部存活节点 | [https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt) |
| vmess.txt | 仅 vmess | [vmess.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vmess.txt) |
| vless.txt | 仅 vless | [vless.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vless.txt) |
| trojan.txt | 仅 trojan | [trojan.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/trojan.txt) |
| ss.txt | 仅 ss | [ss.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/ss.txt) |

## 当前状态

- 最后更新：2027-01-01T23:45:43Z
- 输出节点：200 条（上限 200）
- 存活率：11854 / 16568（71.5%）
- 真实检测：选取 5000 个节点经 sing-box 实测，延迟 204 通过且必检 AI（OpenAI/ChatGPT）通过的纯净节点 2251 个
- AI 纯净度分布（输出节点，通过 x/7 项）：6 项 125 条，5 项 61 条，4 项 11 条，3 项 3 条
- 出口地区：亚洲节点 169 条（其中日/新/韩/台 116 条），非亚洲 31 条
- 订阅源：15 个，成功 15 个
- 排序优先级（只从云端实测通过的节点里选，数量上限 200 条）：① 亚洲分档：日本/新加坡/韩国/台湾 > 其余亚洲 > 非亚洲（出口地区取 Cloudflare trace 的 loc，亚洲纯净节点不足时才由非亚洲补位）；② AI 纯净度：7 项 AI 服务检测通过数越多越靠前（OpenAI/ChatGPT 必检，不通过不收录）；③ 实测延迟越低越靠前；④ 同分 tie-break：非 Cloudflare 在前 → 来源分层（t.me/ 与 @ripaojiedian > 其余来源 > @Raydikalx 域名入口 > @Raydikalx 纯 IP，@HardVpn_robot 不收录）→ 端口档（443/8443/8080/2053 > 其余标准端口 > 末档）→ 国内可用性打分降序 → vless/trojan 先于 vmess、非裸 tcp 先于裸 tcp。不检测下载速度；末档端口（1270、52014、>=10000）与 TCP 可达节点都不用于补齐；Cloudflare 入口最多 150 条（本次 3 条）。

| 协议 | 节点数 |
| --- | --- |
| vmess | 13 |
| vless | 149 |
| trojan | 7 |
| ss | 31 |

## 亚洲优先、AI 纯净度高的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | AI 纯净度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | JP 🇯🇵 / @Raydikalx / 174D18 | 🇯🇵 日本 | vmess | 116.206.92.180:443 | 332 ms | 6/7 |
| 2 | JP 🇯🇵 / @Raydikalx / 8FA680 | 🇯🇵 日本 | ss | jp.sth-outline.giize.com:1081 | 349 ms | 6/7 |
| 3 | JP 🇯🇵 / @Raydikalx / 1905F9 | 🇯🇵 日本 | vless | fuji.etherhub.cc:443 | 402 ms | 6/7 |
| 4 | JP 🇯🇵 / @Raydikalx / 75C7ED | 🇯🇵 日本 | vmess | 168.138.43.75:80 | 402 ms | 6/7 |
| 5 | JP 🇯🇵 / @Raydikalx / 890048 | 🇯🇵 日本 | vless | 31.76.91.98:443 | 408 ms | 6/7 |
| 6 | ❓Other_8/617KB/s/M003-260806 [74b9f6ac2… | 🇯🇵 日本 | trojan | 193.123.160.109:8443 | 411 ms | 6/7 |
| 7 | JP 🇯🇵 / @Raydikalx / 883767 | 🇯🇵 日本 | vless | 129.203.128.199:443 | 420 ms | 6/7 |
| 8 | JP 🇯🇵 / @Raydikalx / D259A7 | 🇯🇵 日本 | vless | 161.33.59.19:443 | 426 ms | 6/7 |
| 9 | JP 🇯🇵 / @Raydikalx / 4EDA84 | 🇯🇵 日本 | vless | node2.565651.xyz:443 | 428 ms | 6/7 |
| 10 | JP 🇯🇵 / @Raydikalx / AA31A8 | 🇯🇵 日本 | vless | 158.101.151.157:443 | 431 ms | 6/7 |
| 11 | 🇯🇵JP_109/560KB/s/B006-260618 [f464dfd2c… | 🇯🇵 日本 | vless | fuji.etherhub.cc:443 | 432 ms | 6/7 |
| 12 | 🇯🇵JP_88/697KB/s/A004-260618 [8a97047ce0… | 🇯🇵 日本 | vless | 38.207.136.179:443 | 457 ms | 6/7 |
| 13 | JP 🇯🇵 / @Raydikalx / 9739CE | 🇯🇵 日本 | vless | 38.207.136.179:443 | 457 ms | 6/7 |
| 14 | JP 🇯🇵 / @Raydikalx / A399D8 | 🇯🇵 日本 | vless | 116.206.93.33:443 | 459 ms | 6/7 |
| 15 | 🇯🇵JP_8/627KB/s/A004-260618 [d5503dac78e… | 🇯🇵 日本 | vless | 158.101.151.157:443 | 468 ms | 6/7 |
| 16 | Tel@MARAMBASHI 💟 | 🇯🇵 日本 | vless | 129.225.216.246:2053 | 470 ms | 6/7 |
| 17 | JP 🇯🇵 / @Raydikalx / E4E31B | 🇯🇵 日本 | vmess | 161.33.20.255:8880 | 480 ms | 6/7 |
| 18 | JP 🇯🇵 / @Raydikalx / A73162 | 🇯🇵 日本 | vless | 35.213.73.162:8443 | 481 ms | 6/7 |
| 19 | JP 🇯🇵 / @Raydikalx / 23139B | 🇯🇵 日本 | vless | 35.213.73.162:443 | 482 ms | 6/7 |
| 20 | 🇯🇵JP_19/690KB/s/A004-260618 [128ed358a9… | 🇯🇵 日本 | vmess | 161.33.20.255:8880 | 483 ms | 6/7 |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实检测（开关、并发、超时、延迟地址、出口地区地址、`ai_checks` 里的 AI 检测地址与必检/加分项）、最低存活与纯净节点阈值。
- 真实检测依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
