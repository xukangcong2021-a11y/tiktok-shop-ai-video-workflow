'use strict';

const pool = window.POOL;
const materials = window.MATERIALS || [];
const $ = id => document.getElementById(id);
const cards = $('cards');
const platform = $('platform');
const kind = $('kind');
const query = $('query');
const pageSize = 5;
const platformNames = {
  tiktok: 'TikTok', douyin: '抖音', youtube: 'YouTube', facebook: 'Facebook',
  instagram: 'Instagram', kuaishou: '快手', bilibili: '哔哩哔哩', local: '本地视频', other: '其他平台',
};
const kindNames = {reference: '对标视频', product: '本品素材'};
const stateNames = {full: '爆款素材拆解', partial: '局部拆解', pending: '待拆解', stale: '待更新拆解'};
let page = 0;
let selected = null;
let toastTimer;

function node(tag, className, text) {
  const item = document.createElement(tag);
  if (className) item.className = className;
  if (text != null) item.textContent = String(text);
  return item;
}

function button(className, text, click) {
  const item = node('button', className, text);
  item.type = 'button';
  item.addEventListener('click', click);
  return item;
}

function link(href, text) {
  try {
    const url = new URL(href);
    if (!['http:', 'https:'].includes(url.protocol)) return text;
    const a = node('a', '', text);
    a.href = url.href;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';
    return a;
  } catch {
    return text;
  }
}

function verifiedAsset(value) {
  return /^media\/[a-f0-9]{16}\/[a-z0-9.-]+$/.test(value) ? value : '';
}

const platformLabel = name => Object.hasOwn(platformNames, name) ? platformNames[name] : name;
const known = value => value != null && value !== '';
function displayCount(value) {
  if (!known(value)) return '—';
  if (typeof value === 'number' || /^\d+$/.test(value)) return Number(value).toLocaleString('en-US');
  return String(value);
}
const dateLabel = value => typeof value === 'string' ? value.replace('T', ' ').replace(/Z$/, ' UTC') : value;
const seconds = value => `${Number(value.toFixed(3))}s`;

function rankCount(value) {
  if (!known(value)) return -1;
  const match = String(value).trim().replace(/[,，\s]/g, '').match(/^(\d+(?:\.\d+)?)\s*([KMB千万亿]?)\+?$/i);
  if (!match) return -1;
  const units = {K: 1e3, M: 1e6, B: 1e9, 千: 1e3, 万: 1e4, 亿: 1e8};
  return Number(match[1]) * (units[match[2].toUpperCase()] || 1);
}

function addField(list, label, value, className = 'info-row', fallback = '—') {
  const row = node('div', className);
  const content = node('dd');
  content.append(known(value) ? value : node('span', 'info-empty', fallback));
  row.append(node('dt', '', label), content);
  list.append(row);
}

function options(select, all, entries) {
  select.append(new Option(all, ''), ...entries.map(([key, label]) => new Option(label, key)));
}

function matches() {
  const words = query.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
  return materials.filter(item => {
    if ((platform.value && item.platform !== platform.value) || (kind.value && item.kind !== kind.value)) return false;
    const tags = (item.analysis.shots || []).flatMap(shot => [shot.primaryTag, ...shot.tags]);
    const text = [item.title, item.author, item.relation, ...tags].join(' ').toLowerCase();
    return words.every(word => text.includes(word));
  }).sort((a, b) => rankCount(b.plays) - rankCount(a.plays) || rankCount(b.likes) - rankCount(a.likes));
}

function notify(text) {
  const toast = $('toast');
  toast.hidden = false;
  toast.textContent = text;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toast.hidden = true; }, 1800);
}

async function copy(text) {
  if (navigator.clipboard) {
    try {
      await navigator.clipboard.writeText(text);
      notify('已复制');
      return;
    } catch {}
  }
  const previouslyFocused = document.activeElement;
  const input = node('textarea');
  input.style.cssText = 'position:fixed;left:-10000px;top:0';
  input.value = text;
  document.body.append(input);
  input.select();
  const copied = document.execCommand('copy');
  input.remove();
  previouslyFocused?.focus();
  notify(copied ? '已复制' : '请选中文字后复制');
}

