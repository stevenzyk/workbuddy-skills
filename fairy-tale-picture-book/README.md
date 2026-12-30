# fairy-tale-picture-book

[← 返回技能合集 / Back to workbuddy-skills](../README.md) · 中文 | [English](README.en.md)

**童话故事绘本（照片定制） / Fairy Tale Picture Book** —— 一个面向 WorkBuddy（兼容 Agent Skill 规范）的定制绘本创作技能包。

将用户上传的一张人物照片转化为童话绘本主角，创作完整故事脚本与分镜，生成风格统一、跨页高度一致的绘本插画，并最终输出**可在线翻页浏览的 HTML 电子绘本**与**可直接打印装订的 PDF 绘本文件**。

---

## 核心特性（v2.7.1）

- **零门槛开局：免照试玩 / 宠物主角 / 照片定制（单人 & 多人同框）**
  - 支持单人、全家福/多人同框，以及 **宠物/毛孩子主角**（`species: "pet"`）。
  - 尚未传照片也能通过 **免照文字试玩** 先体验完整流程；照片隐私承诺本地处理不外传。
- **6 面极速试读 & 角色连载省积分**
  - 新增 **4 / 6 面极速试读版**（约 5–6 张图即出成品，降低首次积分门槛），支持 `4–72` 面共 23 档标准面数。
  - 已确认角色卡与过审基准图可持久化保存至 `~/.workbuddy/data/fairy-tale-picture-book/characters/`，续集创作免传照、省基准图积分。
- **全流程防漂移一致性体系**
  - **故事圣经（Story Bible）前置驱动** + **多级基准图逐页复用** + **「正面写全」白名单提示词** + **6 题事实反问审图闭环**，避免漏人、撞脸、穿帮或道具变形。
- **全格式交付与裂变闭环（HTML 有声微信版 + 晒图海报 + 打印 PDF）**
  - **有声电子绘本 HTML**：内置手机左右滑屏翻页、纯前端 **Web Speech API 朗读 / 哄睡连播**（0 积分 0 依赖）；加 `--embed-images` 额外导出 **微信直发不裂图单文件版 HTML**。
  - **3:4 晒图海报**：加 `--export-poster` 输出 `1080×1440` 小红书/朋友圈晒单拼图。
  - **打印级 PDF（跨平台中文字体探测 + 无 Pillow 降级）**：`scripts/build_pdf.py` 增强 macOS/Linux/Windows 中文字体自动探测与缺失告警；未安装 `Pillow` 时 `build_book.py` 自动优雅降级产出有声 HTML（CSS 去水印 + 浏览器打印 PDF）。

---

## 效果展示

以下示例均来自真实生成案例《星光救援队》（横款 12 寸 · 20 面 · 一家四口多人同框），均为 AI 绘制插画效果：

### HTML 电子绘本排版效果

![HTML 电子绘本排版效果](docs/images/demo_html_preview.jpg)

### 多级基准图复用与跨页一致性

![多级基准图与跨页一致性效果](docs/images/demo_consistency.jpg)

---

## 目录结构

```text
fairy-tale-picture-book/
├── SKILL.md                           # 技能核心入口（WorkBuddy 规范，v2.7.1）：四步工作流与脚本调用
├── assets/
│   └── picture_book_template.html     # 支持单页/对开/滚动、触屏滑动、有声朗读哄睡连播与 CSS 去水印模板
├── docs/
│   └── images/                        # README 效果展示图片
│       ├── demo_html_preview.jpg
│       └── demo_consistency.jpg
├── references/
│   ├── story_prompts.md               # 绘本文学创作金标准、3 种文风、6 套故事骨架与 story_plan.json 规范
│   ├── consistency_rules.md           # 角色与 Look 解耦、空间装修锚定、室内外物理常识、防排排站与时间线细则
│   └── qa_checklist.md                # 文学去说明书化自检与 6 题事实反问审图清单
├── scripts/
│   ├── compile_prompts.py             # story_plan.json 校验器 + 零丢失 Prompt 编译器（支持免照/宠物/复用）
│   ├── build_book.py                  # 一键校验并生成有声 HTML、微信单文件版、3:4 海报与打印 PDF
│   └── build_pdf.py                   # Pillow 打印级 PDF（跨平台中文字体探测 + 避头点）与海报合成
├── tools/
│   └── package_and_verify.py          # 纯标准库完整性校验与纯净市场 ZIP 打包脚本
├── LICENSE                            # Apache License 2.0 开源协议
├── README.md                          # 中文说明文档
└── README.en.md                       # 英文说明文档
```

