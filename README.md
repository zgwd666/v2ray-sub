# v2ray-sub

自动聚合公开 V2ray 订阅源：抓取 → 解码 → 解析 → 去重 → TCP 初筛 → sing-box 真实检测（延迟 + 出口地区 + ChatGPT 等 AI 可用性）→ 国内可用优先、亚洲纯净节点优先排序截断。每 6 小时由 GitHub Actions 自动更新，无需人工干预。

> 本项目只聚合公开分享的节点链接，不托管、不运营任何节点。公开免费节点安全性未知，请勿用于登录账号、支付等敏感操作；使用前请自行评估风险，并遵守所在地区的法律法规。

## 订阅地址

把下面的链接直接填进客户端（内容为 base64 编码的订阅，优中选优：按“国内三网 tcping 可达第一、国内可用第二、AI 纯净度第三、实测延迟第四、亚洲出口第五”排序，越靠前越好）：

节点名称直接使用简洁标签，例如 "🇯🇵 日本 85ms AI 5/7"（不再保留冗长的原始名称）：地区取节点出口 IP 经 Cloudflare trace 查到的国家/地区；延迟为 sing-box 经该节点访问 gstatic generate_204 的实测耗时；AI x/7 为该节点实际访问 7 项 AI 服务检测地址的通过数（OpenAI/ChatGPT 为必检项，不通的节点不收录；Claude、Gemini、Google AI Studio、Grok、Copilot、Anthropic 为加分项，通过越多越纯）。本订阅不再检测下载速度。

| 文件 | 内容 | 链接 |
| --- | --- | --- |
| all.txt | 全部存活节点 | [https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt) |
| vless.txt | 仅 vless | [vless.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vless.txt) |
| trojan.txt | 仅 trojan | [trojan.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/trojan.txt) |

## 当前状态

- 最后更新：2027-01-02T08:23:58Z
- 输出节点：200 条（上限 200）
- 存活率：11706 / 16590（70.6%）
- 真实检测：选取 5000 个节点经 sing-box 实测，延迟 204 通过且必检 AI（OpenAI/ChatGPT）通过的纯净节点 2521 个
- AI 纯净度分布（输出节点，通过 x/7 项）：6 项 120 条，5 项 23 条，4 项 57 条
- 出口地区：亚洲节点 20 条（其中日/新/韩/台 15 条），非亚洲 180 条
- 国内可用性构成：高置信来源（t.me/、@ripaojiedian）43 条，其余来源 13 条，@Raydikalx 144 条；域名入口 153 条，纯 IP 入口 47 条
- 国内可达：探测 0 条，三网/两网/单网/不通 = 0/0/0/0（本轮未取得 itdog.cn 数据：286 条候选均未探测成功，全部按未探测处理，排序退回原规则）；口径为 itdog.cn 对节点入口 host:port 的 TCP 握手可达性，不等于完整代理可用
- 订阅源：15 个，成功 15 个
- 排序优先级（只从云端实测通过的节点里选，数量上限 200 条）：⓪ 国内三网 tcping 可达优先（itdog.cn，数据为入口 host:port 握手可达，不等于完整代理可用）：三网全通 > 两网 > 单网 > 未探测（含 itdog 不可用）> 探测了但三网全不通，只调整先后不剔除；① 非 Cloudflare 入口在前（CF 入口国内真代理成功率约 0.9%）；② 国内可用性综合分降序：域名入口 +30、非 CF +30、grpc +25 / ws +15 / xhttp、raw +10、TLS +5、8443 +25 / 443 +15、vless/trojan +5、ss -25，t.me/ 与 @ripaojiedian 高置信来源再加 40（依据多轮国内真代理复核：域名入口命中 26.3% 对纯 IP 4.1%，t.me/ 来源 33/66 对其余来源 3/55）；③ AI 纯净度：7 项 AI 服务检测通过数越多越靠前（OpenAI/ChatGPT 必检，不通过不收录）；④ 实测延迟越低越靠前；⑤ 亚洲分档：日本/新加坡/韩国/台湾 > 其余亚洲 > 非亚洲（出口地区取 Cloudflare trace 的 loc，前三项都相同时才生效）；⑥ 同分细化：端口档（443/8443/8080/2053 > 其余标准端口 > 末档）→ vless/trojan 先于 vmess、非裸 tcp 先于裸 tcp。不检测下载速度；末档端口（1270、52014、>=10000）整条不收录、@HardVpn_robot 剔除、TCP 可达节点不用于补齐；Cloudflare 入口最多 150 条（本次 0 条）。

| 协议 | 节点数 |
| --- | --- |
| vmess | 0 |
| vless | 196 |
| trojan | 4 |
| ss | 0 |

