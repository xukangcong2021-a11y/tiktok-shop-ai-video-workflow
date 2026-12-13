# TikTok Shop 全站点自动化选品 × 爆款弹药库 × AI 出片 × 灵途 AI 矩阵发布工作流

> 面向跨境电商团队的 **全主流 AI Agent 通用工作流**（FastMoss / Sorftime + `viral-video-pool` + TikTok Symphony Creative Studio + 飞书多维表格 + **灵途 AI 批量定时发布**）。  
> **不限站点、不限类目、不限 Agent 框架、支持 macOS & Windows 多账号矩阵运营**：一套仓库同时适配 **Claude Code、OpenAI Codex CLI、Cursor、DeepSeek Harness (`dsh`)、Antigravity、Gemini CLI、OpenCode、Windsurf、Trae、Cline / Roo Code、OpenClaw、WorkBuddy**。

---

## 工作流全景架构

```mermaid
flowchart LR
    A["阶段 1：省额度选品与取证<br/>FastMoss CLI + Sorftime MCP<br/>自动扫描历史目录去重"] --> B["阶段 2：素材池与离线转写<br/>viral-video-pool + yt-dlp<br/>ffmpeg 关键帧 + Whisper"]
    B --> C["Clipcat 9 模块提示词库<br/>@Image1/@Image2 无脸锁定<br/>空白无字盒 · 3s实拍替换位"]
    C --> D["阶段 3：Symphony 批量出片<br/>ego-browser 登录态<br/>Dreamina Seedance 2.0 Fast<br/>ffprobe 质检 + 离线看板 + 飞书"]
    D --> E["阶段 4：灵途 AI 定时错峰发布<br/>1:1 本土文案 · 选号/自动加窗<br/>优先时段(≤6条/天) · AI标识"]
    E --> F["阶段 5：流量复盘与爆款加投<br/>放大高播基因扩产下批 6 条"]
    F --> D
```

---

## 主流 AI Agent 全兼容配置对照表

本仓库根目录已内置 [`AGENTS.md`](AGENTS.md)、[`CLAUDE.md`](CLAUDE.md) 与 [`.cursor/rules/tiktok-workflow.mdc`](.cursor/rules/tiktok-workflow.mdc)，**打开仓库即可被主流 Agent 自动识别**；运行一键脚本（默认 `auto` 模式）会自动检测本机已装的所有 Agent 并同步 Skills：

| 主流 Agent | Skills 全局目录（脚本自动部署） | MCP 配置文件位置 | 对应配置模板 |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `~/.claude/skills/` | `~/.claude.json` 或 `claude mcp add` | [`config/mcp_config.example.json`](config/mcp_config.example.json) |
| **OpenAI Codex CLI** | `~/.codex/skills/` + `~/.agents/skills/` | `~/.codex/config.toml` | [`config/codex_config.example.toml`](config/codex_config.example.toml) |
| **Cursor** | `~/.cursor/skills/` + `.cursor/rules/` | `~/.cursor/mcp.json` | [`config/mcp_config.example.json`](config/mcp_config.example.json) |
| **DeepSeek Harness (`dsh`)** | `~/.dsh/skills/` + `~/.agents/skills/` | `~/.dsh/cordis.patch.yml` | [`config/dsh_cordis.patch.example.yml`](config/dsh_cordis.patch.example.yml) |
| **Antigravity (`agy`)** | `~/.gemini/config/skills/` | `~/.gemini/antigravity/mcp_config.json` | [`config/mcp_config.example.json`](config/mcp_config.example.json) |
| **Gemini CLI** | `~/.gemini/skills/` | `~/.gemini/settings.json` | [`config/mcp_config.example.json`](config/mcp_config.example.json) |
| **OpenCode** | `~/.config/opencode/skills/` + `~/.agents/skills/` | `~/.config/opencode/opencode.json` | [`config/opencode.example.json`](config/opencode.example.json) |
| **Windsurf / Trae / Cline** | `~/.codeium/windsurf/skills/` + `~/.agents/skills/` | `~/.codeium/windsurf/mcp_config.json`（或 IDE MCP 设置） | [`config/mcp_config.example.json`](config/mcp_config.example.json) |
| **OpenClaw** | `~/.openclaw/skills/` + `~/.agents/skills/` | OpenClaw MCP 配置 | [`config/mcp_config.example.json`](config/mcp_config.example.json) |
| **WorkBuddy / CodeBuddy** | `~/.codebuddy/skills/` + `~/.agents/skills/` | CodeBuddy MCP 配置 | [`config/mcp_config.example.json`](config/mcp_config.example.json) |

