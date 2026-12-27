# v2ray-sub

自动聚合公开 V2ray 订阅源：抓取 → 解码 → 解析 → 去重 → TCP 初筛 → sing-box 真实测速（延迟 + 下载速度）→ 综合排序截断。每 6 小时由 GitHub Actions 自动更新，无需人工干预。

> 本项目只聚合公开分享的节点链接，不托管、不运营任何节点。公开免费节点安全性未知，请勿用于登录账号、支付等敏感操作；使用前请自行评估风险，并遵守所在地区的法律法规。

## 订阅地址

把下面的链接直接填进客户端（内容为 base64 编码的订阅，按延迟与下载速度综合排序，越靠前越好）：

| 文件 | 内容 | 链接 |
| --- | --- | --- |
| all.txt | 全部存活节点 | [https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/all.txt) |
| vmess.txt | 仅 vmess | [vmess.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vmess.txt) |
| vless.txt | 仅 vless | [vless.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/vless.txt) |
| trojan.txt | 仅 trojan | [trojan.txt](https://raw.githubusercontent.com/zgwd666/v2ray-sub/main/dist/trojan.txt) |

## 当前状态

- 最后更新：2026-12-27T05:24:10Z
- 输出节点：500 条（上限 500）
- 存活率：11239 / 15752（71.3%）
- 真实测速：TCP 延迟最低的 1600 个节点经 sing-box 实测，通过 244 个
- 订阅源：15 个，成功 15 个

| 协议 | 节点数 |
| --- | --- |
| vmess | 118 |
| vless | 346 |
| trojan | 36 |
| ss | 0 |

## 延迟低、速度快的 20 个节点

| # | 名称 | 协议 | 地址 | 延迟 | 下载速度 |
| --- | --- | --- | --- | --- | --- |
| 1 | CF中转_122711088 t.me/rjsxrd | vless | 172.67.232.109:443 | 103 ms | 0 KB/s |
| 2 | US 🇺🇸 / @Raydikalx / 63B375 | vless | 188.114.99.0:443 | 105 ms | 0 KB/s |
| 3 | US 🇺🇸 / @Raydikalx / 27FFBE | vless | 104.20.28.233:443 | 108 ms | 0 KB/s |
| 4 | 🇺🇸US_138/2.6MB/s/B007-260618 [7a03e4f54… | vless | 154.197.64.252:443 | 110 ms | 0 KB/s |
| 5 | CF中转_1227115682 t.me/rjsxrd | vless | 172.66.170.172:443 | 110 ms | 0 KB/s |
| 6 | 🇱🇻 [VL] Латвия #1935 / РосТуннель t.me/… | vless | 162.159.228.255:443 | 112 ms | 0 KB/s |
| 7 | 🇺🇸US_819/1008KB/s/B004-260618 [62d8d63e… | vless | 188.114.98.0:443 | 115 ms | 0 KB/s |
| 8 | 🇺🇸US_1359/3.0MB/s/B007-260618 [2a6d6b9c… | vless | 8.6.112.0:443 | 116 ms | 0 KB/s |
| 9 | 🇺🇸US_21/1.4MB/s/A004-260618 [f59d103786… | vless | 45.135.235.255:443 | 117 ms | 0 KB/s |
| 10 | 🇺🇸US_2214/1.2MB/s/M003-260806 [333e3fac… | vless | 104.20.28.74:8080 | 117 ms | 0 KB/s |
| 11 | 🇺🇸US_904/790KB/s/B004-260618 [1d6ba0810… | vless | 188.114.98.0:443 | 119 ms | 0 KB/s |
| 12 | 🇺🇸US_2351/1.1MB/s/M003-260806 [ec80cae2… | vless | 104.20.19.236:443 | 122 ms | 0 KB/s |
| 13 | 🇺🇸US_906/941KB/s/B004-260618 [2779c9be0… | trojan | 104.26.5.57:443 | 123 ms | 0 KB/s |
| 14 | 🇺🇸US_290/2.3MB/s/M003-260806 [0ed7cde02… | vless | 185.18.250.2:443 | 126 ms | 0 KB/s |
| 15 | 🇺🇸US_35/2.2MB/s/B006-260618 [6df4e248b9… | vless | 185.18.250.2:443 | 126 ms | 0 KB/s |
| 16 | 🇺🇸US_1978/3.1MB/s/M003-260806 [a3aec5cf… | vless | 162.159.130.234:443 | 127 ms | 0 KB/s |
| 17 | 🇺🇸US_1882/977KB/s/M003-260806 [cf44b632… | vless | 172.64.149.192:443 | 127 ms | 0 KB/s |
| 18 | 🇺🇸US_140/1.2MB/s/M003-260806 [dbff9ddd1… | trojan | 172.67.71.122:443 | 129 ms | 0 KB/s |
| 19 | CF中转_1227113062 t.me/rjsxrd | vless | 190.93.245.187:8443 | 130 ms | 0 KB/s |
| 20 | 🇺🇸US_17/2.8MB/s/M003-260806 [179900f0ce… | vless | 46.202.30.193:443 | 130 ms | 0 KB/s |

## 配置

- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。
- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。
- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。
- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。