## 推荐前 20 个节点（国内三网可达 → 国内可用 → AI 纯净度 → 延迟 → 亚洲）

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | AI 纯净度 | 国内三网 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 马来西亚/@ripaojiedian | 🇺🇸 美国 | vless | barbered-mattocks.video-streams.org:443 | 284 ms | 6/7 | - |
| 2 | 加拿大/@ripaojiedian | 🇺🇸 美国 | vless | anecdotal-part.video-streams.org:443 | 414 ms | 6/7 | - |
| 3 | 🇺🇸 [VL] США #6808 / РосТуннель t.me/rjs… | 🇩🇪 德国 | vless | sos.v4.rnpteam.com:443 | 805 ms | 6/7 | - |
| 4 | AetrisVPN White list ┃ ✅ SNI: www.micro… | 🇳🇱 荷兰 | vless | nl1.shemrongold.com:443 | 713 ms | 6/7 | - |
| 5 | CH 🇨🇭 / @Raydikalx / 4B9B00 | 🇨🇭 瑞士 | vless | ch3.skskks.top:8443 | 756 ms | 6/7 | - |
| 6 | 🇮🇹 t.me/V2rayngVPN | 🇧🇬 保加利亚 | vless | bl3-mwscloud.msemse.ru:443 | 1200 ms | 6/7 | - |
| 7 | 🇧🇬 [VL] Болгария #188 / РосТуннель t.me… | 🇮🇳 印度 | vless | in.smrtai.top:443 | 1387 ms | 6/7 | - |
| 8 | 美国1/@ripaojiedian | 🇺🇸 美国 | vless | 172.235.58.87:443 | 65 ms | 6/7 | - |
| 9 | 瑞士_010212017 t.me/rjsxrd | 🇩🇪 德国 | vless | 185.18.250.2:443 | 97 ms | 6/7 | - |
| 10 | US 🇺🇸 / @Raydikalx / A929BE | 🇺🇸 美国 | vless | aws27-a0b2.ir-learn.com:443 | 276 ms | 6/7 | - |
| 11 | US 🇺🇸 / @Raydikalx / 4ED276 | 🇺🇸 美国 | vless | adheres-scruple.quick-cdn.net:443 | 284 ms | 6/7 | - |
| 12 | US 🇺🇸 / @Raydikalx / 2F963F | 🇺🇸 美国 | vless | guessable-turnpikes.cdn-content.com:443 | 294 ms | 6/7 | - |
| 13 | US 🇺🇸 / @Raydikalx / 177435 | 🇺🇸 美国 | vless | aws26-31bb.ir-learn.com:443 | 314 ms | 6/7 | - |
| 14 | 🇺🇸 [VL] США #4361 / РосТуннель t.me/rjs… | 🇺🇸 美国 | vless | 216.227.161.95:7443 | 362 ms | 6/7 | - |
| 15 | US 🇺🇸 / @Raydikalx / 477FD8 | 🇺🇸 美国 | vless | aws25-1c33.ir-learn.com:443 | 380 ms | 6/7 | - |
| 16 | @meliproxyy | 🇨🇦 加拿大 | vless | aws21-d83b.ir-learn.com:443 | 399 ms | 6/7 | - |
| 17 | CA 🇨🇦 / @Raydikalx / 371439 | 🇨🇦 加拿大 | vless | aws21-d83b.ir-learn.com:443 | 409 ms | 6/7 | - |
| 18 | US 🇺🇸 / @Raydikalx / 6C5ABD | 🇺🇸 美国 | vless | joyfuller-altruists.quick-cdn.net:443 | 421 ms | 6/7 | - |
| 19 | US 🇺🇸 / @Raydikalx / 0FE929 | 🇺🇸 美国 | vless | piracy-android.video-streams.org:443 | 430 ms | 6/7 | - |
| 20 | 日本5/@ripaojiedian | 🇯🇵 日本 | vless | 139.162.116.131:443 | 564 ms | 6/7 | - |

## 后续可选项（TODO，尚未实现）

- 国内多线 HTTP 延迟 / 下载速率：当前只做 TCP 握手可达性，不含完整代理握手与出口验证。
- 国内探针真实代理回归：用 sing-box 在国内机器上端到端复核，持续校准国内可用性权重。
- itdog 新版接口免验证码探测：在完成人机验证 / token 引擎之前，云端无法直接拨测，探测失败时自动退回原排序。
- 节点名中加入国内三网标记与更多 AI 服务（如 Perplexity、Meta AI）检测。

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实检测（开关、并发、超时、延迟地址、出口地区地址、`ai_checks` 里的 AI 检测地址与必检/加分项）、最低存活与纯净节点阈值。
- 真实检测依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
