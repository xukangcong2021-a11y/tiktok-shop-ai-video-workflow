# 深色商业看板 CSS 与 HTML 组件库

生成离线 HTML 报告时，直接内联以下 `<style>` 并复用对应 HTML 组件 class，确保视觉风格与三份对标模板完全一致。

## 1. 标准 `<head>` 与 CSS 样式

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{报告标题}}</title>
<style>
  :root{
    --bg:#0d1117; --panel:#161b22; --panel2:#1c2330; --line:#2d3644;
    --txt:#e6edf3; --sub:#9aa7b5; --acc:#ff5c4d; --acc2:#ffb02e; --ok:#3fb950; --blue:#58a6ff; --purple:#bc8cff;
  }
  *{box-sizing:border-box;margin:0;padding:0}
  body{background:var(--bg);color:var(--txt);font-family:"PingFang SC","Hiragino Sans GB","Microsoft YaHei",-apple-system,sans-serif;line-height:1.75;font-size:15px}
  .wrap{max-width:1180px;margin:0 auto;padding:28px 20px 80px}
  header.hero{background:linear-gradient(135deg,#0d2137 0%,#161b22 55%,#1a0f0d 100%);border:1px solid var(--line);border-radius:16px;padding:34px 34px 26px;margin-bottom:26px}
  .tag{display:inline-block;font-size:12px;letter-spacing:2px;color:var(--blue);border:1px solid var(--blue);padding:2px 10px;border-radius:20px;margin-bottom:14px}
  h1{font-size:27px;line-height:1.35;margin-bottom:10px}
  .meta{color:var(--sub);font-size:13px}
  .meta b{color:var(--txt)}
  h2{font-size:21px;margin:42px 0 16px;padding-left:12px;border-left:4px solid var(--blue)}
  h3{font-size:17px;margin:26px 0 10px;color:var(--acc2)}
  h4{font-size:15px;margin:18px 0 8px;color:var(--blue)}
  p{margin:8px 0}
  .card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin:14px 0}
  .grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
  .grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:18px 0}
  @media(max-width:900px){.grid2,.grid3{grid-template-columns:1fr}}
  .kpi{background:var(--panel2);border:1px solid var(--line);border-radius:12px;padding:14px 16px;text-align:center}
  .kpi .n{font-size:26px;font-weight:700;color:var(--acc2)}
  .kpi .l{font-size:12px;color:var(--sub)}
  table{width:100%;border-collapse:collapse;margin:14px 0;font-size:13.5px}
  th{background:var(--panel2);color:var(--acc2);text-align:left;padding:9px 10px;border:1px solid var(--line);font-weight:600;white-space:nowrap}
  td{padding:8px 10px;border:1px solid var(--line);vertical-align:top}
  tr:nth-child(even) td{background:rgba(255,255,255,.02)}
  .num{text-align:right;font-variant-numeric:tabular-nums}
  .hl{color:var(--acc);font-weight:700}
  .hl2{color:var(--ok);font-weight:700}
  .hlb{color:var(--blue);font-weight:700}
  .sub2{color:var(--sub);font-size:12px;line-height:1.5}
  .mini{width:52px;height:52px;object-fit:cover;border-radius:8px;background:#fff;vertical-align:middle;margin-right:8px;display:inline-block}
  code{background:#22303f;padding:1px 7px;border-radius:5px;font-size:13px;color:var(--acc2);word-break:break-all}
  a{color:var(--blue);text-decoration:none}
  a:hover{text-decoration:underline}
  .quote{border-left:3px solid var(--purple);background:rgba(188,140,255,.06);padding:10px 14px;border-radius:0 8px 8px 0;margin:12px 0;color:#d8c8f5}
  .warn{background:rgba(255,92,77,.08);border:1px solid rgba(255,92,77,.35);border-radius:10px;padding:14px 18px;margin:14px 0}
  .okbox{background:rgba(63,185,80,.07);border:1px solid rgba(63,185,80,.35);border-radius:10px;padding:14px 18px;margin:14px 0}
  .verdict{background:rgba(255,176,46,.07);border:1px solid rgba(255,176,46,.3);border-radius:10px;padding:12px 16px;margin:16px 0;font-size:14px}
  .pill{display:inline-block;background:var(--panel2);border:1px solid var(--line);border-radius:6px;padding:1px 8px;font-size:12.5px;margin:2px 3px 2px 0;color:var(--sub)}
  .toc{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 22px;columns:2;column-gap:30px;font-size:13.5px}
  .toc a{display:block;padding:3px 0;color:var(--txt)}
  .toc a:hover{color:var(--acc2)}
  @media(max-width:700px){.toc{columns:1}}
  /* 柱状标尺 */
  .bar-row{display:grid;grid-template-columns:120px 1fr 80px;align-items:center;gap:10px;margin:6px 0;font-size:13px;color:var(--sub)}
  .bar-track{background:var(--panel2);border-radius:5px;height:20px;overflow:hidden;border:1px solid var(--line)}
  .bar-fill{height:100%;border-radius:4px;background:linear-gradient(90deg,#1f6feb,#58a6ff);display:flex;align-items:center;justify-content:flex-end;padding-right:6px;font-size:11.5px;color:#0d1117;font-weight:700;min-width:2px}
  .bar-fill.red{background:linear-gradient(90deg,#8b2f26,#ff5c4d)}
  .bar-fill.gold{background:linear-gradient(90deg,#9a6a0a,#ffb02e)}
  /* 逐款判读卡片 */
  .pcard{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:22px;margin:26px 0}
  .phead{display:flex;gap:18px;border-left:5px solid;padding-left:18px;flex-wrap:wrap}
  .prank{width:34px;height:34px;border-radius:50%;color:#0d1117;font-weight:800;display:flex;align-items:center;justify-content:center;font-size:17px;flex-shrink:0}
  .pimg{width:200px;height:200px;object-fit:contain;background:#fff;border-radius:12px;flex-shrink:0}
  .pinfo{flex:1;min-width:300px}
  .ptag{display:inline-block;font-size:12px;border:1px solid;border-radius:20px;padding:1px 10px;margin-bottom:6px}
  .pinfo h2{margin:0 0 8px;font-size:20px;border:none;padding:0}
  .kv{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:14px;margin:4px 0}
  .kv span{background:var(--panel2);border:1px solid var(--line);border-radius:8px;padding:2px 10px}
  .chart-title{font-size:14px;font-weight:700;margin:18px 0 10px;color:var(--txt)}
  .vgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
  @media(max-width:900px){.vgrid{grid-template-columns:repeat(2,1fr)}}
  .vcard{background:var(--panel2);border:1px solid var(--line);border-radius:10px;overflow:hidden}
  .vcard img{width:100%;aspect-ratio:16/10;object-fit:cover;display:block}
  .vmeta{padding:8px 10px;font-size:12px;line-height:1.55}
  .vnum{color:var(--acc2);font-weight:700}
  .vauth{color:var(--sub)}
  .vtitle{color:#d8c8f5;font-style:italic;margin-top:2px}
  .novideo{background:var(--panel2);border:1px dashed var(--line);border-radius:10px;padding:14px 16px;font-size:13.5px;color:var(--sub)}
  /* 时间线 */
  .timeline{position:relative;padding-left:26px;border-left:2px solid var(--line);margin:18px 0}
  .tl{position:relative;margin-bottom:16px}
  .tl::before{content:"";position:absolute;left:-33px;top:6px;width:12px;height:12px;border-radius:50%;background:var(--acc);border:2px solid var(--bg)}
  .tl .t{color:var(--acc2);font-size:13px;font-weight:600}
  .sec-note{font-size:12.5px;color:var(--sub);margin:-8px 0 12px}
  .footer{color:var(--sub);font-size:12.5px;border-top:1px solid var(--line);margin-top:46px;padding-top:16px}
</style>
</head>
```

## 2. 核心组件使用约定
- **颜色语义**：`--acc` (`#ff5c4d`) 用于风险/差评/下跌/红线；`--ok` (`#3fb950`) 用于高销量/高毛利/机会结论；`--acc2` (`#ffb02e`) 用于 KPI 数字、表头高亮与判读框；`--blue` (`#58a6ff`) 用于模块主标题与链接；`--purple` (`#bc8cff`) 用于 `.quote` 关键判断引用。
- **缺图处理**：没有本地真实截图时，`.phead` 内省略 `<img class="pimg">` 或用纯文字/符号标识；视频区用 `.novideo` 说明未索引或待补拍，**不保留失效本地路径**。
