# AGENTS.md

本文件为 `workbuddy-skills` 仓库提供项目级 Antigravity 规则，在云端 Remote Agents 与本地 App/CLI/IDE 会话中均自动生效。

## 1. 仓库定位与目录职责

本仓库采用多技能独立子项目（Monorepo）结构，每个 WorkBuddy Skill 拥有独立子目录，并各自维护文档、样例、脚本与开源协议：

- `fairy-tale-picture-book/`（Apache License 2.0）：童话故事绘本（照片定制）技能，包含 `SKILL.md`、`assets/`、`references/`、`scripts/`、`docs/`、`README.md`、`README.en.md` 与 `LICENSE`。
- `kids-drawing-alive/`（Apache License 2.0）：童画魔法师（儿童画作变动态短视频）技能，包含 `SKILL.md`、`requirements.txt`、`scripts/`、`docs/`、`tools/package_and_verify.py`、`README.md`、`README.en.md` 与 `LICENSE`。
- `customer-intel-digest/`（MIT License）：B2B 客户情报摘要技能子项目，包含：
  - `customer-intel-digest/customer-intel-digest/`：发布到 WorkBuddy 技能市场的纯只读技能核心包，采用**零外部脚本依赖**的纯 Markdown 指令与 JSON 模板架构。
  - `customer-intel-digest/tools/package_and_verify.py`：仅使用 Python 3 标准库，负责技能包完整性校验与确定性纯净 ZIP 打包，**禁止引入第三方 pip 依赖**。
  - `customer-intel-digest/examples/sample_report_2026-11-27.md`：端到端样例日报输出（基于虚拟示例数据）。
  - `customer-intel-digest/dist/` 与 `*.zip`：本地打包产物，已在根目录 `.gitignore` 中忽略，**严禁提交到 Git**。

## 2. `customer-intel-digest/` 技能包约束与护栏

### 2.1 文件结构约束

`customer-intel-digest/customer-intel-digest/` 当前严格限定为以下 **6 个文件**（与 `customer-intel-digest/tools/package_and_verify.py` 的 `EXPECTED_FILES` 一致）：

- `customer-intel-digest/customer-intel-digest/SKILL.md`
- `customer-intel-digest/customer-intel-digest/assets/report_template.md`
- `customer-intel-digest/customer-intel-digest/references/customers.example.json`
- `customer-intel-digest/customer-intel-digest/references/onboarding_and_schema.md`
- `customer-intel-digest/customer-intel-digest/references/search_playbook.md`
- `customer-intel-digest/customer-intel-digest/references/state_and_profiles.md`

约束要求：

- 严禁向 `customer-intel-digest/customer-intel-digest/` 内写入运行时用户数据（如 `references/customers.json`、`state/seen_items.json`）、历史废弃文件（`FORBIDDEN_PATHS`）或可执行脚本。
- 若确需增删技能包文件，必须同步更新 `customer-intel-digest/tools/package_and_verify.py` 中的 `EXPECTED_FILES` 与 `customer-intel-digest/README.md` 中的目录结构说明。

### 2.2 编码、Frontmatter 与架构护栏

- **编码与换行**：`customer-intel-digest/customer-intel-digest/` 下所有文件必须为 **UTF-8（无 BOM）**，严格使用 **Unix LF (`\n`)**，不可出现 CRLF (`\r\n`)。
- **`SKILL.md` 市场元数据**：必须保留 `name: customer-intel-digest`、`version`、`author: "Steven的能量场"`、`display_name`、`display_name_en`、`description`、`description_zh`、`description_en`、`examples_zh`、`examples_en`；其中 `examples_zh` 与 `examples_en` 各限 **1–3 条**，且严禁包含 `agent_created`。
- **跨文件引用**：`SKILL.md` 中所有 `@references/...` 与 `@assets/...` 引用必须准确指向存在的文件。
- **核心架构契约**：
  - 代码与用户数据物理隔离，持久化配置与状态固定为 `~/.workbuddy/data/customer-intel-digest/`；
  - 保留 `[历史轨迹]` 与 `[内部纪要]` 来源标签严格隔离；
  - 保留 `宁缺毋滥铁律` 防幻觉底线；
  - 保留静默客户单行折叠（`本期无新增公开动态客户`）与 `IM 群转发速览` 模板模块；
  - 保留无脚本语义去重键 `dedupe_key` 与布尔分桶检索语法（` OR `）。
