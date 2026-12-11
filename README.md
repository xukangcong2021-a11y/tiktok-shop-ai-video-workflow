# TikTok Shop 全站点自动化选品 × 爆款弹药库 × Symphony AI 批量出片工作流

> 面向跨境电商团队的 **DeepSeek Harness (`dsh`) / Antigravity + FastMoss / Sorftime + viral-video-pool + TikTok Symphony Creative Studio + 飞书多维表格** 端到端自动化工作流。  
> **不限站点、不限类目、双 Agent 框架开箱兼容**：只需替换任务参数（站点 `US / UK / ES / MX / DE / MY / TH / ID / VN / PH / JP`、目标类目、客单价带与目标语言），即可全自动完成「选品取证 → 原片关键帧与离线转写 → Clipcat 9 模块提示词生成 → TikTok 广告户后台批量出片 → 离线深色看板交付 → 飞书驾驶舱同步」。

---

## 工作流全景架构

```mermaid
flowchart LR
    A["阶段 1：省额度选品与取证<br/>FastMoss CLI + Sorftime MCP<br/>自动扫描历史目录去重"] --> B["素材池与离线转写<br/>viral-video-pool + yt-dlp<br/>ffmpeg 关键帧 + Whisper"]
    B --> C["Clipcat 9 模块提示词库<br/>@Image1/@Image2 无脸锁定<br/>3视角 × 15s / 9:16 + 3s实拍替换位"]
    C --> D["阶段 2：Symphony 批量出片<br/>ego-browser 登录态<br/>Dreamina Seedance 2.0 Fast<br/>异常熔断与并发队列控制"]
    D --> E["阶段 3：离线看板与团队同步<br/>单文件深色看板 index.html<br/>飞书多维表格同步 / JSON 兜底"]
```

---

## 仓库目录结构

```text
tiktok-shop-ai-video-workflow/
├── README.md                              # 本配置与使用指南
├── config/
│   ├── workflow.example.json              # 通用任务参数模板（站点/类目/价格/佣金/语言/飞书）
│   ├── dsh_cordis.patch.example.yml       # DeepSeek Harness (dsh) MCP 脱敏配置模板（YAML）
│   └── mcp_config.example.json            # Antigravity MCP 脱敏配置模板（JSON）
├── prompts/
│   ├── universal-3stage-workflow.md       # ⭐ 通用三阶段执行 Prompt 主模板
│   └── examples/                          # 多站点/多类目开箱示例
│       ├── es-women-shoes.md              # 西班牙站 (ES) · 女鞋
│       ├── us-home-gadgets.md             # 美国站 (US) · 家居收纳/小家电
│       └── uk-beauty-skincare.md          # 英国站 (UK) · 美妆护肤
├── skills/                                # 核心 Antigravity Skills 源码
│   ├── product-video-vault/               # 爆款弹药库与 Clipcat 9 模块规范
│   ├── product-intel-template/            # 深色商业看板样式与组件规范
│   └── viral-video-pool/                  # 爆款原片下载、关键帧拼图与转写工具
└── scripts/
    ├── install_mac.sh                     # macOS 一键部署脚本
    ├── install_win.ps1                    # Windows PowerShell 一键部署脚本
    └── doctor.py                          # 跨平台环境自检脚本
```

---

## 伙伴 5 分钟快速上手（macOS / Windows 通用）

### 第 1 步：克隆仓库并一键安装依赖与 Skills

**macOS（默认同时安装到 DeepSeek Harness 与 Antigravity）：**
```bash
git clone https://github.com/xukangcong2021-a11y/tiktok-shop-ai-video-workflow.git
cd tiktok-shop-ai-video-workflow
chmod +x scripts/install_mac.sh
./scripts/install_mac.sh          # 如果只装给 DeepSeek Harness，可传 ./scripts/install_mac.sh dsh
```

**Windows（PowerShell）：**
```powershell
git clone https://github.com/xukangcong2021-a11y/tiktok-shop-ai-video-workflow.git
cd tiktok-shop-ai-video-workflow
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\install_win.ps1         # 如果只装给 DeepSeek Harness，可传 .\scripts\install_win.ps1 -Target dsh
```

安装脚本会自动完成：
1. 将 `product-video-vault`、`product-intel-template`、`viral-video-pool` 三个核心 Skill 同步部署到：
   - **DeepSeek Harness (`dsh`)**：`~/.dsh/skills/` 与 `~/.agents/skills/`（Windows 为 `%USERPROFILE%\.dsh\skills\` 与 `%USERPROFILE%\.agents\skills\`）
   - **Antigravity**：`~/.gemini/config/skills/`（Windows 为 `%USERPROFILE%\.gemini\config\skills\`）
2. 安装媒体处理依赖 `ffmpeg`、`ffprobe`、`yt-dlp`；
3. 安装离线语音转写引擎（macOS 安装 `mlx-whisper`，Windows 安装 `faster-whisper`）；
4. 安装 `fastmoss` CLI，并运行 `python3 scripts/doctor.py` 输出环境体检报告。

---

### 第 2 步：登录数据源与 TikTok 广告户（仅首次需要）

1. **FastMoss CLI 授权（覆盖 ES / US / UK / 东南亚等全站点）**：
   ```bash
   fastmoss login --oauth
   fastmoss whoami
   ```
2. **安装并登录 `ego-browser`（用于 TikTok 广告户后台出片）**：
   - 安装 Ego Lite 并确保 `ego-browser` 命令在终端可用；
   - 如使用 **DeepSeek Harness (`dsh`)**，请确认 `ego-browser` Skill 已位于 `~/.dsh/skills/ego-browser` 或 `~/.agents/skills/ego-browser`（安装 Ego Lite 时自带）；
   - 在浏览器中打开并登录你的 TikTok 广告户后台：`https://ads.tiktok.com/creative/creativestudio/create`，确认右上角有可用 Credits 积分；
   - 查看本机 Profile 名称（后续填入任务参数区）：
     ```bash
     ego-browser nodejs -e 'console.log(await profiles())'
     ```
3. **（可选）配置 Sorftime MCP 与飞书 `lark-mcp`**：
   - **DeepSeek Harness (`dsh`) 用户**：打开 [`config/dsh_cordis.patch.example.yml`](config/dsh_cordis.patch.example.yml)，将 `YOUR_SORFTIME_API_KEY`、`YOUR_FEISHU_APP_ID`、`YOUR_FEISHU_APP_SECRET` 替换为真实凭证后，合并到 `~/.dsh/cordis.patch.yml`（Windows 为 `%USERPROFILE%\.dsh\cordis.patch.yml`）并重启 `dsh`。配置成功后工具会自动暴露为 `mcp__sorftime__*` 与 `mcp__lark__*`。
   - **Antigravity 用户**：参考 [`config/mcp_config.example.json`](config/mcp_config.example.json) 合并到 MCP 配置文件中。
   - **安全提醒**：切勿把真实密钥提交回 Git！

---

### 第 3 步：选择任意站点与类目，一键跑通全流程

1. 打开 [`prompts/universal-3stage-workflow.md`](prompts/universal-3stage-workflow.md)；
2. 按需修改开头的「任务参数区」（也可直接参考 `prompts/examples/` 中的西班牙女鞋、美国居家、英国美妆示例）；
3. 整段发送给 **DeepSeek Harness (`dsh`)** 或 **Antigravity**，即可自动在桌面 `爆款弹药库/<站点><类目>_<YYYYMMDD>/` 下产出完整物料：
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