---

## 仓库目录结构

```text
tiktok-shop-ai-video-workflow/
├── README.md                              # 本配置与使用指南
├── AGENTS.md                              # 通用 Agent 自动加载指令（Codex/dsh/OpenCode/Cursor 等）
├── CLAUDE.md                              # Claude Code 自动加载入口
├── .cursor/rules/tiktok-workflow.mdc      # Cursor 自动加载规则
├── config/
│   ├── workflow.example.json              # 通用任务参数模板（站点/类目/价格/佣金/语言/飞书）
│   ├── mcp_config.example.json            # 标准 JSON MCP 模板（Claude/Cursor/Windsurf/Antigravity 等）
│   ├── dsh_cordis.patch.example.yml       # DeepSeek Harness (dsh) YAML MCP 模板
│   ├── codex_config.example.toml          # OpenAI Codex CLI TOML MCP 模板
│   └── opencode.example.json              # OpenCode JSON MCP 模板
├── prompts/
│   ├── universal-3stage-workflow.md       # ⭐ 通用三阶段执行 Prompt 主模板
│   └── examples/                          # 多站点/多类目开箱示例
│       ├── es-women-shoes.md              # 西班牙站 (ES) · 女鞋
│       ├── us-home-gadgets.md             # 美国站 (US) · 家居收纳/小家电
│       └── uk-beauty-skincare.md          # 英国站 (UK) · 美妆护肤
├── skills/                                # 核心 Skills 源码（纯 Markdown + Python，跨 Agent 通用）
│   ├── lingtu-ai-publish/                 # 灵途 AI 批量定时发布、多账号选品加窗与 AI 标识规范
│   ├── product-video-vault/               # 爆款弹药库与 Clipcat 9 模块规范
│   ├── product-intel-template/            # 深色商业看板样式与组件规范
│   └── viral-video-pool/                  # 爆款原片下载、关键帧拼图与转写工具
└── scripts/
    ├── install_mac.sh                     # macOS 自动识别并部署所有主流 Agent
    ├── install_win.ps1                    # Windows PowerShell 自动识别并部署所有主流 Agent
    └── doctor.py                          # 跨平台依赖与多 Agent 环境自检脚本
```

---

## 伙伴 5 分钟快速上手（macOS / Windows 通用）

### 第 1 步：克隆仓库并一键自动部署

**macOS：**
```bash
git clone https://github.com/xukangcong2021-a11y/tiktok-shop-ai-video-workflow.git
cd tiktok-shop-ai-video-workflow
chmod +x scripts/install_mac.sh
./scripts/install_mac.sh          # 默认 auto 自动识别本机所有已装 Agent；也可传 all / dsh / claude / codex / cursor 等
```

**Windows（PowerShell）：**
```powershell
git clone https://github.com/xukangcong2021-a11y/tiktok-shop-ai-video-workflow.git
cd tiktok-shop-ai-video-workflow
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\install_win.ps1         # 默认 auto 自动识别本机所有已装 Agent；也可传 -Target dsh / claude / codex / all 等
```

安装脚本会自动完成：
1. 将 4 个核心 Skills（含 `lingtu-ai-publish`）安装到通用跨 Agent 目录 `~/.agents/skills/`，并**自动检测本机已安装的所有主流 Agent** 同步安装；
2. 安装媒体处理依赖 `ffmpeg`、`ffprobe`、`yt-dlp`；
3. 安装离线语音转写引擎（macOS 安装 `mlx-whisper`，Windows 安装 `faster-whisper`）；
4. 安装 `fastmoss` CLI，并运行 `python3 scripts/doctor.py` 输出体检报告。

---

### 第 2 步：登录数据源、TikTok 广告户与灵途 AI（仅首次需要）

1. **FastMoss CLI 授权（覆盖 ES / US / UK / 东南亚等全站点）**：
   ```bash
   fastmoss login --oauth
   fastmoss whoami
   ```
