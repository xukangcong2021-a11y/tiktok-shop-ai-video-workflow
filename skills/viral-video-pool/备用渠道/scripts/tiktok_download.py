#!/usr/bin/env python3
"""通过效率坊的公开页面下载 TikTok 视频，输出 MP4 与元数据。

从项目根运行 python3 备用渠道/scripts/tiktok_download.py <TikTok 链接> <输出文件>。
网页解析使用 Chrome 和 Playwright，媒体下载读取 HTTPS_PROXY 或 HTTP_PROXY。
"""
import json
import os
import sys
import time
import urllib.request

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

    captured = []
    with sync_playwright() as p:
        # 解析阶段走国内直连(禁代理),与 douyin_download.py 一致
        browser = p.chromium.launch(channel='chrome', headless=True,
                                    args=['--no-proxy-server'])
        ctx = browser.new_context(user_agent=UA, locale='zh-CN',
                                  viewport={'width': 1512, 'height': 982})
        page = ctx.new_page()

        def on_response(resp):
            if '/api/url/parse' in resp.url:
                try:
                    captured.append(resp.json())
                except Exception:
                    pass
        page.on('response', on_response)

        log('打开效率坊...')
        page.goto('https://www.xiaolvfang.com/', wait_until='domcontentloaded',
                  timeout=45000)
        page.wait_for_timeout(3000)

        log('提交链接解析...')
        page.fill('#urlInput', url)
        page.click('#downloadButton')

        body = None
        for i in range(40):
            page.wait_for_timeout(1000)
            if captured:
                body = captured[-1]
                if body.get('data') or body.get('status') == 407:
                    break
        browser.close()

    if not body:
        log('解析失败: 未捕获到 /api/url/parse 响应')
        sys.exit(2)
    if body.get('status') != 200:
        log(f"解析失败: status={body.get('status')} message={body.get('message')}")
        sys.exit(3)

    data = body['data']
    video_url = data.get('video_url')
    if not video_url:
        log(f'响应无video_url,字段: {list(data.keys())}')
        sys.exit(4)

    meta = {k: data.get(k) for k in ('title', 'description', 'thumbnail')}
    with open(out + '.meta.json', 'w') as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    log(f"标题: {meta.get('title')}")
    log(f"直链域名: {video_url.split('/')[2]}")

    log('下载视频...')
    proxy = {'http': PROXY, 'https': PROXY} if PROXY else None
    opener = urllib.request.build_opener(urllib.request.ProxyHandler(proxy))
    req = urllib.request.Request(video_url, headers={
        'User-Agent': UA, 'Referer': 'https://www.tiktok.com/'})
    with opener.open(req, timeout=600) as r, open(out, 'wb') as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
    size = os.path.getsize(out)
    if size < 100_000:
        log(f'文件异常({size}B),直链可能过期,重跑解析')
        sys.exit(5)
    log(f'完成: {out} ({size/1048576:.1f}MB)')


if __name__ == '__main__':
    main()
