# Share 仓库协作规范

本仓库用于整理与分享多主题演示文稿（以 HTML Slides 为主，按需导出 PDF / PPTX），不是常规前后端应用代码库。每套分享以独立子目录存放在 `slides/` 下，支持本地浏览器演示与静态托管分享。

## 顶层目录与隔离边界

- `slides/<topic-slug>/`：单个主题的**自包含项目根目录**。外层 `slides/` 只存放主题子目录，不直接放置零散 HTML 或资源文件。
- `ref/`：本地私有参考区（已 `.gitignore`，不入库），用于暂存参考论文、讲稿草稿与原始素材。可作为只读内容输入源，需展示且脱敏合规的素材必须复制进对应主题的 `assets/` 再引用，严禁指向 `ref/` 或本机绝对路径。
- `.trellis/`：项目记忆层；跨主题长期契约沉淀至 `.trellis/spec/`（见下方 `mini-trellis` 块）。

> 区分两层 `slides/`：仓库顶层 `slides/` 是**主题集合目录**；单主题采用多文件架构时，其内部 `slides/<topic-slug>/slides/` 才是**逐页 HTML 目录**（如 `01-cover.html`）。

## 主题命名与内部布局

- **命名**：仅使用小写 ASCII `kebab-case`（`[a-z0-9-]`），推荐带年月前缀 `YYYY-MM-<slug>`（如 `slides/2026-12-agent-workflow/`），保证静态托管 URL 与 Windows Playwright 路径稳定。
- **统一入口与自包含**：每个主题均以 `index.html` 作为入口；站内资源统一使用相对路径（`./`、`../shared/`、`../assets/`）或单文件内联，避免写死根路径 `/`（保证 GitHub Pages `/<repo>/slides/<topic-slug>/` 子路径与本地预览均可用），且禁止跨主题引用。
- **单主题布局**（单文件主题可省略 `slides/` 与 `shared/`）：
  ```text
  slides/<topic-slug>/
  ├── index.html          # 对外统一入口（多文件聚合壳，或 ≤5 页单文件 deck 本体）
  ├── slides/             # 多文件架构的逐页源码（默认 ≥5 页使用：01-cover.html ...）
  ├── shared/             # 主题内跨页共享样式 / tokens
  ├── assets/             # 主题自有图片、SVG、本地字体等静态素材
  ├── thumbs/             # 可选：画廊概览缩略图
  └── exports/            # 可选：定稿导出的 PDF / PPTX
  ```

## Skill 路由与工具链约束

- **新做 / 改版视觉 Slides** → 使用 `/huashu-design`（或用户指定的同类设计/演示 Skill），始终将 `slides/<topic-slug>/` 设为该 Skill 的项目根目录，禁止向仓库根目录散落文件。
- **纯文字润色 / 演讲稿** → 使用写作类 Skill，不触发整套视觉重做。
- **过程产物隔离**：探索、打磨与留痕文件（`design-demos/`、`polish/`、`refs/`、`directions.md`、`direction-approved.md`、`polish-log.md`、`brand-spec.md`、`product-facts.md`、`导演稿.md`、`.huashu-design/`）收口在主题目录内；提交前按 `.gitignore` 排除或确认是否保留，不把多轮大体积截图和外部版权参考图推送进 Git。
- **依赖与本地工具链**：不在 `slides/<topic-slug>/` 内执行 `npm install` 或生成 `node_modules/` / `package.json`，保持主题目录为纯静态产物；导出 PDF / PPTX / 缩略图使用仓库级工具链或全局环境。
- **预览与 Windows 路径**：多文件 deck 优先起本地静态 HTTP 服务预览（如 `python -m http.server` 或 `npx serve`），避免浏览器对 `file://` 下 `iframe` 的限制；脚本在 Windows 构造本地文件 URL 使用 `url.pathToFileURL(...)` 或本地 HTTP，不直接字符串拼接 `'file://' + path`。

## 可分享性与安全底线

- **字体与图标**：引用在线 Web 字体时提供中文系统字体 fallback，离线/现场重要演示优先本地化字体到 `assets/` 或生成离线版；核心图示用 SVG 或标准文字符号，避免依赖系统彩色 Emoji（防止无头浏览器导出 PDF 时变为空方框）。
- **体积控制**：图片优先用 SVG、压缩后的 WebP / JPEG，避免提交未压缩大图或高频覆写的超大二进制文件。
- **隐私与版权脱敏**：面向分享的内容严禁包含本机绝对路径、真实姓名 / OS 用户名、凭据密钥、未脱敏内部数据或无授权版权素材。

