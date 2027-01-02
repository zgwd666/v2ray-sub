# v2ray-sub

自动聚合公开 V2ray 订阅源：抓取 → 解码 → 解析 → 去重 → TCP 初筛 → sing-box 真实检测（延迟 + 出口地区 + ChatGPT 等 AI 可用性）→ 国内三网 tcping 可达、国内可用、AI 纯净度、延迟、亚洲排序截断。每 6 小时由 GitHub Actions 自动更新，无需人工干预。

> 本项目只聚合公开分享的节点链接，不托管、不运营任何节点。公开免费节点安全性未知，请勿用于登录账号、支付等敏感操作；使用前请自行评估风险，并遵守所在地区的法律法规。

## 订阅地址

把下面的链接直接填进客户端（内容为 base64 编码的订阅，优中选优：按“国内三网 tcping 可达第一、国内可用第二、AI 纯净度第三、实测延迟第四、亚洲出口第五”排序，越靠前越好）：

节点名称直接使用简洁标签，例如 "🇯🇵 日本 85ms AI 5/7"（不再保留冗长的原始名称）：地区取节点出口 IP 经 Cloudflare trace 查到的国家/地区；延迟为 sing-box 经该节点访问 gstatic generate_204 的实测耗时；AI x/7 为该节点实际访问 7 项 AI 服务检测地址的通过数（OpenAI/ChatGPT 为必检项，不通的节点不收录；Claude、Gemini、Google AI Studio、Grok、Copilot、Anthropic 为加分项，通过越多越纯）。本订阅不再检测下载速度。

| 文件 | 内容 | 链接 |
| --- | --- | --- |
| all.txt | 全部存活节点 | [https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt) |
| vmess.txt | 仅 vmess | [vmess.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vmess.txt) |
| vless.txt | 仅 vless | [vless.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vless.txt) |
| trojan.txt | 仅 trojan | [trojan.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/trojan.txt) |
| ss.txt | 仅 ss | [ss.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/ss.txt) |

## 当前状态

- 最后更新：2027-01-02T09:30:49Z
- 输出节点：200 条（上限 200）
- 存活率：11415 / 16180（70.6%）
- 真实检测：选取 5000 个节点经 sing-box 实测，延迟 204 通过且必检 AI（OpenAI/ChatGPT）通过的纯净节点 2670 个
- AI 纯净度分布（输出节点，通过 x/7 项）：6 项 150 条，5 项 35 条，4 项 11 条，3 项 3 条，2 项 1 条
- 出口地区：亚洲节点 23 条（其中日/新/韩/台 20 条），非亚洲 177 条
- 国内可用性构成：高置信来源（t.me/、@ripaojiedian）22 条，其余来源 25 条，@Raydikalx 153 条；域名入口 37 条，纯 IP 入口 163 条
- 国内可达：探测 68 条，三网/两网/单网/不通 = 68/0/0/0；口径为 api.hk0.cc 的国内电信/联通/移动节点对节点入口 host:port 的 TCP 握手可达性与延迟，不等于完整代理可用
- 订阅源：15 个，成功 15 个
- 排序优先级（只从云端实测通过的节点里选，数量上限 200 条）：⓪ 国内三网 tcping 可达优先（api.hk0.cc，数据为入口 host:port 握手可达，不等于完整代理可用）：三网全通 > 两网 > 单网 > 未探测（含接口不可用）> 探测了但三网全不通，只调整先后不剔除；① 非 Cloudflare 入口在前（CF 入口国内真代理成功率约 0.9%）；② 国内可用性综合分降序：域名入口 +30、非 CF +30、grpc +25 / ws +15 / xhttp、raw +10、TLS +5、8443 +25 / 443 +15、vless/trojan +5、ss -25，t.me/ 与 @ripaojiedian 高置信来源再加 40（依据多轮国内真代理复核：域名入口命中 26.3% 对纯 IP 4.1%，t.me/ 来源 33/66 对其余来源 3/55）；③ AI 纯净度：7 项 AI 服务检测通过数越多越靠前（OpenAI/ChatGPT 必检，不通过不收录）；④ 实测延迟越低越靠前；⑤ 亚洲分档：日本/新加坡/韩国/台湾 > 其余亚洲 > 非亚洲（出口地区取 Cloudflare trace 的 loc，前三项都相同时才生效）；⑥ 同分细化：端口档（443/8443/8080/2053 > 其余标准端口 > 末档）→ vless/trojan 先于 vmess、非裸 tcp 先于裸 tcp。不检测下载速度；末档端口（1270、52014、>=10000）整条不收录、@HardVpn_robot 剔除、TCP 可达节点不用于补齐；Cloudflare 入口最多 150 条（本次 0 条）。

| 协议 | 节点数 |
| --- | --- |
| vmess | 2 |
| vless | 193 |
| trojan | 4 |
| ss | 1 |

