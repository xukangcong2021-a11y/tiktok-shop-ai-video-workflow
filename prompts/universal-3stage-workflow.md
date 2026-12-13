# TikTok Shop 通用三阶段自动化选品 × 爆款弹药库 × AI 批量出片工作流

> 使用方法：复制下方提示词发给任意主流 AI Agent（**Claude Code / OpenAI Codex / Cursor / DeepSeek Harness (`dsh`) / Antigravity / Gemini CLI / OpenCode / Windsurf / Cline / OpenClaw / WorkBuddy**），仅需把开头「任务参数区」中的 `{{...}}` 替换成你本次要跑的**目标站点、类目、客单价、语言与飞书表格 Token**，即可全自动执行。
> （注：不同 Agent 的 MCP 工具前缀略有差异，如 `dsh` 为 `mcp__sorftime__*` / `mcp__lark__*`，Agent 会按当前已挂载工具自动调用。）

---

## 任务参数区（每次运行前按需修改）

- **目标市场 / 站点代码**：`{{MARKET_NAME}}`（站点代码：`{{REGION_CODE}}`，如 `US` / `UK` / `ES` / `MX` / `DE` / `MY` / `TH` / `ID` / `VN` / `PH` / `JP`）
- **目标类目与优先细分款**：`{{CATEGORY_NAME}}`（优先细分：`{{PRIORITY_SUBCATEGORIES}}`）
- **货币与客单价带**：`{{CURRENCY}}{{PRICE_MIN}} – {{CURRENCY}}{{PRICE_MAX}}`
- **佣金门槛**：达人佣金率 `≥ {{COMM_RATE_MIN}}%`（单单预估佣金 `≥ {{CURRENCY}}{{EST_COMM_MIN}}`）
- **发货要求**：`{{SHIPPING_REQUIREMENT}}`（默认：本土仓发货）
- **内容竞争上限**：近 7 天销量起爆且全网关联带货视频 `< {{MAX_VIDEOS}}` 条（默认 `150` 条）
- **目标口播与字幕语言**：`{{TARGET_LANGUAGE}}`（本土化用词规范：`{{LOCALIZATION_RULES}}`）
- **本次选品数 × 提示词数**：`{{NUM_PRODUCTS}}` 款 × 每款 `3` 条视角（默认 `3` 品合计 `9` 条）
- **本地弹药库根目录**：macOS 默认 `~/Desktop/爆款弹药库/{{REGION_CODE}}{{CATEGORY_SHORT}}_<YYYYMMDD>/`（Windows 默认 `%USERPROFILE%\Desktop\爆款弹药库\{{REGION_CODE}}{{CATEGORY_SHORT}}_<YYYYMMDD>\`）
- **ego-browser 已登录 Profile 名称**：`{{EGO_PROFILE_NAME}}`（默认 `Default`，可在终端用 `ego-browser nodejs -e 'console.log(await profiles())'` 查看）
- **飞书多维表格 `app_token`（可选）**：`{{FEISHU_APP_TOKEN}}`（目标表：`{{FEISHU_TABLE_NAME}}`，如不启用可填 `关闭`）

---

## 目录结构规范

在本地弹药库根目录创建今日总目录：`{{REGION_CODE}}{{CATEGORY_SHORT}}_<YYYYMMDD>/`（`<YYYYMMDD>` 为执行当日日期），并在其下为选出的 `{{NUM_PRODUCTS}}` 款商品分别创建独立子目录 `01_<品1名称>/`、`02_<品2名称>/`、`03_<品3名称>/`。每个单品子目录下统一建立 4 个标准文件夹：

- `01_商品底图_垫图/`（高清白底图、侧面/细节实拍图，绑定为 `@Image1`、`@Image2`，**严禁含真人人脸**）
- `02_达人原片与关键帧/`（对标带货原片、时间轴关键帧拼图/单帧、目标语种离线转写文本）
- `03_对应提示词库/`（该款商品的 3 条 Clipcat 9 模块提示词 `.md` 与 `prompts_index.json`）
- `04_AI生成待审成片/`（从 TikTok 广告户后台 Symphony Creative Studio 渲染完成后自动下载保存的 `.mp4` 成片）

---

## 阶段 1：筛选今日 {{NUM_PRODUCTS}} 款新品 & 生成提示词库（省额度模式）

1. **多数据源联合检索（严格省额度）**：
   - 优先调用 **FastMoss CLI**（`fastmoss call --tool product_search` / `product_rank_top_selling` / `product_detail_info` / `product_video_list`）及 **Sorftime MCP**（在支持的站点 `US/GB/MY/PH/VN/TH/ID/JP` 调用 `tiktok_product_search`、`tiktok_product_request`、`tiktok_video_request`）检索目标站点与类目的热销/飙升榜；
   - 严格限制单次检索只拉取 Top 10–15 结果，禁止无限制翻页；
   - 若接口对特定站点或字段覆盖有限，配合已保存登录态的 `ego-browser` 或联网检索补齐商品详情与带货视频。
2. **选品硬标准与历史去重**：
   - 满足「任务参数区」中的发货地、客单价带、佣金门槛、近 7 天销量起爆及关联带货视频数上限；
   - 商品轮廓干净、主体清晰，不易在 AI 视频生成中变形或文字畸变；
   - 自动扫描历史弹药库根目录，跳过往期已选过的同款商品 ID，锁定今日最优新品。
3. **素材取证与 9 条提示词生成**：
   - 为每款商品保存 1～2 张高清无脸底图至 `01_商品底图_垫图/`（`prod_01_main.jpg`、`prod_02_detail.jpg`）；
   - 读取 `viral-video-pool` Skill，下载每款商品（或同款）在目标站点播放/出单最高的 Top 1～2 条带货视频至 `02_达人原片与关键帧/`，抽取带时间轴的关键帧拼图，并在 Python3 中调用离线语音模型（macOS 用 `mlx_whisper`，Windows 用 `faster-whisper`）转写原片口播；
   - 为每款商品生成 3 条不同钩子视角的提示词（**视角 A：痛点与体感 POV**；**视角 B：场景/穿搭效果对比**；**视角 C：限时性价比逼单**；存入各自 `03_对应提示词库/`）：
     * 每条均输出中文策划说明 + 适配 Seedance 2.0/2.5 的画面提示词（`15s / 4 shots / 9:16`）+ **地道目标市场母语口播台词与屏幕字幕**（严格遵循「本土化用词规范」）；
     * 完整包含 **Clipcat 9 大标签**：`[Style]`、`[Environment]`、`[Tone & Pacing]`、`[Camera]`、`[Lighting]`、`[Character]`、`[Shots]`、`[Background Sound]`、`[Transition / Editing]`；
     * 显式绑定 `@Image1`、`@Image2` 保持商品外观稳定，**严禁真人实拍人脸垫图**（统一用纯手部 POV 或局部无脸构图），并在每条 `[Shots]` 中明确标注留待剪辑替换的 **3 秒核心功能/细节真机实拍替换镜头**；
     * **防乱码约束**：明确要求包装盒/背景物品 100% 空白无字无 Logo，且画面不生成屏幕烧录字幕贴片（留待剪辑阶段按需加字）。

---

## 阶段 2：全自动批量出片（仅限 TikTok 广告户后台 Symphony Creative Studio）

1. **唯一指定出片入口（禁用外部第三方生片网站）**：
   - 必须直接进入本机已登录的 **TikTok 广告户后台 AI 视频生成页面：`https://ads.tiktok.com/creative/creativestudio/create`**（Symphony Creative Studio）完成出片。
