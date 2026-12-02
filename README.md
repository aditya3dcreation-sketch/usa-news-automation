# usa-news-automation

## YouTube Automation Agent (skill + MCP server)

Vendored from [darkzOGx/youtube-automation-agent](https://github.com/darkzOGx/youtube-automation-agent)
(MIT, commit `f63f018`) into `youtube-automation-agent/`.

- **Claude Code skill:** `.claude/skills/youtube-automation-agent/SKILL.md`
- **MCP server:** registered in `.mcp.json` → `node youtube-automation-agent/mcp/server.js`

### Setup

```bash
cd youtube-automation-agent
npm install            # downloads sqlite3 bindings and ffmpeg
cp .env.example .env   # add AI provider keys
npm run setup          # optional guided setup; `npm run walkthrough` for YouTube OAuth
```

Open the repo in Claude Code and approve the `youtube-automation-agent` MCP server when prompted.

### Local changes vs upstream

- `mcp/server.js`: logs go to stderr so they don't corrupt the MCP stdio stream; `.env` is loaded from the
  project directory regardless of the working directory.
- `utils/ai-video-generator.js`: Ken Burns filter forces a constant 30 fps after `setpts`, fixing
  `xfade` failures ("inputs needs to be a constant frame rate") with the ffmpeg 7 build shipped by `ffmpeg-static`.
