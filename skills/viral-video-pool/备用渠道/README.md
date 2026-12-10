# 备用渠道

`script/pool.py prepare` 在主工具无法取得 TikTok 原片时，依次尝试 TikWM、效率坊和 TikTok 直连。各渠道的脚本都在 `scripts/`。本轮遇到额度耗尽时，后续条目跳过该渠道。

| 渠道 | 脚本或入口 | 验证方式 |
| --- | --- | --- |
| TikWM | [`scripts/tikwm_download.py`](scripts/tikwm_download.py) | 比对视频 ID、时长并完整解码 |
| 效率坊 | [`scripts/tiktok_download.py`](scripts/tiktok_download.py) | 独立浏览器解析，检查可播放媒体和额度状态 |
| TikTok 直连 | [`scripts/tiktok_browser_download.py`](scripts/tiktok_browser_download.py) | 使用视频详情页的公开媒体信息并检查视频轨 |
| 下载狗 | [TikTok 专用页](https://www.xiazaitool.com/tiktok) | 可手动验证，关注当天额度 |

三条脚本均接收公开视频链接和输出文件路径。从项目根使用，例如：

```bash
python3 备用渠道/scripts/tikwm_download.py "$URL" '对标视频原文件/样本.mp4'
```

渠道都不可用时，用同一公开样本验证其他候选。核对视频 ID、实际媒体时长和完整解码后，将有效渠道加到 [渠道清单](sites.json) 与 [索引](index.html)，再归档取得的原片并续跑。
