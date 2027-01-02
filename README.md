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

- 最后更新：2027-01-02T11:23:23Z
- 输出节点：200 条（上限 200）
- 存活率：11479 / 16230（70.7%）
- 真实检测：选取 5000 个节点经 sing-box 实测，延迟 204 通过且必检 AI（OpenAI/ChatGPT）通过的纯净节点 2630 个
- AI 纯净度分布（输出节点，通过 x/7 项）：6 项 162 条，5 项 29 条，4 项 7 条，3 项 2 条
- 出口地区：亚洲节点 16 条（其中日/新/韩/台 14 条），非亚洲 184 条
- 国内可用性构成：高置信来源（t.me/、@ripaojiedian）14 条，其余来源 22 条，@Raydikalx 164 条；域名入口 34 条，纯 IP 入口 166 条
- 国内可达：探测 54 条，三网/两网/单网/不通 = 54/0/0/0；口径为 api.hk0.cc 的国内电信/联通/移动节点对节点入口 host:port 的 TCP 握手可达性与延迟，不等于完整代理可用
- 订阅源：本轮尝试 16 个，成功 16 个
- 源状态：启用 16 个（其中试用 1、固定 pinned 0），已停用 0 个（各源近 7 天贡献与停用原因见下方“源状态”）
- 排序优先级（只从云端实测通过的节点里选，数量上限 200 条）：⓪ 国内三网 tcping 可达优先（api.hk0.cc，数据为入口 host:port 握手可达，不等于完整代理可用）：三网全通 > 两网 > 单网 > 未探测（含接口不可用）> 探测了但三网全不通，只调整先后不剔除；① 非 Cloudflare 入口在前（CF 入口国内真代理成功率约 0.9%）；② 国内可用性综合分降序：域名入口 +30、非 CF +30、grpc +25 / ws +15 / xhttp、raw +10、TLS +5、8443 +25 / 443 +15、vless/trojan +5、ss -25，t.me/ 与 @ripaojiedian 高置信来源再加 40（依据多轮国内真代理复核：域名入口命中 26.3% 对纯 IP 4.1%，t.me/ 来源 33/66 对其余来源 3/55）；③ AI 纯净度：7 项 AI 服务检测通过数越多越靠前（OpenAI/ChatGPT 必检，不通过不收录）；④ 实测延迟越低越靠前；⑤ 亚洲分档：日本/新加坡/韩国/台湾 > 其余亚洲 > 非亚洲（出口地区取 Cloudflare trace 的 loc，前三项都相同时才生效）；⑥ 同分细化：端口档（443/8443/8080/2053 > 其余标准端口 > 末档）→ vless/trojan 先于 vmess、非裸 tcp 先于裸 tcp。不检测下载速度；末档端口（1270、52014、>=10000）整条不收录、@HardVpn_robot 剔除、TCP 可达节点不用于补齐；Cloudflare 入口最多 150 条（本次 0 条）。

| 协议 | 节点数 |
| --- | --- |
| vmess | 2 |
| vless | 194 |
| trojan | 3 |
| ss | 1 |

## 推荐前 20 个节点（国内三网可达 → 国内可用 → AI 纯净度 → 延迟 → 亚洲）

