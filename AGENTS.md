# AGENTS.md — TikTok Shop 全站点自动化选品 × 弹药库 × AI 出片工作流

本文件遵循通用 `AGENTS.md` 规范，供 **Claude Code、OpenAI Codex CLI、Cursor、Windsurf、Trae、Cline、DeepSeek Harness (`dsh`)、Antigravity、Gemini CLI、OpenCode、OpenClaw、WorkBuddy** 等任意主流 Agent 自动加载。

## 核心工作流入口

- **通用三阶段主执行模板**：`prompts/universal-3stage-workflow.md`（支持任意 TikTok Shop 站点与类目）
- **多站点示例**：`prompts/examples/`（西班牙女鞋、美区家居、英区美妆）
- **内置核心 Skills**（位于本仓库 `skills/` 及用户全局 Skills 目录）：
  1. `skills/product-video-vault/SKILL.md` — 爆款弹药库标准流程、Clipcat 9 模块提示词规范
  2. `skills/viral-video-pool/SKILL.md` — 爆款原片下载、时间轴关键帧拼图、离线 Whisper 转写
  3. `skills/product-intel-template/SKILL.md` — 深色离线商业看板 HTML/CSS 视觉规范

## 执行铁律（所有 Agent 统一遵守）

1. **省额度与真实数据底线**：选品优先调用已登录的 `fastmoss` CLI 或 Sorftime MCP，严禁无限制翻页，严禁编造销量/价格/播放量。
2. **垫图与人脸合规**：`01_商品底图_垫图/` 严禁含真人实拍人脸；每条 Clipcat 9 模块提示词必须显式绑定 `@Image1` / `@Image2` 并在 `07s–10s` 标注 3 秒真机实拍替换位。
3. **唯一出片入口与异常熔断**：AI 出片仅限通过已登录本地 Profile 的 `ego-browser` 操作 TikTok 广告户后台 `https://ads.tiktok.com/creative/creativestudio/create`；遇登录过期、CAPTCHA 安全滑块、Credits 积分不足或接口异常必须**立即熔断停止**，严禁死循环重试或绕过验证。
4. **安全与脱敏**：严禁将任何 API Key、Token、Cookie 或大体积 `.mp4` 成片提交到 Git 仓库。
