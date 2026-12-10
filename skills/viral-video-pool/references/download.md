# TikTok 下载与续跑

从项目根读取 `备用渠道/sites.json`。`备用渠道/index.html` 是可浏览的索引。`--fallback-dir` 可指向项目内另选的备用目录或同格式 JSON，备用脚本位于该目录的 `scripts/`。

`prepare` 先复用本地或已下载的原片，然后尝试 `yt-dlp`。TikTok 下载失败时按库内已配置的入口继续尝试 TikWM、效率坊和 TikTok 直连脚本。当渠道返回每日次数用尽或限流时，本轮跳过这个渠道并继续下一项。日志在原片归档目录对应素材下的 `*.attempts.json`，不指定原片目录时在工作目录 `downloads/`。旧的网页脚本使用本机代理环境变量和独立浏览器环境。

已配置的渠道均失效时，根据站点库中近期记录选还能试的匹配项。例如「下载狗」使用其 TikTok 专用页。现有入口均不可用时，搜索仍支持 TikTok 公开视频的下载资源，用同一条公开样本验证返回视频 ID、文件大小、视频轨和完整解码。有实测成功的资源时立即保存原片，再把相对 `file` 路径补入清单并重跑。按站点库的字段记录名称、网址、平台、核验日期、适用限制和已确认的调用方式，同时更新同目录 `index.html`。对本轮用过的旧资源追加实测结果。额度错误、网络错误和平台不可见分别记录，尚未验证的候选保留为候选。

如要跑已有的脚本，进入项目根后使用下列相对路径，`TARGET` 指向本项目的原片归档路径。

```bash
python3 备用渠道/scripts/tikwm_download.py "$URL" "$TARGET"
python3 备用渠道/scripts/tiktok_download.py "$URL" "$TARGET"
python3 备用渠道/scripts/tiktok_browser_download.py "$URL" "$TARGET"
```

最终仍无法取得画面时，保留视频 ID、原链接和阻碍，报告标记待拆解。
