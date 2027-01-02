# v2ray-sub

自动聚合公开 V2ray 订阅源：抓取 → 解码 → 解析 → 去重 → TCP 初筛 → sing-box 真实检测（延迟 + 出口地区 + ChatGPT 等 AI 可用性）→ 亚洲纯净节点优先排序截断。每 6 小时由 GitHub Actions 自动更新，无需人工干预。

> 本项目只聚合公开分享的节点链接，不托管、不运营任何节点。公开免费节点安全性未知，请勿用于登录账号、支付等敏感操作；使用前请自行评估风险，并遵守所在地区的法律法规。

## 订阅地址

把下面的链接直接填进客户端（内容为 base64 编码的订阅，优中选优：亚洲纯净节点优先，再按 AI 可用性通过数与实测延迟排序，越靠前越好）：

节点名称直接使用简洁标签，例如 "🇯🇵 日本 85ms AI 5/7"（不再保留冗长的原始名称）：地区取节点出口 IP 经 Cloudflare trace 查到的国家/地区；延迟为 sing-box 经该节点访问 gstatic generate_204 的实测耗时；AI x/7 为该节点实际访问 7 项 AI 服务检测地址的通过数（OpenAI/ChatGPT 为必检项，不通的节点不收录；Claude、Gemini、Google AI Studio、Grok、Copilot、Anthropic 为加分项，通过越多越纯）。本订阅不再检测下载速度。

| 文件 | 内容 | 链接 |
| --- | --- | --- |
| all.txt | 全部存活节点 | [https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt) |
| vmess.txt | 仅 vmess | [vmess.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vmess.txt) |
| vless.txt | 仅 vless | [vless.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vless.txt) |
| trojan.txt | 仅 trojan | [trojan.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/trojan.txt) |
| ss.txt | 仅 ss | [ss.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/ss.txt) |

## 当前状态

- 最后更新：2027-01-02T00:32:49Z
- 输出节点：200 条（上限 200）
- 存活率：11789 / 16561（71.2%）
- 真实检测：选取 5000 个节点经 sing-box 实测，延迟 204 通过且必检 AI（OpenAI/ChatGPT）通过的纯净节点 2528 个
- AI 纯净度分布（输出节点，通过 x/7 项）：7 项 100 条，6 项 87 条，5 项 5 条，4 项 7 条，2 项 1 条
- 出口地区：亚洲节点 185 条（其中日/新/韩/台 141 条），非亚洲 15 条
- 订阅源：15 个，成功 15 个
- 排序优先级（只从云端实测通过的节点里选，数量上限 200 条）：① 亚洲分档：日本/新加坡/韩国/台湾 > 其余亚洲 > 非亚洲（出口地区取 Cloudflare trace 的 loc，亚洲纯净节点不足时才由非亚洲补位）；② AI 纯净度：7 项 AI 服务检测通过数越多越靠前（OpenAI/ChatGPT 必检，不通过不收录）；③ 实测延迟越低越靠前；④ 同分 tie-break：非 Cloudflare 在前 → 来源分层（t.me/ 与 @ripaojiedian > 其余来源 > @Raydikalx 域名入口 > @Raydikalx 纯 IP，@HardVpn_robot 不收录）→ 端口档（443/8443/8080/2053 > 其余标准端口 > 末档）→ 国内可用性打分降序 → vless/trojan 先于 vmess、非裸 tcp 先于裸 tcp。不检测下载速度；末档端口（1270、52014、>=10000）与 TCP 可达节点都不用于补齐；Cloudflare 入口最多 150 条（本次 11 条）。

| 协议 | 节点数 |
| --- | --- |
| vmess | 17 |
| vless | 128 |
| trojan | 6 |
| ss | 49 |

## 亚洲优先、AI 纯净度高的 20 个节点

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | AI 纯净度 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | JP 🇯🇵 / @Raydikalx / 174D18 | 🇯🇵 日本 | vmess | 116.206.92.180:443 | 472 ms | 7/7 |
| 2 | JP 🇯🇵 / @Raydikalx / 8FA680 | 🇯🇵 日本 | ss | jp.sth-outline.giize.com:1081 | 520 ms | 7/7 |
| 3 | JP 🇯🇵 / @Raydikalx / 23139B | 🇯🇵 日本 | vless | 35.213.73.162:443 | 627 ms | 7/7 |
| 4 | JP 🇯🇵 / @Raydikalx / A73162 | 🇯🇵 日本 | vless | 35.213.73.162:8443 | 635 ms | 7/7 |
| 5 | JP 🇯🇵 / @Raydikalx / 9739CE | 🇯🇵 日本 | vless | 38.207.136.179:443 | 635 ms | 7/7 |
| 6 | JP 🇯🇵 / @Raydikalx / AA31A8 | 🇯🇵 日本 | vless | 158.101.151.157:443 | 636 ms | 7/7 |
| 7 | JP 🇯🇵 / @Raydikalx / 883767 | 🇯🇵 日本 | vless | 129.203.128.199:443 | 636 ms | 7/7 |
| 8 | JP 🇯🇵 / @Raydikalx / 1C659B | 🇯🇵 日本 | vless | 23.175.24.62:443 | 638 ms | 7/7 |
| 9 | JP 🇯🇵 / @Raydikalx / 3BC46A | 🇯🇵 日本 | vless | 85.234.83.253:443 | 638 ms | 7/7 |
| 10 | JP 🇯🇵 / @Raydikalx / 8C2DB5 | 🇯🇵 日本 | vless | 103.137.215.121:443 | 638 ms | 7/7 |
| 11 | 🇯🇵JP_8/627KB/s/A004-260618 [d5503dac78e… | 🇯🇵 日本 | vless | 158.101.151.157:443 | 639 ms | 7/7 |
| 12 | 🇯🇵JP_88/697KB/s/A004-260618 [8a97047ce0… | 🇯🇵 日本 | vless | 38.207.136.179:443 | 639 ms | 7/7 |
| 13 | 🇯🇵JP_13/644KB/s/A004-260618 [cd167db559… | 🇯🇵 日本 | vless | 116.206.93.33:443 | 639 ms | 7/7 |
| 14 | JP 🇯🇵 / @Raydikalx / A399D8 | 🇯🇵 日本 | vless | 116.206.93.33:443 | 641 ms | 7/7 |
| 15 | JP 🇯🇵 / @Raydikalx / 1905F9 | 🇯🇵 日本 | vless | fuji.etherhub.cc:443 | 644 ms | 7/7 |
| 16 | JP 🇯🇵 / @Raydikalx / 47BC84 | 🇯🇵 日本 | vless | 23.175.24.78:443 | 645 ms | 7/7 |
| 17 | 🇯🇵JP_89/652KB/s/M003-260806 [d1d4e9eca8… | 🇯🇵 日本 | vmess | 168.138.43.75:80 | 648 ms | 7/7 |
| 18 | JP 🇯🇵 / @Raydikalx / E4E31B | 🇯🇵 日本 | vmess | 161.33.20.255:8880 | 648 ms | 7/7 |
| 19 | JP 🇯🇵 / @Raydikalx / 256754 | 🇯🇵 日本 | vmess | 129.225.213.140:2095 | 648 ms | 7/7 |
| 20 | JP 🇯🇵 / @Raydikalx / 1E1C14 | 🇯🇵 日本 | vmess | 168.138.43.75:80 | 649 ms | 7/7 |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实检测（开关、并发、超时、延迟地址、出口地区地址、`ai_checks` 里的 AI 检测地址与必检/加分项）、最低存活与纯净节点阈值。
- 真实检测依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