function phone(item) {
  const host = node('div', 'phone-host');
  const shell = node('div', 'iphone-shell');
  const screen = node('div', 'iphone-screen');
  host.append(shell);
  shell.append(screen);
  const movie = verifiedAsset(item.video);
  const poster = verifiedAsset(item.poster);
  const message = node('p', 'preview-message', item.accessNote || '当前没有可播放的预览');
  if (!movie) {
    if (poster) {
      const img = node('img');
      img.src = poster;
      img.alt = '';
      screen.append(img);
    }
    screen.append(message);
    return {host, video: null};
  }
  const video = node('video');
  video.controls = true;
  video.playsInline = true;
  video.preload = 'metadata';
  video.setAttribute('aria-label', '视频预览');
  if (poster) video.poster = poster;
  video.addEventListener('error', () => { message.textContent = '预览文件无法播放'; screen.append(message); });
  video.src = movie;
  screen.append(video);
  return {host, video};
}

function metadata(item) {
  const data = node('details', 'material-meta');
  data.append(node('summary', '', '来源与数据'));
  const list = node('dl', 'video-info');
  addField(list, '原视频', item.url && link(item.url, `${platformLabel(item.platform)} 原视频 ↗`));
  addField(list, '博主', item.authorUrl ? link(item.authorUrl, item.author || '博主主页 ↗') : item.author);
  addField(list, '粉丝量', displayCount(item.followers));
  addField(list, '博主签名', item.bio);
  addField(list, '发布文案', item.title);
  addField(list, '商品入口', item.cart || (item.platform === 'tiktok' ? '待核实' : ''));
  if (item.cartEvidence) addField(list, '入口证据', item.cartEvidence);
  for (const [field, title] of Object.entries({plays: '播放量', likes: '点赞', saves: '收藏', comments: '评论', shares: '转发'})) {
    addField(list, title, displayCount(item[field]));
  }
  addField(list, '发布日期', dateLabel(item.published));
  addField(list, '采集日期', dateLabel(item.captured));
  if (item.metadataSource) addField(list, '数据来源', item.metadataSource);
  if (item.selectionReason) addField(list, '入池依据', item.selectionReason);
  data.append(list);
  return data;
}

function makeCard(item, focused) {
  const card = node('article', 'card');
  card.dataset.id = item.id;
  const {host, video} = phone(item);
  const info = node('div', 'card-info');
  const head = node('div', 'card-heading');
  const caption = [kindNames[item.kind], platformLabel(item.platform), item.relation].filter(Boolean).join(' · ');
  head.append(node('span', 'card-caption', caption), node('h2', 'card-title', item.title));
  const metrics = node('div', 'metrics');
  if (item.author) metrics.append(node('span', '', item.author));
  for (const [label, value] of [['播放', item.plays], ['点赞', item.likes]]) {
    if (!known(value)) continue;
    const metric = node('span', '', `${label} `);
    metric.append(node('strong', '', displayCount(value)));
    metrics.append(metric);
  }
  const status = item.analysis.status;
  const open = button('material-breakdown-link', focused ? '收起素材拆解 ↑' : `${stateNames[status]} ↗`, () => {
    if (focused) closeBreakdown();
    else openBreakdown(item.id);
  });
  open.dataset.state = status;
  open.setAttribute('aria-expanded', String(focused));
  if (focused) open.setAttribute('aria-controls', 'breakdown-pane');
  info.append(head);
  if (metrics.childElementCount) info.append(metrics);
  info.append(open, metadata(item));
  card.append(host, info);
  return {card, video};
}

function seek(video, at) {
  if (!video) return;
  const position = () => { video.currentTime = Number.isFinite(video.duration) ? Math.min(at, video.duration) : at; };
  if (video.readyState) position();
  else video.addEventListener('loadedmetadata', position, {once: true});
  video.play().catch(() => {});
}

