# workbuddy-skills

> **Steven的能量场** 的 WorkBuddy 精品技能合集（兼容 Agent Skill 规范）。每个技能采用独立子项目目录，完整保留各自文档、样例、脚本与开源协议。
> **Curated WorkBuddy Skills collection** by **Steven的能量场** (compatible with Agent Skill conventions). Each skill lives in its own self-contained subproject directory with dedicated docs, examples, scripts, and license.

[技能总览 / Skills](#技能总览--skills-catalog) | [仓库结构 / Structure](#仓库结构--repository-structure) | [快速上手 / Quick Start](#快速上手--quick-start) | [开源协议 / Licenses](#开源协议--licenses)

---

<a id="技能总览--skills-catalog"></a>
## 技能总览 / Skills Catalog

| 技能 / Skill | 版本 / Version | 协议 / License | 简介 / Summary | 文档与入口 / Docs & Entry |
| :--- | :--- | :--- | :--- | :--- |
| **`fairy-tale-picture-book`**<br>照片定制儿童绘本（免Key·有声可打印） | `v2.7.1` | Apache-2.0 | 免 API Key 将宝宝/全家福/宠物照片或文字变成主角不串脸的童话绘本，支持 6 面极速试读与连载复用，一键导出微信单文件有声翻页 HTML、3:4 晒图海报与打印 PDF。<br>*Turn photos or text into consistent storybooks with a 6-page trial, shareable audio HTML, 3:4 poster & printable PDF.* | [中文文档](fairy-tale-picture-book/README.md) · [English](fairy-tale-picture-book/README.en.md) · [SKILL.md](fairy-tale-picture-book/SKILL.md) |
| **`kids-drawing-alive`**<br>童画魔法师：让宝贝画作动起来 | `v1.1.0` | Apache-2.0 | 零付费 API Key 纯本地渲染，将儿童涂鸦变成带多角色骨骼动画、专属算法配乐、5 种童趣配音（含真双语路由）与同步字幕的高清 MP4 短视频、封面海报及晒娃文案。<br>*Bring kids' drawings to life locally with multi-actor animation, color-derived soundtrack, 5 voices (incl. bilingual), HD MP4, poster & social captions.* | [中文文档](kids-drawing-alive/README.md) · [English](kids-drawing-alive/README.en.md) · [SKILL.md](kids-drawing-alive/SKILL.md) |
| **`customer-intel-digest`**<br>客户背调与招投标雷达（免Key） | `v2.2.0` | MIT | 免 API Key 零脚本面向 B2B 销售/BD/售前/采购，支持零配置 30 天单客访前背调（含破冰话术）、Excel 批量建库、招投标与竞品监控、工作日企微定时推送。<br>*Zero-Key, scriptless B2B pre-call briefing, tender & competitor radar with Excel import and WeCom scheduled digests.* | [双语文档](customer-intel-digest/README.md) · [SKILL.md](customer-intel-digest/customer-intel-digest/SKILL.md) · [样例报告](customer-intel-digest/examples/sample_report_2026-11-27.md) |

---

## 效果预览 / Highlights

### 1. `fairy-tale-picture-book` — 照片定制儿童绘本（免Key·有声可打印）

![HTML 电子绘本排版效果](fairy-tale-picture-book/docs/images/demo_html_preview.jpg)

更多跨页一致性展示见 [fairy-tale-picture-book/README.md](fairy-tale-picture-book/README.md) 与 [fairy-tale-picture-book/README.en.md](fairy-tale-picture-book/README.en.md)。

### 2. `kids-drawing-alive` — 童画魔法师：让宝贝画作动起来（亲子创意全家桶搭档）

![《彩虹下的小恐龙》绘本封面海报效果](kids-drawing-alive/docs/images/demo_poster.png)

更多说明与使用示例见 [kids-drawing-alive/README.md](kids-drawing-alive/README.md) 与 [kids-drawing-alive/README.en.md](kids-drawing-alive/README.en.md)。

### 3. `customer-intel-digest` — 客户背调与招投标雷达（免Key）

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
├── fairy-tale-picture-book/                   # 独立子项目：照片定制儿童绘本（Apache-2.0, v2.7.1）
│   ├── SKILL.md
│   ├── assets/picture_book_template.html
│   ├── docs/images/
│   ├── references/
│   ├── scripts/
│   ├── tools/package_and_verify.py
│   ├── README.md
│   ├── README.en.md
│   └── LICENSE
├── kids-drawing-alive/                        # 独立子项目：童画魔法师（Apache-2.0, v1.1.0）
│   ├── SKILL.md
│   ├── requirements.txt
│   ├── docs/images/demo_poster.png
│   ├── scripts/
│   ├── tools/package_and_verify.py
│   ├── README.md
│   ├── README.en.md
│   └── LICENSE
└── customer-intel-digest/                     # 独立子项目：客户背调与招投标雷达（MIT, v2.2.0）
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

### 校验并打包 `fairy-tale-picture-book`

```bash
python3 workbuddy-skills/fairy-tale-picture-book/tools/package_and_verify.py
```

在 WorkBuddy 中上传生成的 `fairy-tale-picture-book/dist/fairy-tale-picture-book-v2.7.1.zip`（或直接复制 `fairy-tale-picture-book/` 至 `~/.workbuddy/skills/`）。有声 HTML 支持纯标准库直接生成；直出打印级 PDF 与 3:4 晒图海报需安装：`pip install Pillow`。

### 校验并打包 `kids-drawing-alive`

```bash
python3 workbuddy-skills/kids-drawing-alive/tools/package_and_verify.py
```

在 WorkBuddy 中上传生成的 `kids-drawing-alive/dist/kids-drawing-alive-v1.1.0.zip`（或直接复制 `kids-drawing-alive/` 至 `~/.workbuddy/skills/`）。首次运行可通过 `scripts/env_check.py --install` 安装本地依赖（复用系统 `ffmpeg`，`edge-tts` 可选离线降级）。

### 校验并打包 `customer-intel-digest`

```bash
python3 workbuddy-skills/customer-intel-digest/tools/package_and_verify.py
```

在 WorkBuddy 中点击 **添加技能（Add Skill）→ 上传技能（Upload Skill）**，选择生成的 `customer-intel-digest/dist/customer-intel-digest-v2.2.0.zip`（或直接导入 `customer-intel-digest/customer-intel-digest/` 目录）。

---

<a id="开源协议--licenses"></a>
## 开源协议 / Licenses

各子项目独立采用各自的开源协议，根目录不设统一协议文件：

- `fairy-tale-picture-book/`：[Apache License 2.0](fairy-tale-picture-book/LICENSE)
- `kids-drawing-alive/`：[Apache License 2.0](kids-drawing-alive/LICENSE)
- `customer-intel-digest/`：[MIT License](customer-intel-digest/LICENSE)
