# Skill 共同创建与维护

这里是我们共同编写、阅读和修改 skill 的工作区，也供其他 agent 学习和复制。默认每个新 skill 在本目录下新建独立文件夹，再在其中开始制作。

本目录存放技能的维护版本。下面十一个已在本机通过共享目录链接到这里，修改入口后各客户端可重新发现。其他技能的安装方式见本页维护说明。

## 十一个本地 Skill 怎么触发

在 DSH、Codex 或 Pi 中直接说明**想做的动作和对应的文件、项目或产物**，也可以说「请使用 `技能名` 做……」。提到 Python、论文、Git、Obsidian 等主题的闲聊和概念问答，默认按普通对话处理。

| Skill | 适合触发的请求 | 普通聊天中跳过的例子 |
| --- | --- | --- |
| [acquire-codebase-knowledge](acquire-codebase-knowledge/SKILL.md) | 「给这个仓库写一份新人导读，标出入口、模块关系和测试位置。」可只交一页。 | 「Python 模块是什么？」或只解释一行代码 |
| [apple-design](apple-design/SKILL.md) | 「用 `apple-design` 按 Apple HIG 审查这个 Flutter/SwiftUI 界面截图，给出对比度和交互修复。」 | 「Apple HIG 是什么？」或纯 Web 营销页 |
| [webapp-testing](webapp-testing/SKILL.md) | 「打开这个本地网页，实际点一次导出，检查下载或控制台错误。」 | 「浏览器为什么会缓存？」 |
| [mcp-builder](mcp-builder/SKILL.md) | 「把这个本地索引封装成 MCP 服务端，提供搜索工具并联调。」 | 「MCP 是什么？」或仅使用已有 MCP 工具 |
| [gh-fix-ci](gh-fix-ci/SKILL.md) | 「查这个 GitHub PR 失败的 Actions 作业，找出第一处相关错误。」要求修复时再改代码。 | 「CI 和 CD 有什么区别？」 |
| [citation-management](citation-management/SKILL.md) | 「把这组 DOI 整理成 BibTeX，核对元数据并标出疑似重复项。」 | 「这篇论文主要讲什么？」 |
| [scientific-visualization](scientific-visualization/SKILL.md) | 「用这份实验 CSV 画论文对比图，显示误差并导出。」也适合审查已有科研图。 | 「误差条怎么理解？」 |
| [obsidian-bases](obsidian-bases/SKILL.md) | 「用已有笔记属性建一个待复习的 .base 筛选视图。」 | 「Obsidian 的反向链接怎么理解？」 |
| [json-canvas](json-canvas/SKILL.md) | 「把这几篇笔记做成 Obsidian .canvas，用连线表示它们的关系。」 | 「解释一下这几个概念之间的关系。」 |
| [jupyter-notebook](jupyter-notebook/SKILL.md) | 「把这个实验脚本整理成能从头运行的教学 .ipynb。」 | 「Python 列表怎么排序？」 |
| [openmaic-classroom](openmaic-classroom/SKILL.md) | 「用 `openmaic-classroom` 把这本书第 3 章做成 lecture-style 离线交互 HTML 课堂，配 Markdown 讲义。」 | 「OpenMAIC 是什么？」或只问一个概念 |

**本机如何加载。** `~/.agents/skills/<技能名>` 链接到本目录对应的文件夹（部分客户端如 Antigravity 与 Claude Code 也通过 `~/.gemini/config/skills/`、`~/.claude/skills/` 链接到此处）。各客户端共用一份入口和资源。Codex 可以用 `$技能名` 点名，Pi 可用 `/skill:技能名`（已打开的会话可执行 `/reload`），DSH 可直接说「使用 json-canvas 生成……」。如旧对话仍显示旧目录，可开新会话。其他机器只需复制选中的整个技能目录，保留相对目录结构。