| # | 名称 | 地区 | 协议 | 地址 | 延迟 | AI 纯净度 | 国内三网 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 加拿大/@ripaojiedian | 🇺🇸 美国 | vless | anecdotal-part.video-streams.org:443 | 299 ms | 6/7 | 三网 |
| 2 | 马来西亚/@ripaojiedian | 🇺🇸 美国 | vless | barbered-mattocks.video-streams.org:443 | 321 ms | 6/7 | 三网 |
| 3 | AetrisVPN White list ┃ ✅ SNI: www.micro… | 🇳🇱 荷兰 | vless | nl1.shemrongold.com:443 | 1868 ms | 6/7 | 三网 |
| 4 | 🇮🇱 [VL] Израиль #9172 / РосТуннель t.me… | 🇺🇸 美国 | vless | 146.75.105.242:443 | 187 ms | 6/7 | 三网 |
| 5 | US 🇺🇸 / @Raydikalx / 6C5ABD | 🇺🇸 美国 | vless | joyfuller-altruists.quick-cdn.net:443 | 212 ms | 6/7 | 三网 |
| 6 | US 🇺🇸 / @Raydikalx / 2F963F | 🇺🇸 美国 | vless | guessable-turnpikes.cdn-content.com:443 | 259 ms | 6/7 | 三网 |
| 7 | 美国1/@ripaojiedian | 🇺🇸 美国 | vless | 172.235.58.87:443 | 263 ms | 6/7 | 三网 |
| 8 | US 🇺🇸 / @Raydikalx / 0FE929 | 🇺🇸 美国 | vless | piracy-android.video-streams.org:443 | 269 ms | 6/7 | 三网 |
| 9 | US 🇺🇸 / @Raydikalx / 152F87 | 🇺🇸 美国 | vless | imaginary-warren.video-streams.org:443 | 281 ms | 6/7 | 三网 |
| 10 | US 🇺🇸 / @Raydikalx / 4ED276 | 🇺🇸 美国 | vless | adheres-scruple.quick-cdn.net:443 | 281 ms | 6/7 | 三网 |
| 11 | US 🇺🇸 / @Raydikalx / 748BB6 | 🇩🇪 德国 | vless | cdn.id.supercell.com:443 | 676 ms | 6/7 | 三网 |
| 12 | 日本4/@ripaojiedian | 🇯🇵 日本 | vless | 139.162.91.247:443 | 682 ms | 6/7 | 三网 |
| 13 | 日本3/@ripaojiedian | 🇯🇵 日本 | vless | 139.162.90.40:443 | 691 ms | 6/7 | 三网 |
| 14 | 日本5/@ripaojiedian | 🇯🇵 日本 | vless | 139.162.116.131:443 | 692 ms | 6/7 | 三网 |
| 15 | Бесплатный VPN tg:VLESSFORU 🇳🇱 t.me/rjs… | 🇸🇪 瑞典 | vless | 144.31.175.112:8443 | 693 ms | 6/7 | 三网 |
| 16 | 日本/@ripaojiedian | 🇯🇵 日本 | vless | 45.76.207.73:443 | 740 ms | 6/7 | 三网 |
| 17 | US 🇺🇸 / @Raydikalx / 43FF5E | 🇩🇪 德国 | vless | cdn.id.supercell.com:443 | 1255 ms | 6/7 | 三网 |
| 18 | DE 🇩🇪 / @Raydikalx / 40B6E0 | 🇬🇧 英国 | vless | thelast.uber.space:443 | 1711 ms | 6/7 | 三网 |
| 19 | US 🇺🇸 / @Raydikalx / 1F4C95 | 🇺🇸 美国 | vless | c67s2.portablesubmarines.com:443 | 223 ms | 6/7 | 三网 |
| 20 | Бесплатный VPN tg:VLESSFORU 🇵🇱 t.me/rjs… | 🇵🇱 波兰 | vless | 191.217.251.59:4443 | 553 ms | 6/7 | 三网 |

## 源状态

近 7 天为 source_history.json 保留的各轮合计；纯率 = 该源进入 sing-box 实测的节点里 AI 纯净节点（延迟 204 + OpenAI 必检通过）占比；输出 = 该源进入当前订阅的节点数。质量停用以最近 5 轮合计判定（且累计 tested ≥ 100）：unique < 200、存活率 < 20.0% 或纯率 < 5.0% 即停用；连续 3 轮抓取失败直接停用；pinned 源只在连续 7 天抓取失败时停用；停用源每 7 天复检、连续 2 次达标恢复（复检单轮需 unique / 存活率 / 纯率达标且 tested ≥ 20，即 min_tested 均摊到 window_rounds 轮）；试用源观察 3 轮后达标转正、不达标移除。

