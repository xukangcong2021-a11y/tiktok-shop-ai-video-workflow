#!/usr/bin/env python3
"""从 TikTok 视频详情页取得公开媒体，输出 MP4 与元数据。

从项目根运行 python3 备用渠道/scripts/tiktok_browser_download.py <TikTok 长链接> <输出文件>。
Chrome 和 Playwright 使用独立页面环境。媒体请求沿用该页面的会话。
"""
import json
import os
import re
import sys
import time

UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')
PROXY = next((os.environ[key] for key in ('HTTPS_PROXY', 'https_proxy', 'HTTP_PROXY', 'http_proxy') if os.environ.get(key)), '')


def log(msg):
    print(f'[{time.strftime("%H:%M:%S")}] {msg}', flush=True)


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    url, out = sys.argv[1], sys.argv[2]

    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        settings = {'proxy': {'server': PROXY}} if PROXY else {}
        browser = p.chromium.launch(channel='chrome', headless=True, **settings)
        ctx = browser.new_context(user_agent=UA, locale='en-US',
                                  viewport={'width': 1280, 'height': 900})
        page = ctx.new_page()

        log('打开视频页...')
        page.goto(url, wait_until='domcontentloaded', timeout=60000)
        page.wait_for_timeout(6000)

        m = re.search(
            r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>',
            page.content(), re.S)
        if not m:
            log('页面无数据JSON(可能被风控页拦截)')
            sys.exit(2)
        data = json.loads(m.group(1))
        item = (data['__DEFAULT_SCOPE__']['webapp.video-detail']
                ['itemInfo']['itemStruct'])
        video = item['video']
        play = video.get('playAddr') or video.get('downloadAddr')
        stats = item.get('stats', {})
        log(f"文案: {item.get('desc', '')[:100]}")
        log(f"播放{stats.get('playCount')} 赞{stats.get('diggCount')}")
        if not play:
            log('无 playAddr')
            sys.exit(3)

        meta = {'title': item.get('desc', ''),
                'author': item.get('author', {}).get('uniqueId'),
                'id': item.get('id'), 'stats': stats,
                'duration': video.get('duration'), 'cover': video.get('cover')}
        with open(out + '.meta.json', 'w') as f:
            json.dump(meta, f, ensure_ascii=False, indent=1)

        log('context.request 带cookie下载...')
        resp = ctx.request.get(play, headers={
            'Referer': 'https://www.tiktok.com/', 'Range': 'bytes=0-'},
            timeout=120000)
        log(f'下载状态: {resp.status}')
        if resp.status not in (200, 206):
            sys.exit(4)
        body = resp.body()
        with open(out, 'wb') as f:
            f.write(body)
        size = len(body)
        if size < 100_000:
            log(f'文件异常({size}B)')
            sys.exit(5)
        log(f'完成: {out} ({size/1048576:.1f}MB)')
        browser.close()


if __name__ == '__main__':
    main()