**上下文开销。** 保留明确任务的自动匹配。技能目录有短名称和描述，仍会有少量目录开销。全部 17 个技能入口（`SKILL.md`）统一为英文、且控制在 8 KB 以内，包含关键护栏、脚本路由与 `$SKILL_DIR` 路径契约；上游完整原文保留为同目录 `UPSTREAM.md`，参考资料和脚本按任务取用。可在根目录运行 `python3 -B scripts/audit_skills.py` 一键校验全部技能结构并执行全量单元测试。

**运行环境。** 网页测试、MCP、引文、科研绘图和 Notebook 各有本机隔离 Python，位置为 `~/.local/share/agent-skill-runtimes/<技能名>/bin/python`。调用只需选对应解释器，无需切换系统 Python。网页测试使用本机 Chrome。MCP 本地联调用 stdio，上游调用模型的评估脚本可能产生费用。引文的在线查证需要网络。GitHub Actions 排查使用已授权的 `gh`。Bases 和 Canvas 文件可直接写，视觉效果可在 Obsidian 中检查。

**本地改动和更新。** 每个目录保留上游入口与许可证，下面是本次引入时的固定版本。Notebook 脚手架从调用方的项目选择默认输出位置，保留中文文件名，两个模板均补齐了 cell ID。更新上游时先比较差异，保留本地入口及这些适配。移动桌面工作区后，需要让共享目录的链接指向新位置。