2. **浏览器自动化执行流程**：
   - 读取 `ego-browser` Skill，使用已保存 TikTok 广告户登录态的 Profile（`{{EGO_PROFILE_NAME}}`）打开 `https://ads.tiktok.com/creative/creativestudio/create`；
   - 切换至 `Video` -> `Reference to video` 模式，选择支持 Credits 结算的高性价比模型（推荐 `Dreamina Seedance 2.0 Fast`，约 3–6 分钟出片），设置时长 `15s`、竖屏 `9:16`、`Generate audio: On`；
   - 依次上传各商品的 `01_商品底图_垫图/` 高清底图，填入对应视角提示词并明确口播与字幕语言为 `{{TARGET_LANGUAGE}}`；
   - 注意 Symphony 单账号并发上限（通常为 5 条并发渲染）：前 5 条提交后使用定时检查等待空位释放，再续交剩余任务；
   - 渲染完成后，自动将全部 `.mp4` 成片下载保存至对应子目录的 `04_AI生成待审成片/`（按 `P01_V01_视角A.mp4` ～ `P03_V03_视角C.mp4` 命名），并用 `ffprobe` 校验文件非空、时长与音视频轨完整。
3. **异常熔断与告警铁律（严禁死循环重试）**：
   - 任意环节遇到 **广告户登录态过期跳转登录页**、**安全滑块/图形验证码（CAPTCHA）**、**Credits 积分不足或接口报错**，**必须立即停止后续生片**，严禁死循环重试或绕过验证！
   - 若已配置飞书 MCP，立即发送告警通知汇报熔断原因、已完成数量（`X/9`）及本地弹药库路径，随后直接进入阶段 3 汇总已完成物料。