2. **安装并登录 `ego-browser`（用于 Symphony AI 出片 & 灵途 AI 矩阵发布）**：
   - 安装 Ego Lite 并确保 `ego-browser` 命令在终端可用；
   - 在浏览器中打开并登录你的 **TikTok 广告户后台**：`https://ads.tiktok.com/creative/creativestudio/create`，确认右上角有可用 Credits 积分；
   - 在同一个浏览器 Profile 中打开并登录你的 **灵途 AI 后台**：`https://app.ailingtu.com/video-post`，确认待运营的多个带货账号均已授权且状态为「有效」；
   - 查看本机 Profile 名称（后续填入任务参数区）：
     ```bash
     ego-browser nodejs -e 'console.log(await profiles())'
     ```
3. **（可选）按你使用的 Agent 配置 Sorftime MCP 与飞书 `lark-mcp`**：
   - 对照上方「主流 AI Agent 全兼容配置对照表」，将对应模板中的 `YOUR_SORFTIME_API_KEY`、`YOUR_FEISHU_APP_ID`、`YOUR_FEISHU_APP_SECRET` 替换为真实凭证并合并到本机配置即可（**切勿把真实密钥提交回 Git**）。

---

### Windows 电脑多账号部署速查（5 分钟上线）

在新的 Windows 运营电脑上部署整套选品 + 出片 + 多账号发布工作流：
1. 提前安装 **Git**、**Python 3.10+**、**Node.js 18+** 与 **Ego Lite (`ego-browser`)**；
2. 打开 PowerShell 执行：
   ```powershell
   git clone https://github.com/xukangcong2021-a11y/tiktok-shop-ai-video-workflow.git
   cd tiktok-shop-ai-video-workflow
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\scripts\install_win.ps1
   ```
3. 运行 `fastmoss login --oauth`，并在 `ego-browser` 中登录 `ads.tiktok.com` 与 `app.ailingtu.com`；
4. 日常直接用一句话指挥任意 Agent：
   - **选品建库并出片**：发送 `prompts/universal-3stage-workflow.md`（修改站点、类目与本地路径）；
   - **看片后一键发布**：`“这几条视频可以，商品 ID 是 1234567890，帮我用灵途 AI 定时发到账号 <账号名>”`（Agent 会自动生成对应本土文案、核查每日 ≤ 6 条上限、按优先时段错峰、100% 勾选 AI 标识并在发布明细核验）；
   - **爆款扩产加投**：发送 TikTok 播放截图 + `“这款流量不错，继续做多 6 条视频”`。

---

### 第 3 步：选择任意站点与类目，一键跑通全流程

1. 打开 [`prompts/universal-3stage-workflow.md`](prompts/universal-3stage-workflow.md)；
2. 按需修改开头的「任务参数区」（也可直接参考 `prompts/examples/` 中的西班牙女鞋、美国居家、英国美妆示例）；
3. 整段发送给你的 AI Agent，即可自动在桌面 `爆款弹药库/<站点><类目>_<YYYYMMDD>/` 下产出完整物料：
   - `01_商品底图_垫图/`：每款 2 张无脸高清底图（`@Image1`、`@Image2`）
   - `02_达人原片与关键帧/`：对标原片、带时间戳关键帧拼图、`转写汇总.md`
   - `03_对应提示词库/`：每款 3 条 Clipcat 9 模块执行提示词（`.md` + `prompts_index.json`）
   - `04_AI生成待审成片/`：Symphony Creative Studio 实产 `.mp4`（`15s / 9:16` 含音轨）
   - `index.html`：单文件深色离线总览看板（含一键复制提示词与成片内嵌预览）

---

## 安全与风控规范

- **严禁提交凭证**：`.gitignore` 已默认屏蔽 `.env`、`*token*`、`*secret*`、`*cookie*`、`*.mp4` 与本地配置。
- **异常熔断铁律**：在 TikTok 广告户后台遇到登录过期、安全滑块验证（CAPTCHA）或 Credits 积分不足时，工作流会立即停止生片并告警，严禁死循环重试或尝试绕过验证。
- **合规剪辑铁律**：所有垫图严禁使用真人实拍人脸；AI 成片导出后，须在剪辑软件中将标注 `[⚠️ 后期真机替换镜头]` 的 3 秒片段替换为真机实物实拍，降低平台同质化/虚假演示风险。
