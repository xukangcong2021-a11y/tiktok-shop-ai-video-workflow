# CLAUDE.md

请阅读并严格遵循根目录的 [`AGENTS.md`](./AGENTS.md) 与 [`prompts/universal-3stage-workflow.md`](./prompts/universal-3stage-workflow.md)。

- Claude Code 全局 Skills 路径：`~/.claude/skills/`（同时兼容 `~/.agents/skills/`）
- Claude Code MCP 配置：参考 `config/mcp_config.example.json`，或执行：
  ```bash
  claude mcp add sorftime -e SORFTIME_API_KEY=YOUR_SORFTIME_API_KEY -- npx -y sorftime-mcp
  claude mcp add lark -- npx -y @larksuiteoapi/lark-mcp mcp -a YOUR_FEISHU_APP_ID -s YOUR_FEISHU_APP_SECRET --oauth
  ```
