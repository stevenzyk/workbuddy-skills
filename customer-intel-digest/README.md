# customer-intel-digest (Customer Intel Digest)

> **WorkBuddy Skill**：面向 B2B 销售、BD 与售前团队的客户行业动态与项目情报自动抓取摘要技能。
> **WorkBuddy Skill**: Automated B2B customer intelligence, tender/bid monitoring, and sales lead digest for sales, BD, and pre-sales teams.

[← 返回技能合集 / Back to workbuddy-skills](../README.md) | [效果预览 / Output Showcase](#效果预览--output-showcase) | [中文文档](#中文文档) | [English Documentation](#english-documentation)

- **当前版本 / Version**：`v2.2.0`
- **作者 / Author**：Steven的能量场
- **协议 / License**：MIT License

---

<a id="效果预览--output-showcase"></a>
## ✨ 效果预览 / Output Showcase

一句话指令（如 `“生成今日所有监控客户的情报日报，并结合我方产品提炼商机”`），即可自动完成全网检索、日期核验、语义去重，并输出**可直接转发群聊的速览**与**结构化商机日报**：

### 1. 对话即时预警 & IM 群转发速览

```text
⚠️ 重大变化提醒：示例智造股份昨日预中标华东电网 1.86 亿元计量设备采购，二期车间同步封顶！

【客户情报速览｜2026-11-27】
监控 4 家，新增动态 2 家：
• 示例智造股份：预中标华东电网1.86亿+二期封顶 → 建议：下周携MES方案切入排产升级
• 示例能源装备：发1200万集控招标+竞品A已介入 → 建议：12/05前核对标书抢占技术分
（完整报告与原文链接已归档至 customer-intel-2026-11-27.md）
```

### 2. 日报核心模块示例（高优告警 · 对比总览 · 商机映射）

> **报告日期**：2026-11-27 ｜ **覆盖窗口**：2026-11-26 至 2026-11-27 ｜ **监控客户**：共 4 家（本期有动态 2 家）

#### ⚠️ 今日重大变化
- 🔴 **示例智造股份**：公告成为华东电网 2026 年第二批智能计量设备招标第一中标候选人，预计中标金额 **1.86 亿元** —— 商机/影响：大额订单排产将显著拉动台州生产基地 MES 排程与质量追溯扩容需求（[来源](https://www.cninfo.com.cn/example-announcement-001)）
- 🔴 **[风险] 示例能源装备**：因某储能子项目工期延误收到地方能源监管局履约约谈通报（无行政处罚金额） —— 商机/影响：建议售前沟通时暂缓强推长周期改造，优先核实项目交付风险（[来源](https://www.gov.cn/example-notice-002)）

#### 三、客户动态横向对比总览（静默客户自动单行折叠）

| 客户名称 | 招投标/项目 | 经营/行业动态 | 竞品动作 | 最高等级 | 本期核心信号与商机一句话 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 示例智造股份 | 预中标 1.86 亿元 | 二期数字化车间封顶 | 无 | 🔴 高 | 大单落地+车间封顶双触发，立即推进 MES 选型 |
| 示例能源装备 | 发布 1,200 万招标 | 收到履约进度约谈通报 | 竞品 A 参与技术交流 | 🔴 [风险] | 12/05 前抢抓集控平台标书窗口，主打稳健交付 |
| *其余 2 家静默客户* | 无新增 | 无新增 | 无新增 | ⚪ 静默 | 持续常规监控 |

#### 四、可跟进商机线索清单
- [ ] **[高优｜示例智造股份]** 联系台州工厂 IT/制造中心负责人，结合昨日 1.86 亿大单交付压力与二期封顶节点，约下周三前做 MES 排产与追溯方案正式演示 —— **匹配方案**：`MES制造执行系统` + `设备预测性维护` ｜ **建议窗口**：下周内（2026-12-04 前）
- [ ] **[高优｜示例能源装备]** 下载集控中心二期招标文件核对技术评分项，重点针对竞品 A 方案准备高可用与按期交付对比材料 —— **匹配方案**：`工业互联网平台` ｜ **建议窗口**：2026-12-05 标书获取截止前

<details>
<summary>📄 点击展开查看完整样例报告全文（含执行摘要、分客户明细、[历史轨迹] / [内部纪要] 隔离及来源索引）</summary>

> 注：完整样例文件亦独立保存于 [examples/sample_report_2026-11-27.md](examples/sample_report_2026-11-27.md)（基于虚拟示例数据生成）。

### 一、执行摘要

1. **示例智造股份**：2026-11-26 预中标华东电网 **1.86 亿元** 计量设备采购项目，交付集中于明年 Q1-Q2 —— **商机切入**：结合我方 `MES制造执行系统` 与 `设备预测性维护` 方案，建议下周内对接生产制造中心，切入一季度扩产前的产线数字化防错与排程升级。
2. **示例能源装备**：同期发布集控中心二期招标公告（预算 **1,200 万元**），竞品 A 已出现在前期技术交流报道中 —— **商机切入**：需携我方 `工业互联网平台` 在 12 月 5 日标书获取截止前完成技术差异化对齐，并关注其近期履约通报带来的交付稳健性诉求。

### 二、分客户明细

#### 2.1 示例智造股份（电力设备 / 智能仪表 ｜ 优先级：高）
- **项目与招投标进展**：**[2026-11-26]** 华东电网营销项目 2026 年第二次物资招标采购中标候选人公示：浙江示例智能制造股份有限公司位列包 1 第一中标候选人，投标报价 **1.86 亿元**，交货期为 2027 年 1 月至 6 月（[来源](https://www.cninfo.com.cn/example-announcement-001)）
- **行业与经营动态**：**[2026-11-26]** 公司在投资者互动平台回复称，台州二期智能仪表数字化车间已完成主体封顶，预计明年 Q1 启动设备联调（[来源](https://www.cninfo.com.cn/example-qa-003)）
- **竞品动作**：暂无新增
- **关联背景（历史轨迹 / 内部纪要）**：
  - `[历史轨迹]` 2026-10-18 曾公告拟投入 8,500 万元用于台州智能电表产线自动化与信息化改造（[来源](https://www.cninfo.com.cn/example-history-101)）
  - `[内部纪要]` 11 月初售前与对方 IT 部做过 MES 架构初访，客户表示“等年底大单落地和车间封顶后再启动选型”

#### 2.2 示例能源装备（能源电力 / 新能源储能 ｜ 优先级：中）
- **项目与招投标进展**：**[2026-11-27]** 发布《某省新能源储能电站集控中心二期软件平台公开招标公告》，预算 **1,200 万元**，报名及标书获取截止 **2026-12-05 17:00**（[来源](https://www.ccgp.gov.cn/example-tender-004)）
- **行业与经营动态**：**[2026-11-26]** 地方能源监管部门发布月度工程建设通报，提示示例能源装备下属某储能场站并网验收进度滞后，已要求提交整改排期（[来源](https://www.gov.cn/example-notice-002)）
- **竞品动作**：**[2026-11-26]** 某竞品 A 官方公众号发文称已受邀参加示例能源装备“智慧储能运维研讨会”并展示其集控底座方案（[来源](https://mp.weixin.qq.com/s/example-competitor-005)）
- **关联背景（历史轨迹 / 内部纪要）**：
  - `[历史轨迹]` 2026-09-12 曾完成省属 3 个独立储能电站一期并网投运

> 📭 **本期无新增公开动态客户（2 家）**：示例新材料、示例精密机电

### 五、原始来源核验索引

1. [华东电网 2026 年第二次物资招标中标候选人公示（示例）](https://www.cninfo.com.cn/example-announcement-001)（发布日期：2026-11-26）
2. [地方能源监管月度工程建设通报（示例）](https://www.gov.cn/example-notice-002)（发布日期：2026-11-26）
3. [示例智造股份投资者互动平台问答（示例）](https://www.cninfo.com.cn/example-qa-003)（发布日期：2026-11-26）
4. [某省新能源储能电站集控中心二期公开招标公告（示例）](https://www.ccgp.gov.cn/example-tender-004)（发布日期：2026-11-27）
5. [竞品 A 参加智慧储能运维研讨会动态（示例）](https://mp.weixin.qq.com/s/example-competitor-005)（发布日期：2026-11-26）

</details>

---

<a id="中文文档"></a>
## 中文文档

**客户背调与招投标雷达（Customer Intel Digest）** 支持通过自然语言对话快速配置监控客户与我方产品画像，自动从公开网络、企业官网/公众号及可选内部知识库抓取客户招投标、签约融资、高管变动与竞品动作，经过日期强核验与语义增量去重后，产出结构化日报/周报。

### 核心特性（v2.2.0）

1. **免 API Key、零脚本全平台开箱即用**：纯 Markdown 工作流 + 结构化语义键（`dedupe_key` + `clean_url`）增量去重，无需配置企查查/标讯会员或本地 Python/Shell 环境，Windows/macOS 与每日定时自动化均可无额外权限弹窗稳定运行。
2. **首单秒出活 + Excel 批量建库**：支持零配置「**单客 30 天访前背调**」（自动输出 3 句破冰话术与避雷点）；建库支持直接拖入 **Excel / CSV 客户名单**批量解析与 4 大行业关键词速配包，首次建库默认建议跑 30 天基线扫描告别 24h 全空落差。
3. **代码与用户数据物理隔离（含权限兜底）**：持久化配置、去重记录与客户历史画像统一存放在 `~/.workbuddy/data/customer-intel-digest/`（若遇隐藏目录受限或云端无持久化环境自动降级至 `<当前工作目录>/customer-intel-data/` 并明确提示），升级不丢数据。
4. **跨强弱模型稳态设计 + 企微定时推送**：
   - 将原版 13 个碎片文件高内聚收敛为 6 个核心文件，降低多跳上下文损耗；
   - 采用**每客户 3–4 条布尔分桶检索**与全称/简称双轨匹配（内置非布尔搜索工具降级兜底）；
   - 强化发布日期硬核验、国内标讯平台登录墙绕行、`[历史轨迹]` 与 `[内部纪要]` 标签严格隔离，并内置工作日早 8:30 企微/微信定时推送与重试避坑指南；
   - 支持按需导出单文件 HTML 简报/CRM 可导入 CSV，以及可选连接器（腾讯文档/飞书/工商风控）零报错软联动。

### 仓库结构

```text
customer-intel-digest/
├── customer-intel-digest/                # WorkBuddy 技能核心包（打包上传对象）
│   ├── SKILL.md                          # 技能主定义（市场元数据、4分支路由、6步流程、企微定时指南）
│   ├── assets/
│   │   └── report_template.md            # 日报/周报/访前背调结构模板（含破冰话术与静默折叠）
│   └── references/
│       ├── customers.example.json        # v2 客户与我方业务画像模板
│       ├── onboarding_and_schema.md      # 引导向导、Excel批量导入与4大行业速配包
│       ├── search_playbook.md            # 布尔分桶检索词库与国内信源红黑榜
│       └── state_and_profiles.md         # 无脚本结构化语义去重与客户历史画像规范
├── examples/
│   └── sample_report_2026-11-27.md       # 完整日报输出效果样例
├── tools/
│   └── package_and_verify.py             # 自动化结构校验与纯净 zip 打包脚本
├── LICENSE
└── README.md
```

### 快速上手

#### 方式一：本地打包后导入 WorkBuddy

1. 克隆本仓库并运行校验打包脚本：
   ```bash
   # 在 workbuddy-skills 仓库根目录执行（或在 customer-intel-digest/ 目录内执行 python3 tools/package_and_verify.py）
   python3 customer-intel-digest/tools/package_and_verify.py
   ```
2. 在 WorkBuddy 中点击 **添加技能（Add Skill）→ 上传技能（Upload Skill）**，选择生成的 `customer-intel-digest/dist/customer-intel-digest-v2.2.0.zip`（或直接选择 `customer-intel-digest/customer-intel-digest/` 文件夹）。

#### 方式二：常用对话指令示例

- **零配置访前背调（推荐首试）**：“明天要拜访宁德时代，帮我做一份最近30天的招投标、扩产与经营动态背调简报”
- **单客近7天速查**：“帮我查一下汇川技术最近7天的中标项目、合作签约和风险动态，输出可发群速览”
- **建库 + 30天基线扫描**：“我方主营工业MES与数字化方案，把比亚迪、阳光电源加入监控清单并立刻跑一次30天商机扫描”
- **工作日定时推送**：“帮我创建一个工作日早 8:30 的客户情报定时任务，并推送到企业微信”

---

<a id="english-documentation"></a>
## English Documentation

**B2B Customer Intel & Tender Radar** (`customer-intel-digest`) is a **WorkBuddy Skill** built for B2B sales, business development (BD), pre-sales, market, and procurement teams. With **zero external API keys and zero local Python dependencies**, users can run instant 30-day pre-call customer briefings (with outreach talking points & risk flags) or build a monitored watchlist via chat or Excel/CSV import. It applies strict publication-date verification and scriptless semantic deduplication to deliver actionable digests, IM-ready summaries, and weekday WeCom/WeChat scheduled briefings.

- **Full Sample Report**: [examples/sample_report_2026-11-27.md](examples/sample_report_2026-11-27.md)

### Key Features (v2.2.0)

1. **Zero API Key, Zero Dependency & Cross-Platform Reliability**: Runs purely via Markdown instructions and native file tools using canonical semantic dedupe keys (`dedupe_key` + `clean_url`). Requires no commercial bid-database API key or local Python/Shell runtime.
2. **Instant First-Run Value & Batch Onboarding**: Supports a zero-config **30-day pre-call briefing mode** (with 3 tailored talking points & risk checks), Excel/CSV watchlist batch import, 4 B2B industry keyword presets, and a 30-day baseline scan recommendation to avoid empty day-1 digests.
3. **Strict Separation of Skill Code & Runtime Data (with Cloud Fallback)**: Stores user configs, dedupe state, and profiles under `~/.workbuddy/data/customer-intel-digest/` (gracefully falling back to `./customer-intel-data/` if hidden paths are restricted in sandbox/cloud runs).
4. **Cross-Model Robustness & Retention Hooks**: Consolidates 13 files into 6 cohesive files, uses 3–4 Boolean bucket queries per customer, isolates `[历史轨迹]` vs. `[内部纪要]`, folds quiet customers, optionally exports HTML/CSV or syncs authorized connectors, and guides users to set up weekday 08:30 scheduled WeCom/WeChat pushes.

### Repository Layout

```text
customer-intel-digest/
├── customer-intel-digest/                # Core WorkBuddy skill package (upload target)
│   ├── SKILL.md                          # Main skill spec (metadata, 4-branch router, 6-step workflow, cron guide)
│   ├── assets/
│   │   └── report_template.md            # Digest & pre-call briefing template (quiet-customer folding & benchmarks)
│   └── references/
│       ├── customers.example.json        # v2 customer & offering configuration template
│       ├── onboarding_and_schema.md      # Guided wizard, Excel/CSV batch import & industry presets
│       ├── search_playbook.md            # Boolean bucket search playbook & source tier list
│       └── state_and_profiles.md         # Scriptless semantic dedupe & historical profile spec
├── examples/
│   └── sample_report_2026-11-27.md       # End-to-end sample digest output
├── tools/
│   └── package_and_verify.py             # Automated validator & marketplace ZIP builder
├── LICENSE
└── README.md
```

### Quick Start

#### 1. Validate & Package Locally

```bash
# Run from the workbuddy-skills repo root (or run `python3 tools/package_and_verify.py` inside customer-intel-digest/)
python3 customer-intel-digest/tools/package_and_verify.py
```

Upload the generated `customer-intel-digest/dist/customer-intel-digest-v2.2.0.zip` (or import the `customer-intel-digest/customer-intel-digest/` folder directly) via WorkBuddy **Add Skill → Upload Skill**.

#### 2. Example Prompts

- **Pre-call briefing (zero config)**: `"Prepare a 30-day pre-call briefing on CATL covering tenders, expansions, risks, and outreach angles"`
- **7-day quick check**: `"Check Inovance Technology's bid wins, partnerships, and risk signals from the past 7 days with an IM summary"`
- **Watchlist + baseline scan**: `"We sell industrial MES—add BYD and Sungrow to my watchlist and run an initial 30-day opportunity scan"`