- **示例配置模板**：`references/customers.example.json` 必须为合法 JSON（`version: 2`，含 `our_context.offerings` 及至少 2 家含 `full_name`、`stock_code` 的虚拟示例客户，严禁填写真实敏感客户数据）。

## 3. `fairy-tale-picture-book/` 开发与维护规范

- **规则与故事分离**：文档与脚本保持普适，不写入特定故事死规则；具体故事状态一律通过 `story_plan.json` 表达。
- **路径可移植性**：脚本须相对于 `<SKILL_DIR>`（如 `Path(__file__).resolve().parent.parent`）定位 `assets/` 等资源，禁止硬编码仓库绝对路径。
- **依赖约束**：`scripts/build_pdf.py` / `scripts/build_book.py` 依赖 `Pillow` 进行 PDF 生成与裁切排版；`scripts/compile_prompts.py` 仅依赖 Python 标准库与同目录 `build_pdf.py`。
- **版本与协议同步**：升级 `fairy-tale-picture-book/SKILL.md` 中的 `version` 时，须同步更新 `fairy-tale-picture-book/README.md`、`fairy-tale-picture-book/README.en.md` 以及根目录 `README.md` 的技能目录表。该子项目使用 **Apache License 2.0**（`fairy-tale-picture-book/LICENSE`）。

## 4. `kids-drawing-alive/` 开发与维护规范

- **精确 7 文件核心包**：`kids-drawing-alive/tools/package_and_verify.py` 的 `EXPECTED_FILES` 严格限定为 `SKILL.md`、`requirements.txt` 及 `scripts/{env_check,music_composer,render_drawing,visual_engine,voice_synth}.py`；`docs/`、`README*.md`、`tools/`、`dist/`、`LICENSE` 与 `__pycache__/` 均不打入上传包。
- **编码与元数据**：核心文件严格使用 UTF-8（无 BOM）+ Unix LF (`\n`)；`SKILL.md` 必须保留 `author: "Steven的能量场"`、`examples_zh` / `examples_en`（各 1–3 条）且严禁包含 `agent_created`。
- **路径与依赖**：`SKILL.md` 一律通过 `<SKILL_DIR>/scripts/` 调用脚本；`env_check.py` 复用系统 `ffmpeg` 并将 `edge-tts>=7.0.0` 作为可选依赖（断网自动降级为原创配乐 + 同步字幕）。
- **版本与协议同步**：升级 `version` 时须同步更新 `kids-drawing-alive/README.md`、`kids-drawing-alive/README.en.md` 及根目录 `README.md`。该子项目使用 **Apache License 2.0**（`kids-drawing-alive/LICENSE`）。

## 5. 文档同步与提交规范

- 根目录 `README.md` 与 `customer-intel-digest/README.md` 保持中英双语同步；`fairy-tale-picture-book/` 与 `kids-drawing-alive/` 各自保持 `README.md` 与 `README.en.md` 同步。
- 升级 `customer-intel-digest` 的 `version` 时，须同步更新 `customer-intel-digest/README.md` 顶部的版本号、中/英文文档中的 ZIP 文件名（`customer-intel-digest/dist/customer-intel-digest-v<version>.zip`）以及根目录 `README.md`。
- Git 提交遵循 Conventional Commits 风格（如 `feat:`、`fix:`、`docs:`、`chore:`）。

## 6. 变更后必跑验证

每次修改 `customer-intel-digest/` 后，必须在仓库根目录运行以下命令并确认输出 `ALL CHECKS PASSED` 且退出码为 `0`：

```bash
python3 customer-intel-digest/tools/package_and_verify.py
```

每次修改 `fairy-tale-picture-book/scripts/` 后，必须运行语法编译校验并确认退出码为 `0`：

```bash
python3 -m py_compile fairy-tale-picture-book/scripts/compile_prompts.py fairy-tale-picture-book/scripts/build_book.py fairy-tale-picture-book/scripts/build_pdf.py
```

每次修改 `kids-drawing-alive/` 后，必须在仓库根目录运行校验打包与语法编译命令并确认退出码为 `0`：

```bash
python3 kids-drawing-alive/tools/package_and_verify.py
```