---

## 阶段 3：生成今日离线总览看板 & 同步飞书驾驶舱

1. **单页离线总览看板（`<今日总目录>/index.html`）**：
   - 参考 `product-intel-template` 深色商业看板规范，输出单文件自包含、零外部依赖的 `index.html`，汇总商品底图、对标关键帧、全部 Clipcat 9 模块提示词（附「一键复制提示词」按钮）以及 `04_AI生成待审成片/` 内嵌 `<video>` 预览与出片状态，并在默认浏览器自动打开。
2. **同步飞书多维表格与汇总通知（若已启用）**：
   - 将今日选品名称、预估单单佣金、全部视频编号、前 3 秒钩子摘要、关键帧路径及出片状态写入目标飞书多维表格（`app_token`: `{{FEISHU_APP_TOKEN}}`），若飞书用户态 Token 过期或无权限，则导出 `feishu_sync_payload.json` 至今日总目录并如实汇报给用户。

---

## 阶段 4：人工看片筛选 → 灵途 AI 批量定时发布（调用 `lingtu-ai-publish`）

1. 用户审看 `index.html` 成片后，直接指定可发布的视频与**目标商品 ID / 发布账号**，Agent 自动触发 `lingtu-ai-publish` Skill：
   - **本土文案**：按每条视频前 3 秒钩子生成 1:1 差异化目标语言带货文案并存档至 `03_对应提示词库/`；
   - **选号挂车**：通过 `ego-browser` 登录 `https://app.ailingtu.com/video-post`（`TikTok 带货视频`），勾选对应账号与商品（若不在橱窗则自动调用 `添加到橱窗 → 商品 ID`；遇商品接口报错立即停下核对历史有效 ID）；
   - **错峰与合规**：先查 `发布明细` 确保单账号每日总量 `≤ 6` 条，保留灵途内置**优先发布时间段**（`09:00–11:00`、`12:00–14:00`、`18:00–22:00`），逐行上传视频、填入对应文案并 **100% 勾选「标识 AI 生成」**，提交后在 `发布明细` 核验全部 `已排期`。

---

## 阶段 5：流量复盘 → 爆款二期扩产闭环

- 用户回传账号真实播放数据/截图后，Agent 识别高播放视频的钩子与场景基因（如白盒开箱平替、镜前膝下穿搭对比），修正瑕疵并扩产下一批 6 条差异化提示词与成片，无缝接回阶段 4 多账号分发。
