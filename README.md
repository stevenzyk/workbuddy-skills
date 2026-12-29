# workbuddy-skills

> **Steven的能量场** 的 WorkBuddy 精品技能合集（兼容 Agent Skill 规范）。每个技能采用独立子项目目录，完整保留各自文档、样例、脚本与开源协议。
> **Curated WorkBuddy Skills collection** by **Steven的能量场** (compatible with Agent Skill conventions). Each skill lives in its own self-contained subproject directory with dedicated docs, examples, scripts, and license.

[技能总览 / Skills](#技能总览--skills-catalog) | [仓库结构 / Structure](#仓库结构--repository-structure) | [快速上手 / Quick Start](#快速上手--quick-start) | [开源协议 / Licenses](#开源协议--licenses)

---

<a id="技能总览--skills-catalog"></a>
## 技能总览 / Skills Catalog

| 技能 / Skill | 版本 / Version | 协议 / License | 简介 / Summary | 文档与入口 / Docs & Entry |
| :--- | :--- | :--- | :--- | :--- |
| **`fairy-tale-picture-book`**<br>童话故事绘本（照片定制） | `v2.5.0` | Apache-2.0 | 将人物照片融入原创童话故事，全流程防漂移保障跨页一致，一键输出可翻页 HTML 电子绘本与可打印 PDF。<br>*Turn personal photos into consistent, printable fairy tale picture books (HTML & PDF).* | [中文文档](fairy-tale-picture-book/README.md) · [English](fairy-tale-picture-book/README.en.md) · [SKILL.md](fairy-tale-picture-book/SKILL.md) |
| **`customer-intel-digest`**<br>B2B 客户情报摘要 | `v2.0.0` | MIT | 面向 B2B 销售/BD/售前团队的招投标、签约、竞品动态自动抓取摘要与商机映射，零脚本跨平台增量去重。<br>*Automated B2B tender, news & competitor tracking with sales lead mapping and scriptless dedupe.* | [双语文档](customer-intel-digest/README.md) · [SKILL.md](customer-intel-digest/customer-intel-digest/SKILL.md) · [样例报告](customer-intel-digest/examples/sample_report_2026-11-27.md) |

---

## 效果预览 / Highlights

### 1. `fairy-tale-picture-book` — 童话故事绘本（照片定制）

![HTML 电子绘本排版效果](fairy-tale-picture-book/docs/images/demo_html_preview.jpg)

更多跨页一致性展示见 [fairy-tale-picture-book/README.md](fairy-tale-picture-book/README.md) 与 [fairy-tale-picture-book/README.en.md](fairy-tale-picture-book/README.en.md)。

### 2. `customer-intel-digest` — B2B 客户情报摘要

```text
⚠️ 重大变化提醒：示例智造股份昨日预中标华东电网 1.86 亿元计量设备采购，二期车间同步封顶！

【客户情报速览｜2026-11-27】
监控 4 家，新增动态 2 家：
• 示例智造股份：预中标华东电网1.86亿+二期封顶 → 建议：下周携MES方案切入排产升级
• 示例能源装备：发1200万集控招标+竞品A已介入 → 建议：12/05前核对标书抢占技术分
（完整报告与原文链接已归档至 customer-intel-2026-11-27.md）
```

完整日报输出样例见 [customer-intel-digest/examples/sample_report_2026-11-27.md](customer-intel-digest/examples/sample_report_2026-11-27.md)。

---

<a id="仓库结构--repository-structure"></a>
## 仓库结构 / Repository Structure

```text
workbuddy-skills/
├── .agents/                                   # Antigravity 项目级规则、环境与发布技能
├── AGENTS.md                                  # 项目级协作与校验规范
├── README.md                                  # 技能合集总览文档（本文件）
├── fairy-tale-picture-book/                   # 独立子项目：童话故事绘本（Apache-2.0, v2.5.0）
│   ├── SKILL.md
│   ├── assets/picture_book_template.html
│   ├── docs/images/
│   ├── references/
│   ├── scripts/
│   ├── README.md
│   ├── README.en.md
│   └── LICENSE
└── customer-intel-digest/                     # 独立子项目：B2B 客户情报摘要（MIT, v2.0.0）
    ├── customer-intel-digest/                 # 纯净 6 文件 WorkBuddy 市场上传包（零脚本）
    ├── examples/sample_report_2026-11-27.md
    ├── tools/package_and_verify.py
    ├── README.md
    └── LICENSE
```

---

<a id="快速上手--quick-start"></a>
## 快速上手 / Quick Start

先克隆本仓库 / Clone this repository:

```bash
git clone https://github.com/stevenzyk/workbuddy-skills.git
```

### 安装 `fairy-tale-picture-book`

```bash
cp -r workbuddy-skills/fairy-tale-picture-book ~/.workbuddy/skills/fairy-tale-picture-book
```

如需运行内置 HTML/PDF 构建脚本，请先安装依赖：`pip install Pillow`。

### 校验并打包 `customer-intel-digest`

```bash
python3 workbuddy-skills/customer-intel-digest/tools/package_and_verify.py
```

在 WorkBuddy 中点击 **添加技能（Add Skill）→ 上传技能（Upload Skill）**，选择生成的 `customer-intel-digest/dist/customer-intel-digest-v2.0.0.zip`（或直接导入 `customer-intel-digest/customer-intel-digest/` 目录）。

---

<a id="开源协议--licenses"></a>
## 开源协议 / Licenses

各子项目独立采用各自的开源协议，根目录不设统一协议文件：

- `fairy-tale-picture-book/`：[Apache License 2.0](fairy-tale-picture-book/LICENSE)
- `customer-intel-digest/`：[MIT License](customer-intel-digest/LICENSE)
