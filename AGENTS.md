# AGENTS.md — TikTok Shop 全站点自动化选品 × 弹药库 × AI 出片工作流

本文件遵循通用 `AGENTS.md` 规范，供 **Claude Code、OpenAI Codex CLI、Cursor、Windsurf、Trae、Cline、DeepSeek Harness (`dsh`)、Antigravity、Gemini CLI、OpenCode、OpenClaw、WorkBuddy** 等任意主流 Agent 自动加载。

## 核心工作流入口

- **通用三阶段主执行模板**：`prompts/universal-3stage-workflow.md`（支持任意 TikTok Shop 站点与类目）
- **多站点示例**：`prompts/examples/`（西班牙女鞋、美区家居、英区美妆）
- **内置核心 Skills**（位于本仓库 `skills/` 及用户全局 Skills 目录）：
  1. `skills/product-video-vault/SKILL.md` — 爆款弹药库标准流程、Clipcat 9 模块提示词规范
  2. `skills/viral-video-pool/SKILL.md` — 爆款原片下载、时间轴关键帧拼图、离线 Whisper 转写
  3. `skills/product-intel-template/SKILL.md` — 深色离线商业看板 HTML/CSS 视觉规范
  4. `skills/lingtu-ai-publish/SKILL.md` — 灵途 AI 批量定时发布、多账号选品加窗与 AI 标识合规规范

## 执行铁律（所有 Agent 统一遵守）

1. **省额度与真实数据底线**：选品优先调用已登录的 `fastmoss` CLI 或 Sorftime MCP，严禁无限制翻页，严禁编造销量/价格/播放量。
2. **垫图、人脸与防乱码合规**：`01_商品底图_垫图/` 严禁含真人实拍人脸；每条 Clipcat 9 模块提示词必须显式绑定 `@Image1` / `@Image2` 并在 `07s–10s` 标注 3 秒真机实拍替换位；强制约束所有包装盒/背景空白无字、画面不生成屏幕烧录字幕，规避 AI 字符畸变。
3. **唯一出片入口与异常熔断**：AI 出片仅限通过已登录本地 Profile 的 `ego-browser` 操作 TikTok 广告户后台 `https://ads.tiktok.com/creative/creativestudio/create`；遇登录过期、CAPTCHA 安全滑块、Credits 积分不足或接口异常必须**立即熔断停止**，严禁死循环重试或绕过验证。
4. **安全与脱敏**：严禁将任何 API Key、Token、Cookie、手机号、密码或大体积 `.mp4` 成片提交到 Git 仓库。
5. **灵途 AI 批量发布铁律**：通过 `ego-browser` 操作 `https://app.ailingtu.com/video-post` 发布时，必须先查 `发布明细` 确保**单账号每日总计 ≤ 6 条**（含已有排期）、启用灵途**优先发布时间段**错峰排期、**100% 勾选「标识 AI 生成」**、并回到 `发布明细` 核验全部 `已排期` 落盘；遇未登录、验证码或商品加窗失败立即熔断停止。

## TikTok 跨境电商协作规范 V2.0

以下规则与原有执行铁律同时生效。发生冲突时执行更严格的合规要求。

### 双引擎分工与交接

- **Gemini（Antigravity / Gemini CLI）** 分阶段调度 FastMoss / Sorftime，整理来源、商品底图、原片关键帧和转写。提交商品 ID、站点、抓取时间、币种及证据后，等待 Codex 核算。通过选品复核后再创作西班牙本土西语（es-ES）或美式英语（en-US）口播、独立字幕及 Clipcat 9 模块提示词。前 3 秒直击痛点，卖点、价格与优惠必须有依据。
- **Codex（GPT）** 负责 Python / Shell 脚本重构、异常处理、断点续跑、百分制选品核算、保守 / 基准 / 乐观三种情景利润推演及底层合规与风控审查。按站点、商品 ID、批次和阶段记录状态与产物路径。恢复时先核验产物及远端任务状态，禁止重复扣费或发布。熔断原因解除后才可续跑。
- 优先本土发货、高佣金、关联视频少于 150 条且具备强视觉反差或冬季居家刚需的商品。核对站点配置，列出评分权重、分项得分及证据，满分合计 100。缺少权重或关键数据时标记待核实，不编造总分或利润。达人按净佣金核算，商家按净销售收入核算，扣除各自承担且尚未扣除的成本。
- Gemini 交付创意后，由 Codex 核验 09 清单。未通过或待核实不得发布，记录问题及返工责任人。

### 共同红线

1. 垫图、生成镜头、实拍和成片逐帧排查真人人脸，包括镜面、玻璃、屏幕及金属反射。对标原片仅供分析，含脸画面不得直接复用。
2. 包装盒所有可见面及背景物品保持空白，无文字、乱码、Logo 或水印。字幕单独交付，生成画面不烧录字幕。
3. 每条视频固定预留 07s–10s 完整连续 3 秒真机实拍替换位，禁止拆分、转场侵占或变速缩短。发布前核验实拍已替换。
4. 敏感 Key 仅允许从本机根目录 `.env` 注入进程环境变量。先复制 `.env.example`（已有 `.env` 时不得覆盖），由启动器加载。禁止把真实值写入代码、配置模板、提示词、日志、交付物或提交记录。其他文档提到的凭证占位符也遵守本条。

### 单品研究交付

沿用现有 storage 配置和已选单品目录。批次模式为 `爆款弹药库/<站点及类目_日期>/<序号_商品名>/`，旧版为 `爆款视频弹药库/<市场_产品名>/`。两种模式均不迁移、不重复建库。
保留 `01_商品底图_垫图/`、`02_达人原片与关键帧/`、`03_对应提示词库/`、`04_AI生成待审成片/` 等原路径及索引。将 `templates/product_research/` 内 01–09 九份 Markdown 按原名仅补缺到单品根目录。已有文件先读取再增量更新。研究文档用相对路径引用素材，提示词正文与 prompts_index.json 仍由原流程维护。

- Gemini 维护 01、02、05–08，Codex 维护 03、04、09。
- 从 `01_product_research.md` 到 `09_compliance_check.md` 均须标明证据或待核实项。模板不代表已完成审核。