function shotCard(shot, index, video) {
  const card = node('article', 'shot');
  const visual = node('div', 'shot-visual');
  const media = button('shot-media', '', () => seek(video, shot.start));
  media.disabled = !video;
  media.setAttribute('aria-label', `从 ${seconds(shot.start)} 播放镜头 ${index + 1}`);
  const still = verifiedAsset(shot.frame);
  if (still) {
    const img = node('img');
    img.src = still;
    img.alt = `镜头 ${index + 1} 关键帧`;
    img.loading = 'lazy';
    media.append(img);
  } else {
    media.textContent = video ? '播放镜头' : '暂无关键帧';
  }
  visual.append(media, node('div', 'shot-caption', `镜头 ${index + 1} · ${seconds(shot.start)}–${seconds(shot.end)}`));
  const body = node('div', 'shot-body');
  const top = node('div', 'shot-top');
  const tags = node('div', 'shot-tags');
  tags.append(...shot.tags.map(tag => node('span', 'shot-tag', tag)));
  top.append(tags, node('span', 'shot-primary-tag', shot.primaryTag));
  const list = node('dl');
  for (const [field, label] of Object.entries({camera: '景别', visual: '画面', voiceover: '口播', sound: '现场声', music: '配乐', text: '字幕', purpose: '镜头作用'})) {
    addField(list, label, shot[field], 'summary-line', '未核实');
  }
  body.append(top, list);
  card.append(visual, body);
  return card;
}

function transcripts(values) {
  const group = node('div', 'copy-boxes');
  const fields = {voiceOriginal: '口播原文', voiceChinese: '口播中文', screenOriginal: '可见字幕原文', screenChinese: '可见字幕中文'};
  for (const [field, label] of Object.entries(fields)) {
    if (!values[field]) continue;
    const box = node('section', 'copy-box');
    const head = node('div', 'copy-box-head');
    head.append(node('strong', '', label), button('quiet-button', '复制', () => copy(values[field])));
    box.append(head, node('p', 'copy-content', values[field]));
    group.append(box);
  }
  return group;
}

function breakdown(item, video) {
  const pane = node('section', 'breakdown-pane');
  pane.id = 'breakdown-pane';
  pane.tabIndex = -1;
  pane.setAttribute('aria-labelledby', 'breakdown-title');
  const header = node('header', 'breakdown-head');
  const title = node('h2', '', stateNames[item.analysis.status]);
  title.id = 'breakdown-title';
  header.append(title, button('quiet-button', '返回列表', closeBreakdown));
  pane.append(header);
  const analysis = item.analysis;
  if (!analysis.shots) {
    const message = analysis.status === 'stale' ? '视频文件有变动，需重新核对拆解证据。'
      : item.accessNote ? `${item.accessNote}。取得视频画面后可补充拆解。` : '视频可播放，逐镜头拆解待补充。';
    pane.append(node('p', 'analysis-note', message));
    if (item.url) pane.append(link(item.url, '查看原视频 ↗'));
    return {pane, shots: []};
  }
  const summary = node('dl', 'analysis-summary');
  const fields = {hook: '开头钩子', structure: '结构节奏', productProof: '卖点证据', adaptation: '产品复拍'};
  for (const [field, label] of Object.entries(fields)) addField(summary, label, analysis.summary[field], 'summary-line');
  pane.append(summary, node('p', 'analysis-note', `依据 · ${analysis.evidence.join('、')}`));
  if (analysis.limits.length) pane.append(node('p', 'analysis-note', `核实范围 · ${analysis.limits.join('；')}`));
  const group = node('div', 'shot-list');
  const shots = analysis.shots.map((shot, index) => shotCard(shot, index, video));
  group.append(...shots);
  pane.append(group);
  const copies = transcripts(analysis.transcript);
  if (copies.childElementCount) pane.append(copies);
  const highlight = () => {
    const time = video?.currentTime ?? 0;
    const active = analysis.shots.findIndex(shot => shot.start <= time && time < shot.end);
    shots.forEach((shot, index) => shot.setAttribute('aria-current', String(index === active)));
  };
  video?.addEventListener('timeupdate', highlight);
  video?.addEventListener('seeking', highlight);
  highlight();
  return {pane, shots};
}

