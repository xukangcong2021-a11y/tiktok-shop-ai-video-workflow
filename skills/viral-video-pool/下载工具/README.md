# 主下载工具

从项目根执行 `python3 script/pool.py doctor` 检查 Python 环境中的工具。视频处理用 Python 3.9+、FFmpeg 和 ffprobe，用 yt-dlp 下载公开视频。备用网页脚本需要 Chrome 和 Playwright，离线语音转写可用已安装的 `mlx-whisper` 与已缓存模型。

`script/pool.py prepare` 会调用主下载工具并把原文件归档。单独下载并完整解码检查时，指定一个素材目录，从项目根运行。

```bash
python3 下载工具/yt_dlp_download.py "$URL" '对标视频原文件/下载样本'
```

主工具失败时，查看 [备用渠道](../备用渠道/README.md)。