| 源 | 近 7 天 unique | 纯率 | 输出 | 状态 | 停用原因 |
| --- | --- | --- | --- | --- | --- |
| free-nodes/v2rayfree | 20 | 33.3% | 0 | 启用 | - |
| mfuu/FreeProxies | 58 | 0.0% | 0 | 启用 | - |
| Pawdroid/Free-servers | 9 | 33.3% | 2 | 启用 | - |
| ripaojiedian/freenode | 13 | 76.9% | 8 | 启用 | - |
| peasoft/NoMoreWalls | 293 | 10.3% | 1 | 启用 | - |
| ermaozi/get_subscribe | 85 | 10.5% | 2 | 启用 | - |
| 0xRadikal/Free-v2ray-Configs | 8685 | 62.2% | 164 | 启用 | - |
| barry-far/V2ray-Config | 322 | 54.1% | 6 | 启用 | - |
| Barabama/FreeNodes | 2169 | 50.7% | 9 | 启用 | - |
| mahdibland/V2RayAggregator | 3720 | 0.2% | 0 | 启用 | - |
| MatinGhanbari/v2ray-configs | 193 | 61.9% | 0 | 启用 | - |
| ALIILAPRO/v2rayNG-Config | 130 | 100.0% | 0 | 启用 | - |
| whoahaow/rjsxrd | 285 | 74.7% | 6 | 启用 | - |
| Leon406/SubCrawler | 101 | 16.7% | 0 | 启用 | - |
| ShatakVPN/ConfigForge-V2Ray | 147 | 84.0% | 2 | 启用 | - |
| haiwanai/free-nodes | 0 | 0.0% | 0 | 试用中（1/3 轮） | - |

## 后续可选项（TODO，尚未实现）

- 国内多线 HTTP 延迟 / 下载速率：当前只做 TCP 握手可达性，不含完整代理握手与出口验证。
- 国内探针真实代理回归：用 sing-box 在国内机器上端到端复核，持续校准国内可用性权重。
- 国内探测备用 provider：当前使用 api.hk0.cc（免费无鉴权，QPS 10）；若其限流或改协议会自动 fail-open 退回原排序，后续可加备用数据源。
- 节点名中加入国内三网标记与更多 AI 服务（如 Perplexity、Meta AI）检测。

## 配置

- 订阅源：`config/sources.json`，增删条目即可。字段：`enabled`（false 为停用）、`pinned`（固定源，只在连续 7 天抓取失败时停用）、`probation`（新源试用期）、`disabled_reason` / `disabled_at`（自动停用原因与时间）、`added_at`（发现加入时间）、`recheck_pass`（复检连续达标次数）。手动把 `enabled` 设为 false 且不填 `disabled_reason` 的源不会被自动复检。
- 源自动管理：`config/settings.json` 的 `source_management`（判定窗口、unique/存活率/纯率门槛、连续抓取失败轮数、pinned 天数、复检间隔与恢复次数、试用期门槛、历史保留天数/轮数）。每轮各源统计写入 `source_history.json`（保留最近 7 天且最多 28 轮），自动开关写回 `config/sources.json` 并与订阅产出一起由 Actions 提交。
- 新源发现：`.github/workflows/source-discovery.yml` 每周一 UTC 03:17 自动运行，也可在 Actions 页面手动触发 Discover sources；用 `GITHUB_TOKEN` 调 GitHub Search API，按 `source_management.discovery` 里的关键词、推送时间（`pushed_days`）、stars 门槛（`min_stars`）、常见路径（`paths`）寻找候选，需满足 `parsed ≥ min_parsed`、TCP 抽查存活率 ≥ `min_alive_rate` 且 URL 不重复，才以 `probation=true` 加入，每周最多 `max_per_week` 个。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实检测（开关、并发、超时、延迟地址、出口地区地址、`ai_checks` 里的 AI 检测地址与必检/加分项）、最低存活与纯净节点阈值。
- 真实检测依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