---

## 绘本规格对照

### 1. 插画风格

| 风格名称 | 适用场景与特点 |
|---------|----------------|
| **温馨水彩风**（默认） | 柔和粉彩色调、手绘质感、梦幻温暖的经典童话氛围 |
| **明亮卡通风** | 线条干净利落、色彩饱满明快、圆润可爱，适合低龄儿童 |
| **写实插画风** | 自然柔和光影、丰富纹理细节、人物外貌还原度更高 |
| **唯美绘本风** | 柔美光影与细腻笔触、情感氛围柔和治愈 |

### 2. 绘本尺寸与生图画幅（封面全出血 vs 正文 78% 插画框精准匹配）

| 尺寸名称 | `size` 参数 | 实际印刷尺寸 | 封面/封底生图画幅 | 正文插画生图画幅 |
|---------|-------------|-------------|-------------------|-----------------|
| **方款 8 寸**（默认） | `square8` | 约 203mm × 203mm | `1:1` | `4:3`（防切脚尖） |
| **方款 10 寸** | `square10` | 约 254mm × 254mm | `1:1` | `4:3`（防切脚尖） |
| **横款 12 寸** | `landscape12` | 约 305mm × 229mm | `4:3` 或 `3:2` | `16:9` 或 `3:2` |
| **竖款 12 寸** | `portrait12` | 约 229mm × 305mm | `3:4` 或 `2:3` | `1:1` 或 `4:3` |

### 3. 页数（面数）

- **可选值**：`4 / 6 / 8 / 10 / 12 / 14 / 16 / 18 / 20 / 22 / 24 / 28 / 32 / 36 / 40 / 44 / 48 / 52 / 56 / 60 / 64 / 68 / 72` 面（首次试玩推荐 **6 面**，正式默认 **12 面**）。
- **页数计算**：总面数 = 封面（1 面）+ 正文（`总面数 - 2` 面）+ 封底（1 面）。
- **文件命名**：封面为 `page_01_cover.png`，正文依次为 `page_02.png`、`page_03.png` ……（封底可使用纯色渐变模板或独立插画）。

---

## 工作流程

本技能严格按照以下四步闭环执行（兼顾绘本文学灵气与跨模型确定性）：

1. **快捷档位选择与照片体检（支持免照试玩 / 宠物主角 / 老角色复用）**
   - 优先给出 **6 面极速试读 / 12 面正式版 / 16 面珍藏印刷版** 快捷档位与预计生图张数；若用户未上传照片可直接走文字试玩模式；若检测到已有角色档案则提示直接复用省积分。
2. **【检查点 1】合并确认档案、造型与文学脚本 → `compile_prompts.py` 确定性编译**
   - 采用**「事件同源、繁简分流 + 严守室内外物理常识」**法则编写全书串珠线 `story_thread` 与绘本文案 `text_zh`，写入 `story_plan.json` 并运行 `scripts/compile_prompts.py`（支持 `no_photo_mode`、`species: "pet"` 与 `reuse_existing_ref`），输出 `prompts_manifest.md` 与 `book.json`。
3. **【检查点 2】先验站姿基准图 + 样张 → 小批生图与 6 题事实审图**
   - 复用历史基准图或新建 `Look` 站姿基准图 + 封面与首张样张供用户确认，随后按页数小批生成并逐页执行 6 题事实审图。
4. **自动化校验、全格式交付与角色档案沉淀**
   - 运行 `scripts/build_book.py` 一键输出有声 HTML、微信单文件分享版 HTML、3:4 晒图海报与打印级 PDF（缺 Pillow 自动降级为纯标准库 HTML 交付），并备份角色卡供第 2 集连载复用。