| 上游版本 | 本地技能 |
| --- | --- |
| [GitHub Awesome Copilot · f10fdb8](https://github.com/github/awesome-copilot/tree/f10fdb8b2660ce85c98f220b2f1ca24653768a5c/skills/acquire-codebase-knowledge) | acquire-codebase-knowledge |
| [Apple Design Skill · ab027f0](https://github.com/dickwu/apple-design-skill/tree/ab027f02f51572fcf494cbc182dd26b888a1d2bd) | apple-design |
| [Anthropic Skills · e4bb5d9](https://github.com/anthropics/skills/tree/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills) | webapp-testing、mcp-builder |
| [OpenAI Skills · 49f948f](https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated) | gh-fix-ci、jupyter-notebook |
| [K-Dense Scientific Agent Skills · ec59a29](https://github.com/K-Dense-AI/scientific-agent-skills/tree/ec59a29a03d5c40f73ab40878df04860bc00e876/skills) | citation-management、scientific-visualization |
| [Obsidian Skills · b110b2f](https://github.com/obsidianmd/obsidian-skills/tree/b110b2f8e9eb1f287892f937050dfd40af862cbb/plugins/obsidian/skills) | obsidian-bases、json-canvas |

## 编码任务怎么选 Skill

| 遇到的情况 | 选哪个 | 用完拿到什么 |
| --- | --- | --- |
| 开工前还说不清哪些行为要改，或者要让另一位开发者按同一标准实现 | [coding-task-contract](coding-task-contract/SKILL.md) | 一份任务约定，写明目标、改动边界、带编号的验收条件和检查方法。已有工单可以直接补全。 |
| 正在修 bug、实现功能或检查改动，需要知道哪些行为已经验证 | [verified-coding-loop](verified-coding-loop/SKILL.md) | 对应验收条件的证据，包括复现输入、实际检查、观察结果，以及仍缺哪些验证。 |
| 准备换 Agent、换设备，或请另一人复核补丁 | [agent-code-handoff](agent-code-handoff/SKILL.md) | 接收方能打开的代码版本或补丁、已知结果、剩余工作和下一步。需要独立验收时，复核者另记自己的观察。 |

例如，工单要求「导出空列表时 CSV 仍有表头，有数据时沿用原列序」。可以把下面任意一句交给对应的 Agent。

- **定需求**：「使用 coding-task-contract，把工单的两种输入写成可观察的验收条件，给出检查方法。先交付契约。」
- **做修改**：「使用 verified-coding-loop 修复导出。用同样的两组输入检查改动前后，把实际 CSV 首行和列序对应到工单的验收编号。」
- **换人复核**：「使用 agent-code-handoff 整理这次修改。接收方只有我转交的附件，请附上能重建改动的文件和原始验收条件，让对方独立核验两份 CSV。」

三个 Skill 各自都能单独使用。若刚好有前一阶段的工单或证据，沿用原编号即可。支持 Skill 的客户端可加载整个目录；普通聊天可直接提供相应的 `SKILL.md` 和任务材料。

**卡住时怎样结束这一轮。** 同一尝试持续给出相同结果，或缺少的条件已经明确，就可以记下卡在哪里、试过什么、已有结果和何时值得再试。能独立做的部分可以继续，其余随本轮结果一起交付。例如「两次都因缺少 Safari 无法启动测试。CSV 首行已核对。拿到目标浏览器后，从下载按钮继续」。

模板、编号、脚本均可按任务选用。三个脚本默认对文档给提示，格式有差异也能结束本轮。退出码 0 表示脚本完成读取和检查，实际验收结论看证据。已有自动化需要沿用原来的格式错误退出码时，可显式加 `--strict`。维护者可在各 Skill 目录运行 `python3 -B -m unittest discover -s tests`，测试与脚本仅用 Python 标准库。

## `apple-design` 使用场景与使用方法

- **上游仓库**：<https://github.com/dickwu/apple-design-skill>（MIT，含 123 篇 Apple 官方 HIG 文档与 `liquid-glass.md`、`cross-platform.md`、`code-audit.md`、`heritage.md`、`hig-lookup.md`）
- **维护与安装位置**：源码保存在本仓库 [apple-design/](apple-design/SKILL.md)（入口 `SKILL.md` 精简为 7.6 KB，上游完整原文保留在 [UPSTREAM.md](apple-design/UPSTREAM.md)），本机通过 `~/.agents/skills/apple-design` 软链到本目录，并进一步软链到 Antigravity（`~/.gemini/config/skills/apple-design`）与 Claude Code（`~/.claude/skills/apple-design`）；Codex / Gemini CLI / OpenCode / Pi 也会自动发现 `~/.agents/skills/`。
- **更新提醒**：`apple-design/scripts/pull-hig.mjs` 可从 Apple 官网拉取最新 HIG 原文；同步上游后请保留精简 `SKILL.md` 入口并运行 `python3 -B scripts/audit_skills.py` 校验。

### 使用场景

- **适合使用**：
  - 开发面向 **iOS / iPadOS / macOS** 的原生应用（SwiftUI、UIKit、AppKit），或跨平台移动/桌面客户端（**Flutter、React Native、Tauri、Electron**）。
  - 上线前界面体检：无障碍审计（对比度、字号缩放、VoiceOver/键盘可达性）、暗黑模式、平台交互规范（Tab Bar、Sheet、菜单栏、快捷键）、Liquid Glass 材质或 iPhone Duo 双屏适配。
  - 源码级合规排查（例如 `references/code-audit.md` 覆盖的 Apple Pay 自绘按钮导致 App Store 4.9 拒审风险）。
  - 界面“AI 模板味太重”，想保留苹果生态可用性的同时做更有设计感（Design Craft）的改版方案。
- **不建议使用**：
  - 纯 Web 营销页、后台管理系统、科研图表或命令行/Obsidian 工作流——强套 Apple HIG 导航和移动端控件逻辑容易水土不服，常规 Web 风格与配色参考优先使用已有的 `ui-ux-pro-max-skill`。

### 使用方法

1. **触发方式**（新开会话后生效）：
   - **Antigravity / 通用对话**：直接描述审查对象（截图、Figma 设计稿、线框图或源码路径）和目标平台，例如「用 `apple-design` 审查这个 Flutter 首页截图，按 iOS HIG 给出修改建议」。
   - **Claude Code**：支持自然语言触发，或使用 `/apple-design` 点名调用。
   - **Codex / Pi**：可使用 `$apple-design`（Codex）或 `/skill:apple-design`（Pi）。
2. **常见用法示例**：
   - **界面全面审查**：*「用 apple-design 按 Apple HIG 审查这个 macOS 设置页截图（框架为 Tauri），重点看布局、暗黑模式和键盘导航。」*
   - **去模板化改版**：*「这个 SwiftUI 界面太像通用模板了，用 apple-design 给一套更贴合产品气质的改进方案，并给出具体色值和对比度。」*
   - **源码合规审计**：*「用 apple-design 审计当前仓库的 Apple Pay 结账流程和 Liquid Glass 用法，标注具体 file:line。」*
   - **专项模式**：可在提问中明确指定方向，触发对应模式，如 `App icon`、`Accessibility audit`、`Dark mode`、`Liquid Glass`、`iPhone Duo`、`Onboarding and permissions`、`Widgets and Live Activities`、`Retro / heritage-inspired design`。
3. **注意事项**：
   - 触发后默认按界面元素按需读取 8–12 个 `references/hig/*.md` 文件，不要一次性加载全部 124 份参考。
   - **不要**把上游仓库里的 `GEMINI.md` 或 `.cursorrules` 复制为全局规则，以免在非客户端项目中误触发 HIG 审查。

## `openmaic-classroom` 使用场景与使用方法

- **定位**：把教材、论文、讲义 PDF 转成 OpenMAIC 讲授风格的**离线交互 HTML 课堂**和 Markdown 讲义。零服务器、零数据库、零额外 API Key：Agent 只写 `classroom.json`，由 `scripts/build_classroom.py`（仅 Python 标准库）编译出单文件页面。
- **适合使用**：按章精讲一本教材、把论文做成可演示的 lecture、需要 spotlight/laser 讲稿节奏与随堂测验的课程材料。
- **不建议使用**：只聊概念，或要往 Obsidian Vault 批量建课程笔记——后者用 `obsidian-self-study`，两者刻意保持独立，不互相读写。
- **调用示例**：「用 `openmaic-classroom` 把《概率论》第 3 章做成 lecture-style 课堂，4 个 Arc，带随堂测验，输出到 `~/Desktop/prob-ch3/`。」
- **交付前校验**：`build_classroom.py validate` / `build --strict` 全部通过，确认 HTML 与讲义两个文件都生成；播放器资源在 `assets/standalone-player/`，交互场景必须自包含（CSP `connect-src 'none'`）。

## 目录树

```text
skill存储与编写/
├── README.md                  # 工作区说明和维护约定
├── .gitignore                 # 不纳入版本管理的本地文件
├── .github/
│   └── README.md              # GitHub 展示首页：用途、入口与使用方式
├── scripts/
│   └── audit_skills.py        # 全仓 17 个 Skill 的结构、权限、链接与单元测试总检脚本
├── commander/                   # 通用多 Agent 编排与总控 Skill
│   ├── README.md                # 使用说明与安装指引
│   ├── SKILL.md                 # 主入口指令
│   ├── references/              # 能力路由与验收评估规范
│   └── templates/               # 派发、纠偏与交付报告模板
├── obsidian-self-study/         # Obsidian 课程自学笔记构建
│   ├── README.md                # 使用说明
│   ├── SKILL.md                 # 主入口指令
│   ├── references/              # 预检、文档摄取、教学、排版和质量检查等规范
│   ├── scripts/                 # Vault 静检与状态管理脚本
│   ├── templates/               # 笔记、索引与 QA 模板
│   └── tests/                   # 脚本单元测试
├── warm-paper-slides/           # Warm Paper Beamer 幻灯片制作
│   ├── SKILL.md                 # 主入口指令
│   ├── assets/                  # 主题、样张和占位图片
│   ├── references/              # 设计、版式、组件及排错说明
│   ├── scripts/                 # 幻灯片检查与编译脚本
│   └── tests/                   # 静检单元测试
├── openmaic-classroom/          # 教材 → 离线交互 HTML 课堂与讲义
│   ├── SKILL.md                 # 主入口指令
│   ├── assets/                  # 离线播放器（KaTeX / ECharts 打包资源）
│   ├── references/              # 教学模式、Slide DSL、构建流水线
│   ├── scripts/                 # classroom.json 校验与编译脚本
│   ├── templates/               # classroom.json 样例
│   └── tests/                   # 编译脚本单元测试
├── acquire-codebase-knowledge/  # 代码库导读
├── apple-design/                # Apple HIG UI/UX 审查与改进（含 124 篇 HIG 参考）
├── webapp-testing/              # 本地网页交互测试
├── mcp-builder/                 # MCP 服务开发与联调
├── gh-fix-ci/                   # GitHub Actions 故障排查
├── citation-management/         # 引文检索与 BibTeX 整理
├── scientific-visualization/    # 科研图表绘制与审查
├── obsidian-bases/              # Obsidian 数据库视图
├── json-canvas/                 # JSON Canvas 画布
├── jupyter-notebook/            # 实验与教学 Notebook
├── coding-task-contract/       # 编码任务契约与验收标准
│   ├── SKILL.md
│   ├── references/
│   ├── templates/
│   ├── scripts/
│   └── tests/
├── verified-coding-loop/       # 证据驱动实现、调试与验证
│   ├── SKILL.md
│   ├── references/
│   ├── templates/
│   ├── scripts/
│   └── tests/
└── agent-code-handoff/         # 跨 Agent 交接与独立复核
    ├── SKILL.md
    ├── references/
    ├── templates/
    ├── scripts/
    └── tests/
```

目录树反映当前结构；新增、移动或删除项目时，请一并更新。仓库直接维护可读源文件，不再保留 `.zip` 快照包。

## 创建和维护

1. 在本目录下为新 skill 建立一个名称清晰的独立文件夹（目录名与 `SKILL.md` 的 `name` 一致），放入 `SKILL.md` 和所需的说明、参考资料或脚本。具体结构按该 skill 的需要决定。
2. 修改时保留原有意图，检查引用的路径和配套文件；有实际运行要求时，记录检查和试用结果，区分已验证与尚未验证的内容。
3. 在本 README 的目录树中登记新项目；项目复杂时，在项目内部另写 README，说明用途、安装方法和验证情况。
4. 需要让 agent 使用时，参照该 agent 的约定安装或软链到其正常的 skill 目录；共享链接会读取工作区版本，独立复制的安装则需手动更新。覆盖已有安装版本前先检查差异并保留需要的内容。

## 从云端更新本地 Skill（标准流程）

- 本地工作路径：`/Users/fuchenxu/Desktop/skill存储与编写`
- 云端仓库：<https://github.com/fcxuu/agent-skills.git>（远程 `origin`，默认分支 `main`）

以后凡是需要**从云端更新本地 skill**，按下面步骤执行：

1. **拉取更新**（先确认工作区干净，不要用拉取覆盖未提交的改动）：

   ```bash
   cd "/Users/fuchenxu/Desktop/skill存储与编写"
   git status                     # 有未提交改动先提交或 stash
   git pull --ff-only origin main
   git diff --stat HEAD@{1} HEAD  # 查看这次从云端带回了什么
   ```

2. **跑对应 skill 自带的检查/测试**，确认更新后的源码可用：

   ```bash
   cd obsidian-self-study
   python3 -B -m unittest discover -s tests
   ```

3. **提交并推送**（如有本地整理）：

   ```bash
   git add -A
   git diff --cached --stat
   git commit -m "chore: update skills"
   git push origin main
   ```

4. **需要给某个 agent 实际使用时**，把工作区中的 skill 文件夹软链或复制到该 agent 的技能目录；覆盖已有版本前先比对差异并备份。

## Git 维护

本目录使用 Git 记录文件变更，已关联公开仓库 [fcxuu/agent-skills](https://github.com/fcxuu/agent-skills)。本地修改不会自动上传；远程更新也需要主动拉取。常用命令（在本目录运行）：

```bash
git status                 # 查看变更
git diff                   # 查看已跟踪文件的具体修改
git add <文件或目录>        # 选择要记录的内容
git diff --cached          # 检查准备提交的内容
git commit -m "描述本次修改"  # 创建一条本地历史记录
git log --oneline --graph  # 查看提交历史树
```

提交前检查新增文件及差异，避免将密码、令牌或私人材料纳入仓库。Git 不会自动识别压缩包内部的逐行变化；如需追踪修改，请保留可读的源文件。