## 推荐前 20 个节点（国内三网可达 → 国内可用 → AI 纯净度 → 延迟 → 亚洲）

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | AI 纯净度 | 国内三网 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 马来西亚/@ripaojiedian | 🇺🇸 美国 | vless | barbered-mattocks.video-streams.org:443 | 250 ms | 6/7 | 三网 |
| 2 | 加拿大/@ripaojiedian | 🇺🇸 美国 | vless | anecdotal-part.video-streams.org:443 | 251 ms | 6/7 | 三网 |
| 3 | 🇺🇸 [VL] США #6808 / РосТуннель t.me/rjs… | 🇩🇪 德国 | vless | sos.v4.rnpteam.com:443 | 783 ms | 6/7 | 三网 |
| 4 | AetrisVPN White list ┃ ✅ SNI: www.micro… | 🇳🇱 荷兰 | vless | nl1.shemrongold.com:443 | 613 ms | 6/7 | 三网 |
| 5 | 瑞士_010212017 t.me/rjsxrd | 🇩🇪 德国 | vless | 185.18.250.2:443 | 146 ms | 6/7 | 三网 |
| 6 | 🇮🇱 [VL] Израиль #9207 / РосТуннель t.me… | 🇺🇸 美国 | vless | 146.75.105.242:443 | 206 ms | 6/7 | 三网 |
| 7 | US 🇺🇸 / @Raydikalx / 6C5ABD | 🇺🇸 美国 | vless | joyfuller-altruists.quick-cdn.net:443 | 271 ms | 6/7 | 三网 |
| 8 | US 🇺🇸 / @Raydikalx / 4ED276 | 🇺🇸 美国 | vless | adheres-scruple.quick-cdn.net:443 | 277 ms | 6/7 | 三网 |
| 9 | US 🇺🇸 / @Raydikalx / 2F963F | 🇺🇸 美国 | vless | guessable-turnpikes.cdn-content.com:443 | 283 ms | 6/7 | 三网 |
| 10 | US 🇺🇸 / @Raydikalx / 152F87 | 🇺🇸 美国 | vless | imaginary-warren.video-streams.org:443 | 290 ms | 6/7 | 三网 |
| 11 | US 🇺🇸 / @Raydikalx / 0FE929 | 🇺🇸 美国 | vless | piracy-android.video-streams.org:443 | 335 ms | 6/7 | 三网 |
| 12 | 日本3/@ripaojiedian | 🇯🇵 日本 | vless | 139.162.90.40:443 | 613 ms | 6/7 | 三网 |
| 13 | 日本5/@ripaojiedian | 🇯🇵 日本 | vless | 139.162.116.131:443 | 618 ms | 6/7 | 三网 |
| 14 | 日本4/@ripaojiedian | 🇯🇵 日本 | vless | 139.162.91.247:443 | 627 ms | 6/7 | 三网 |
| 15 | 日本/@ripaojiedian | 🇯🇵 日本 | vless | 45.76.207.73:443 | 642 ms | 6/7 | 三网 |
| 16 | Бесплатный VPN tg:VLESSFORU 🇳🇱 t.me/rjs… | 🇸🇪 瑞典 | vless | 144.31.175.112:8443 | 666 ms | 6/7 | 三网 |
| 17 | 日本1/@ripaojiedian | 🇯🇵 日本 | vless | 45.76.100.165:443 | 667 ms | 6/7 | 三网 |
| 18 | US 🇺🇸 / @Raydikalx / 748BB6 | 🇩🇪 德国 | vless | cdn.id.supercell.com:443 | 712 ms | 6/7 | 三网 |
| 19 | US 🇺🇸 / @Raydikalx / 43FF5E | 🇩🇪 德国 | vless | cdn.id.supercell.com:443 | 721 ms | 6/7 | 三网 |
| 20 | LU 🇱🇺 / @Raydikalx / FAC39E | 🇩🇪 德国 | vless | sos.v4.rnpteam.com:443 | 773 ms | 6/7 | 三网 |

## 后续可选项（TODO，尚未实现）

- 国内多线 HTTP 延迟 / 下载速率：当前只做 TCP 握手可达性，不含完整代理握手与出口验证。
- 国内探针真实代理回归：用 sing-box 在国内机器上端到端复核，持续校准国内可用性权重。
- 国内探测备用 provider：当前使用 api.hk0.cc（免费无鉴权，QPS 10）；若其限流或改协议会自动 fail-open 退回原排序，后续可加备用数据源。
- 节点名中加入国内三网标记与更多 AI 服务（如 Perplexity、Meta AI）检测。

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实检测（开关、并发、超时、延迟地址、出口地区地址、`ai_checks` 里的 AI 检测地址与必检/加分项）、最低存活与纯净节点阈值。
- 真实检测依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