---

## 安装与使用

### 作为 WorkBuddy Skill 使用

1. **方式 A：校验打包成纯净市场 `.zip` 上传**
   ```bash
   python3 fairy-tale-picture-book/tools/package_and_verify.py
   ```
   在 WorkBuddy 客户端点击 **添加技能（Add Skill）→ 上传技能（Upload Skill）**，选择生成的 `fairy-tale-picture-book/dist/fairy-tale-picture-book-v2.7.1.zip`。
2. **方式 B：直接复制到技能目录**
   ```bash
   git clone https://github.com/stevenzyk/workbuddy-skills.git
   cp -r workbuddy-skills/fairy-tale-picture-book ~/.workbuddy/skills/fairy-tale-picture-book
   ```

3. **在对话中触发**：
   - 「先做一本6面极速试读版《不怕黑的小勇士》，我还没传照片，先帮我用文字设定一个3岁小男孩」
   - 「用这张全家福做一本12面温馨水彩绘本《把大海装进口袋》，导出微信可翻页有声HTML和可打印PDF」
   - 「把这张宝宝照片做成睡前习惯故事《乖乖刷牙大冒险》，适合2-5岁朗读，配童趣韵律文案」

### 单独运行编译、构建与 PDF 脚本

**可选依赖（直出打印级 PDF 与 3:4 海报需要；未安装时仍可纯标准库生成有声 HTML）**：
```bash
pip install Pillow
```

**完整确定性流水线（`story_plan.json` → `prompts_manifest.md` + `book.json` → 有声 HTML + 微信版 + 海报 + PDF）**：
```bash
# 1. 校验结构化剧本，零丢失编译全套生图 Prompt 清单并自动生成 book.json
python scripts/compile_prompts.py --plan ./book/story_plan.json

# 2. 生图完成后，仅校验面数与磁盘图片完整性
python scripts/build_book.py --book ./book/book.json --check-only

# 3. 一键生成有声 HTML + 微信单文件版 + 3:4 晒图海报 + 打印级 PDF（实体送印可改 --dpi 300 --bleed 3）
python scripts/build_book.py --book ./book/book.json --out-dir ./book --dpi 150 --crop-watermark --embed-images --export-poster
```

**兼容模式：直接把纯插画目录合成为 PDF（自动排除 `ref_*` 参考图）**：
```bash
# 方款 8 寸 (203mm × 203mm, 150dpi)
python scripts/build_pdf.py ./book ./book_8inch.pdf --size square8

# 横款 12 寸 (305mm × 229mm, 150dpi) 并自动去水印 + 追加渐变封底
python scripts/build_pdf.py ./book ./book_12inch.pdf 305 229 150 --crop-watermark --blank-back
```

---

## 维护与二次开发规范

若需对本技能规则进行迭代优化，请遵循 `SKILL.md` 中规定的**「规则与故事分离」**与**「代码确定性兜底」**原则：

- **`SKILL.md`**：只保留精炼的四步工作流、两次用户确认关口与脚本调用入口。
- **`scripts/compile_prompts.py` & `scripts/build_book.py`**：将字符串拼装、赤脚去鞋、时间线检查、画幅匹配、有声微信单文件打包与降级校验收归 Python 脚本确定性执行。
- **`references/`**：维护绘本文学金标准、高胜率故事骨架、角色与 `Look` 解耦规则及事实反问核验清单。

---

## 隐私与协议

- **配套亲子技能**：如果你还想把宝贝的日常涂鸦/蜡笔画变成带专属原创配乐与配音的动态短视频，可搭配同作者的 **[kids-drawing-alive（童画魔法师：让宝贝画作动起来）](../kids-drawing-alive/README.md)** 一起使用。
- **肖像与隐私**：用户上传的人物照片仅用于当前绘本创作流程，严禁擅自外传或挪作他用；连载角色档案仅保存于本地 `~/.workbuddy/data/fairy-tale-picture-book/characters/`。
- **作者**：Steven的能量场（Skill 版本 `v2.7.1`）
- **开源协议**：本项目基于 [Apache License 2.0](LICENSE) 开源。