function openBreakdown(id, at) {
  selected = id;
  const rendered = render();
  if (!rendered) return;
  rendered.pane.focus({preventScroll: true});
  if (at !== undefined) {
    seek(rendered.video, at);
    const item = materials.find(value => value.id === id);
    const index = item.analysis.shots.findIndex(shot => shot.start <= at && at < shot.end);
    rendered.shots[index]?.scrollIntoView({block: 'nearest'});
  }
}

function closeBreakdown() {
  const previousId = selected;
  selected = null;
  render();
  const previous = cards.querySelector(`[data-id="${previousId}"] .material-breakdown-link`);
  (previous || query).focus({preventScroll: true});
}

function render() {
  const result = matches();
  const pages = Math.max(1, Math.ceil(result.length / pageSize));
  page = Math.min(page, pages - 1);
  const active = materials.find(item => item.id === selected);
  cards.classList.toggle('is-focused', Boolean(active));
  cards.querySelectorAll('video').forEach(video => video.pause());
  cards.replaceChildren();
  $('prev').disabled = Boolean(active) || page === 0;
  $('next').disabled = Boolean(active) || page === pages - 1;
  $('page-indicator').textContent = active ? '拆解视图' : `第 ${page + 1} / ${pages} 页`;
  if (active) {
    $('range').textContent = '查看所选视频';
    const {card, video} = makeCard(active, true);
    const {pane, shots} = breakdown(active, video);
    cards.append(card, pane);
    return {video, pane, shots};
  }
  if (result.length === 0) {
    $('range').textContent = '0 条素材';
    cards.append(node('p', 'empty', materials.length ? '没有符合筛选条件的视频。' : '素材池暂无视频。'));
    return;
  }
  const first = page * pageSize;
  const items = result.slice(first, first + pageSize);
  $('range').textContent = `第 ${first + 1}–${first + items.length} 条，共 ${result.length} 条`;
  cards.append(...items.map(item => makeCard(item, false).card));
}

function initialize() {
  if (!pool) {
    cards.append(node('p', 'empty', '无法读取 data.js，请保持报告目录完整。'));
    return;
  }
  const product = pool.product;
  document.title = `${product.name} · 爆款素材池`;
  $('product').textContent = product.name;
  const details = [product.sku, product.market].filter(Boolean);
  if (product.url) details.push(link(product.url, '商品页 ↗'));
  if (details.length) {
    details.forEach((detail, index) => $('product-meta').append(index ? ' · ' : '', detail));
    $('product-meta').hidden = false;
  }
  const full = materials.filter(item => item.analysis.status === 'full').length;
  const partial = materials.filter(item => item.analysis.status === 'partial').length;
  $('coverage').textContent = [`${materials.length} 条素材`, `${full} 条全片拆解`, partial && `${partial} 条局部拆解`,
    materials.length - full - partial > 0 && `${materials.length - full - partial} 条待拆解`].filter(Boolean).join(' · ');
  options(kind, '全部素材', [...new Set(materials.map(item => item.kind))].map(value => [value, kindNames[value]]));
  options(platform, '全部平台', [...new Set(materials.map(item => item.platform))].map(value => [value, platformLabel(value)]));
  if (pool.patterns.length) {
    $('patterns').hidden = false;
    for (const item of pool.patterns) {
      const pattern = node('article', 'pattern');
      const links = node('div', 'evidence-links');
      links.append(...item.evidence.map(ref => button('link-button', `${ref.label} · ${seconds(ref.at)} ↗`, () => openBreakdown(ref.id, ref.at))));
      const transfer = node('p');
      transfer.append(node('strong', '', '本品拍法　'), item.transfer);
      pattern.append(node('h2', '', item.name), node('p', '', item.finding), transfer, links);
      $('pattern-list').append(pattern);
    }
  }
  function reset() { page = 0; selected = null; render(); }
  query.addEventListener('input', reset);
  kind.addEventListener('change', reset);
  platform.addEventListener('change', reset);
  $('prev').addEventListener('click', () => { page--; render(); });
  $('next').addEventListener('click', () => { page++; render(); });
  cards.addEventListener('play', event => {
    cards.querySelectorAll('video').forEach(video => { if (video !== event.target) video.pause(); });
  }, true);
  render();
}

initialize();