## 主题交付检查

交付或提交新主题前，逐项核实：
1. 在浏览器中打开 `slides/<topic-slug>/index.html`（多文件 deck 建议经本地 HTTP），首页与逐页翻页正常，无裂图、字体回落异常、`TODO` 或占位文本。
2. 主题内无指向 `ref/`、其他主题目录、根绝对路径 `/` 或本机绝对路径的引用。
3. `git status` 仅包含预期交付文件，无 `polish/`、`design-demos/`、`refs/`、`node_modules/` 等过程产物混入。
4. 若仓库根已建主题索引（如 `README.md` 或导航页 `index.html`），已同步登记该主题的名称、入口链接与简介。

## Agent skills

### Issue tracker

Issues and specs live in this repo's GitHub Issues via the `gh` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Uses the five canonical triage state labels (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context layout (`GLOSSARY.md` and `docs/adr/` at the repo root, created lazily). See `docs/agents/domain.md`.

<!-- TRELLIS:START -->
# mini-trellis

This project uses mini-trellis as a memory layer. Working knowledge lives under `.trellis/`:

- `.trellis/spec/` — durable contracts (short markdown; read `index.md` first)
- `.trellis/research/` — topic inbox (`<topic>.md`; `README.md` is not a topic)
- `.trellis/workspace/` — per-developer journals

Record a session with `/mini-trellis:remember` (Claude/OpenCode), `/mini-trellis-remember` (Pi/OMP/Kiro/Antigravity/Droid), `$mini-trellis-remember` (Codex/ZCode), or the `mini-trellis-remember` skill (Cursor and DeepSeek Harness). Before proposing a design, changing existing behavior, or answering how this project does something, use the relevant project knowledge. If the current context is insufficient, check `.trellis/index.md` and open the entries that apply. Use `mini-trellis mem recall` when project documents may fill the remaining gap, or `--source history` for original dialogue. If evidence is still insufficient, try one query rewrite grounded in a project term. Stop when the evidence suffices, and skip lookup for unrelated work. Promote lasting boundaries into spec with `mini-trellis-update-spec`.

When the user confirms or corrects a project rule, save it through remember even without an explicit “remember” request, unless they ask not to save. An agreed future policy is recorded as agreed, not implemented. Also record reusable findings or a useful session/compact handoff. Questions, reviews, ordinary edits and unconfirmed proposals need no new record. New installs write notes without an automatic git commit; use `mini-trellis doctor` to check host wiring and `mini-trellis refresh --dry-run` before refreshing assets.

Keep one current rule in the document that already owns it. Preserve conditions with their rules: “when X, do not Y” must not become “never Y.” Unconfirmed scope, exceptions, and implementation choices stay open or are labeled as inference, not added to the contract.

For a confirmed update, use remember to edit the existing topic, verify the saved section once, record the journal link, and check the new entry/index row. Complete these authorized steps in the same turn without asking again between writes. Reuse returned file contents while unchanged instead of repeating reads. Journal-only success is not topic success; report partial writes accurately. New notes follow the requested or discussion language; updates preserve the document language.

For a memory-only update, reply with one short sentence using actual topic and journal Markdown links; expand for conflicts or partial writes. In a development task, include the links briefly with the requested result. Update affected README/docs/spec/research descriptions, including stale implementation status, in the same turn as the code. This maintenance needs no separate remember request or new journal entry.

When recall excerpts already answer the question with source and qualifiers, cite them and stop. Expand only missing context; do not repeat a lookup or fall back to dialogue-only `search` merely to reconfirm sufficient evidence.

Use project knowledge or supply Markdown/text exports when working with earlier ZCode, Kiro, OMP, or Antigravity conversations. To organize selected past sessions or supplied exports into project knowledge, use `mini-trellis-session-insight`, update existing documents, and preserve sources.

mini-trellis does not create or drive tasks.

Managed by mini-trellis. Edits outside this block are preserved.
<!-- TRELLIS:END -->
