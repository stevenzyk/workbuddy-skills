# kids-drawing-alive

[← 返回技能合集 / Back to workbuddy-skills](../README.md) · 中文 | [English](README.en.md)

**童画魔法师：让宝贝画作动起来 / Kids Drawing Alive** —— 一个面向 WorkBuddy（兼容 Agent Skill 规范）的儿童画作动态绘本短视频生成技能包。

无需任何第三方付费 API Key！上传小朋友的画作，即可在本地一键生成**带专属原创配乐、5 种自然童趣旁白、同步绘本字幕与多角色独立动画的高清 MP4 短视频**，并附赠**绘本封面海报 PNG** 与 **2 版朋友圈/小红书晒娃文案**。

---

## 核心特性（v1.1.0）

- **纯本地渲染 + 零付费 API Key**：图像处理、多角色骨骼形变动画、原创算法作曲与视频编码 100% 本地完成；画作仅用于本次制作，不外传。
- **多角色独立动画引擎**：支持 `walk_right` / `walk_left`（走路步态）、`hop`（跳跃挤压拉伸）、`fly`（挥翼飞翔）、`spin_glow`（太阳/风车旋转发光）、`drift`（云朵飘动）、`sway`（花草摇曳）、`wave`（弹性摇摆），自动完成背景修补。
- **每幅画独一无二的原创配乐**：内置纯 NumPy 算法作曲引擎，依据画作色彩与情绪实时谱写八音盒 / 木琴 / 柔美电钢旋律并自动人声闪避，100% 零版权风险。
- **5 种配音角色 + 真双语路由 + 离线平滑降级**：内置绘本姐姐、童声小伙伴、温柔妈妈、故事爷爷及中英双语老师（英文句自动路由英语童声 `en-US-AnaNeural`）；接入 `edge-tts>=7.0.0` 超时重试与逐句失败透明提示，断网时自动降级为原创音乐 + 同步字幕版。
- **跨平台稳态与一键打包**：
  - `env_check.py` 支持复用系统 `ffmpeg`（不强装 `imageio-ffmpeg`），`edge-tts` 作为可选依赖不阻塞核心出片，内置国内清华源镜像兜底与 PEP 668 提示；
  - `visual_engine.py` 增强 macOS（含 `AssetsV2` PingFang）/ Linux `fc-match` 中文字体探测与缺失告警；
  - `tools/package_and_verify.py` 纯标准库校验并输出干净市场上传包 `dist/kids-drawing-alive-v1.1.0.zip`。

---

## 效果预览

![《彩虹下的小恐龙》绘本封面海报效果](docs/images/demo_poster.png)

---

## 目录结构

```text
kids-drawing-alive/
├── SKILL.md                           # 技能核心入口（WorkBuddy 规范，v1.1.0）
├── requirements.txt                   # 运行依赖清单（core + 可选 edge-tts>=7.0.0）
├── docs/
│   └── images/
│       └── demo_poster.png            # 绘本封面海报效果展示图
├── scripts/
│   ├── env_check.py                   # 跨平台依赖自检（支持系统 ffmpeg 复用与镜像兜底）
│   ├── music_composer.py              # 画作色彩 DNA 算法作曲与人声闪避混音
│   ├── render_drawing.py              # 主 CLI 流水线入口
│   ├── visual_engine.py               # 多角色动画、背景修补、海报与跨平台中文字体渲染
│   └── voice_synth.py                 # 5 种配音角色、双语路由、超时重试与离线降级
├── tools/
│   └── package_and_verify.py          # 纯标准库完整性校验与纯净市场 ZIP 打包脚本
├── LICENSE                            # Apache License 2.0 开源协议
├── README.md                          # 中文说明文档
└── README.en.md                       # 英文说明文档
```

---

## 安装与使用

### 作为 WorkBuddy Skill 使用

1. **校验打包成纯净市场 `.zip` 上传**
   ```bash
   python3 kids-drawing-alive/tools/package_and_verify.py
   ```
   在 WorkBuddy 客户端点击 **添加技能（Add Skill）→ 上传技能（Upload Skill）**，选择生成的 `kids-drawing-alive/dist/kids-drawing-alive-v1.1.0.zip`。
2. **常用对话指令**：
   - 「把宝贝这幅画动起来，配一段温馨的童趣微故事和画框海报」
   - 「帮我给这幅 5 岁孩子的涂鸦配音配乐，做成 9:16 竖屏动态绘本视频和朋友圈文案」
   - 「把这幅画做成中英双语启蒙版动态视频，配双语老师声音」

### 配套亲子技能推荐

- **[fairy-tale-picture-book（照片定制儿童绘本）](../fairy-tale-picture-book/README.md)**：同样由 **Steven的能量场** 打造（免费开源），将宝宝/全家福/宠物照片变成主角不串脸的原创童话绘本，支持有声翻页 HTML、3:4 晒图海报与打印 PDF。

---

## 隐私与协议

- **隐私与肖像**：儿童画作仅在本地用于渲染视频与海报，严禁擅自外传或挪作他用；小画家姓名/年龄档案仅存于 `~/.workbuddy/data/kids-drawing-alive/profile.json`。
- **作者**：Steven的能量场（Skill 版本 `v1.1.0`）
- **开源协议**：本项目基于 [Apache License 2.0](LICENSE) 开源。
