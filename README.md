# 《崖边戍卒》小说工程

> 最后修订时间：2026-12-06 10:08:44 +08:00

> 正篇暂列23卷。[第19—23卷卷纲](03-剧情/卷纲/卷大纲.md)和[第20—23卷章纲](03-剧情/章大纲/第20—23卷-终局重构候选.md)仍为候选。旧第20卷18章只作迁移基线；生成索引不再列出它的章目，也不纳入未准入的新终局。

- **题材**：2145近未来低科幻军事写实
- **架构模式**：深度模块化架构（Deep Mode）
- **全书结构**：保留前15卷的主线和锁定命运，具体按现行卷纲；16—23卷暂定为极南远征及终局战争，七席不增加。旧二十卷压缩基线317章＋16篇插章，纳入新终局后暂拟347章＋16篇插章；23卷不是硬上限。
- **初始化时间**：2026-10-25 08:47:34

## 目录索引与导航

- [AGENTS.md](AGENTS.md) — 全局创作约束与 JIT 加载指南（**所有 Agent 必读**，含写前 6 项必查与写后 8 项质检）
- [01-世界观/](01-世界观/) — 世界规则唯一权威源（总纲、历史、地理、阵营、战力与战斗规则、装备与技术约束、社会、异常）
  - [小队作战协同与战斗描写规范](01-世界观/小队作战协同与战斗描写规范.md) — 全书作战／救援／撤民写作参考、任务卡模板、战斗连续性质检与公开教材索引
- [02-人物/](02-人物/) — 人物静态主档唯一权威源（独立建档、台词指纹、行为逻辑、负面禁令、群像长期演进）
- [03-剧情/](03-剧情/) — 全书主线、卷纲、每卷章纲、因果设计、伏笔与命运终局
  - [本书剧情纲要：第1—23卷通读版](03-剧情/本书剧情纲要.md)，含完整结局与剧透。
  - [卷纲（含新终局候选）](03-剧情/卷纲/卷大纲.md) · [章纲目录及历史稿](03-剧情/章大纲/) · [第8—15卷历史逐章参考](03-剧情/卷纲/逐章分配/) · [十五卷迁移说明](03-剧情/卷纲/十五卷重排与迁移说明.md) · [卷纲与章纲使用说明](03-剧情/卷纲/卷大纲.md#卷次导航)
- [04-文风/](04-文风/) — 文风与叙事总规范 V1.0、文风指纹、文学参考、原创范例与去AI味负面清单
- [05-写作计划/](05-写作计划/) — 章节简写、只读生成的章节索引、任务卡与写作执行计划
- [第一至十卷精简版阅读与听书目录](06-正文-精简版/README.md)：分章 Markdown、单章 TXT 与整卷听书 TXT（正文待终审）。
- 旧稿仅从主分支移除：[旧 Markdown](https://github.com/yuqiangdede/The-Last-Watch/tree/0017746f90e44077519fe46dbab197ab14ac89b2/06-%E6%AD%A3%E6%96%87)、[旧 TXT](https://github.com/yuqiangdede/The-Last-Watch/tree/0017746f90e44077519fe46dbab197ab14ac89b2/06-%E6%AD%A3%E6%96%87-TXT)可在 Git 历史回看。
- [07-创作记忆/](07-创作记忆/) — 动态事实账本（人物实时状态、时间线、伏笔兑现）
  - 现存事实补记：[第一卷开篇](07-创作记忆/第一卷开篇动态事实.md)、[第三卷精简版](07-创作记忆/第三卷精简版动态补记.md)。原总账及人工复核文件未在现行分支，不新建或代填作者记录。
- [08-审稿/](08-审稿/) — 章节审稿与质检标准（前置核查、写后8项质检）、单章质检报告与设定冲突稽核

## 辅助文件

第一至十卷压缩前的正文及 TXT 已从现行目录清理，仍可按历史提交追溯；旧摘要和文风视图不代表现行稿。
- `辅助文件/02-写作计划.json` — 机器可读调度状态核心
- `辅助文件/03-文风基准.md` — 从 `04-文风/` 提取的上下文锚点
- `辅助文件/99-章节摘要.md` — 逐章连贯性追踪摘要

## 小说专属配置与通用 Skill 解耦

本书现在由根目录 [`novel.project.json`](novel.project.json) 管理简写目标、编号章篇幅、插章豁免与候选地名/装备；项目专属人物、势力、章节剧情和写作锚点存于 [`04-文风/项目专属写作规则.md`](04-文风/项目专属写作规则.md) 以及原有 `01—09` 权威目录。通用 Skill 只包含方法、检查器与可复用规范，项目的第017/023/029章经验已归档至 `08-审稿/经验案例/`。配置方法见 [Skill 配置说明](.agents/skills/chinese-novelist/references/guides/project-config.md)。

## 正文生产引擎（Webnovel Writer v8 工作流融合）

本仓由 [novel-orchestrator](.agents/skills/novel-orchestrator/SKILL.md) 调度独立 Skill；对应章纲当前版本正式审核通过后，由 [v8 适配协议](.agents/skills/chinese-novelist/references/flows/webnovel-writer-v8-adapter.md) 完成十段带哈希备料、单章起草、七维正文审读与37项AI味专项、逐项改稿和事实核对。现有统一AI味专项、独立反方、世界观／人物账本和 MD/TXT 交付全部保留。

上游 [webnovel-writer v8](https://github.com/lingfengQAQ/webnovel-writer/tree/v8) 是依赖 DSH 的 Scriptor 工作台；本仓目前提供可独立运行的**流程适配**，并未自动安装其原生服务。备料工具：`python .agents/skills/chinese-novelist/scripts/make_webnovel_write_pack.py --project-dir . --chapter 39 --volume 第二卷`；仅生成 .novel-work/ 临时材料包，不代表作者审核已通过。

上例使用已有第039章任务卡，只用于验证材料打包；**不能据此重写已有正文**。以后新章须先建立必要任务卡、完成对应章纲并正式审核通过，才可作为写作输入。

## 正文 AI 式表达统计与朱雀交叉验证

正式正文的候选扫描 `scan_ai_tone.py` 默认附加离线的 [统计证据层](.agents/skills/chinese-novelist/scripts/novel_style_statistics.py)，标注句长变化、跨段重复、修饰词密度等可复核候选。多次 `--baseline` 可对照已定稿同类章节；只有明确使用 `--zhuque` 并设置 `MAKERS_MODELS_KEY` 才会上传正文到腾讯云。检测不能证明作者身份，也不自动改变质量评分或执行改稿。**简写/大纲继续只审剧情**。完整说明见 [统计与朱雀复核规则](.agents/skills/chinese-novelist/references/ai-tone/statistical-zhuque-review.md)，测试见 [test_novel_style_statistics.py](.agents/skills/chinese-novelist/scripts/test_novel_style_statistics.py)。

## 权威资料与冲突裁定

- 人物：`02-人物/` 的独立小传与 `02-人物/人物总表.md`；剧情：`03-剧情/全书主线.md` 和单文件卷纲；章节进度：`05-写作计划/章节规划总表.md` 与实际正文。
- 原20卷、18卷规划及旧审稿均为历史；新版以现行卷纲和迁移说明为准，旧审核不得继承。
- 冲突优先级：已写正文事实优先于旧摘要；同层级设定以可核实的最后一次有效修改为准；未写规划以最新已确认分卷细纲为准。不得因旧文件的更新时间较新就覆盖用户已明确确认的内容。

## 设定一致性维护（手动）

- 独立 Skill：[novel-setting-maintenance](.agents/skills/novel-setting-maintenance/SKILL.md)。用于世界观、人物小传、全书主线、单文件卷纲及其中全部逐卷细纲、**每卷一份的逐章章纲**、任务卡及动态事实账本的跨文档冲突清理。
- 正文、TXT及章节简写**只读不改**；章节规划总表只能从章纲生成。安全且有确认依据的旧设定允许最小修复；无法裁决的重大冲突交作者决定。**只手动执行，不配置定时计划，也不建PR。**
- 只读机械巡检（示例为旧二十卷基线；现行终局合册不由该脚本识别）：`python .agents/skills/novel-setting-maintenance/scripts/audit_setting_structure.py --project-dir . --expected-volumes 20 --check`；关键词证据可重复附加 `--term 人物或势力`。它只能提供结构/链接/版本元数据候选，**AI仍需逐份语义审查**。测试：`python -m unittest discover -s .agents/skills/novel-setting-maintenance/scripts -p "test_*.py"`。

## 全书三步创作进度表

- **旧基线和现行候选**：旧二十卷提速基线317章＋16篇独立插章；新终局章纲已设计，未取得正式审核或正文准入。第一至十卷精简稿为160章＋10篇插章，正文待终审；其余各卷的准入以阶段记录为准。新旧章号对照仍见各卷章纲，审稿历史保留。
- [按卷／按章创作阶段进度（Markdown）](05-写作计划/创作阶段进度.md)：20卷总览、现行章纲每篇编号章和不编号插章的**卷纲、章纲、正文**状态（历史简写仅留档），以及最新有证据的审核结果、评分和版本提示；这是唯一权威进度表，直接编辑。
- [阶段审核历史](05-写作计划/阶段审核记录.md)：追加式记录每次真实审核事件；[作者确认状态](05-写作计划/创作阶段状态确认.md) 与 [正文审核进行中](05-写作计划/正文审核进行中.md) 分开记录，避免把流程确认冒充正式审核。
- [章节最终审核总表（Markdown）](08-审稿/正文审核/章节最终审核总表.md)：正文终审唯一权威记录，一篇一条当前结果，历史轮次保留在报告与阶段审核历史中。
- [novel-progress-ledger Skill](.agents/skills/novel-progress-ledger/SKILL.md)：写作、改稿、审核、换纲后直接更新上述 Markdown 表格；不生成 CSV/JSON，不依赖 Python 进度生成器或 TXT 导出脚本。正文MD为唯一源稿，TXT和合订本按规则直接编辑并逐字核对。

## Skill 模块与审核入口

现行总控：[novel-orchestrator](.agents/skills/novel-orchestrator/SKILL.md)。14个现行独立 Skill（含总控），原 chinese-novelist 为兼容转发和共享方法库，不算额外生产阶段。

| 功能 | Skill |
|---|---|
| 商业定位 | [novel-positioning](.agents/skills/novel-positioning/SKILL.md) |
| 世界观设计 | [novel-worldbuilding](.agents/skills/novel-worldbuilding/SKILL.md) |
| 人物小传 | [novel-character-design](.agents/skills/novel-character-design/SKILL.md) |
| 全书总纲设计及审核 | [novel-master-outline](.agents/skills/novel-master-outline/SKILL.md) |
| 卷纲撰写 | [novel-volume-writing](.agents/skills/novel-volume-writing/SKILL.md) |
| 卷纲审核 | [novel-volume-review](.agents/skills/novel-volume-review/SKILL.md) |
| 章纲撰写 | [novel-chapter-outline-writing](.agents/skills/novel-chapter-outline-writing/SKILL.md) |
| 章纲审核 | [novel-chapter-outline-review](.agents/skills/novel-chapter-outline-review/SKILL.md) |
| 正文撰写 | [novel-prose-writing](.agents/skills/novel-prose-writing/SKILL.md) |
| 正文审核 | [novel-prose-review](.agents/skills/novel-prose-review/SKILL.md) |
| 设定维护 | [novel-setting-maintenance](.agents/skills/novel-setting-maintenance/SKILL.md) |
| 进度管理 | [novel-progress-ledger](.agents/skills/novel-progress-ledger/SKILL.md) |
| 动态记忆维护 | [novel-memory-maintenance](.agents/skills/novel-memory-maintenance/SKILL.md) |

卷纲与总纲采用六大类36项，权重10/25/30/20/10/5；章纲权重20/25/25/25/4/1；均沿用85分和P级、版本、一致性门禁。正文七维与AI味37项、防御性写作专项独立，不混用评分。规划默认只审不改，正文沿用正收益修订协议。历史简写仅明确要求时复审，不作准入。

**相邻上游一致性一票打回**：卷纲对确认总纲、章纲对有效卷纲、正文对有效章纲。详见 [stage-consistency-gate.md](.agents/skills/chinese-novelist/references/guides/stage-consistency-gate.md)。确证实质偏离打回，无法确认上游暂缓，不以高分覆盖。

## 三步写作工作流（强制）

**卷纲撰写 → 卷纲审核通过 → 章纲撰写 → 章纲审核通过 → 正文撰写 → 正文审核 → 定稿与回写。** 全书总纲为卷纲依据；当前有效上游审核通过证据是新写作硬门禁，详见 [stage-entry-gate.md](.agents/skills/chinese-novelist/references/guides/stage-entry-gate.md)。缺项、未通过、过期或待核的目标禁止起草新稿（含草稿）。历史简写保留，不作正式写作、审核或交付前置。

## 章纲单一来源与生成规则

- `03-剧情/卷纲/卷大纲.md` 是唯一卷纲文件，维护各卷主题、阶段目标及逐卷细纲；`03-剧情/章大纲/` 每卷维护一份章纲，逐章概要、章数、标题与规划状态只在对应卷文件中维护。
- `05-写作计划/章节规划总表.md` 为**只读生成索引**，禁止手动改动。每次改动章大纲后运行 `python .agents/skills/chinese-novelist/scripts/build_chapter_index.py --project-dir .`，再运行同命令加 `--check` 校验一致性。
- 写作必须遵循 **卷纲 → 章纲 → 正文**，直接跨阶段时须先补齐并正式审核通过相应上游，不能只提醒后继续；已写正文事实优先于旧概要，但应修正章大纲后再生成索引；不得把索引反向覆盖章大纲。

## 任务卡与章节简写目录规则

- `05-写作计划/章节任务卡/`：编号章节与不编号插章的具体执行任务卡。
- `05-写作计划/关键情节任务卡/`：跨章重大事件、战役及剧情转折的专项任务卡。
- `05-写作计划/关键角色任务卡/`：跨卷角色成长与关键人物弧光的计划卡；人物事实仍以 `02-人物/` 为准。
- `05-写作计划/章节简写/第NN卷/`：历史章节与插章简写归档；现行正文直接对照已通过章纲，不再新设简写前置。

## 2026-11-06 合卷工程结论

- 该次历史合卷采用十五卷结构；此后曾扩为二十卷；现行终局暂列23卷，历史合卷记录见 Git 历史。
- **未完成事项明确保留**：合并后的标题元数据与TXT整卷合订本仍须按纯文本文件逐项核对；创作进度已改为 Markdown 手工维护，不再存在 MD/CSV 自动进度镜像。合卷脚本 `scripts/complete_volume_merge.py` 属于一次性历史工程工具，未在本轮执行。
- **质量门禁未冒充通过**：原7—10卷的旧评分只有历史效力，当时新7、新8卷纲、章纲、66篇简写及34篇旧正文曾待复核；上述旧稿状态不继承现行流程；历史简写若专项复审沿用80分，不影响现行正文准入。


## 专项规划（现行，旧版本见Git历史）

[极南八项设定](01-世界观/极南封印与引导失效-设计提案.md) · [长期对手与能力兑现](03-剧情/长期对手与陈渡能力兑现-设计提案.md) · [三线伏笔回收](03-剧情/极南三线伏笔回收表.md) · [二十卷时间轴](03-剧情/二十卷时间轴与连续性校验.md)。新增机制、人物、日期待作者确认；旧章纲不提前准入。

- [第二十四轮全书一致性修订记录](08-审稿/卷纲审核/2026-11-29-第二十四轮全书情节一致性修订记录.md)；[跨卷资源与产业账本](03-剧情/卷纲/陈渡跨卷资源与产业账本.md)。原629/51为该历史轮次预算，现行提速候选317/16。最新审核结论见 [创作阶段进度](05-写作计划/创作阶段进度.md)；本轮新版卷纲、章纲均待审，正文准入暂停。

### 现行篇幅规则（2026-12-01）

本书取消编号章硬性最低字数；常规章建议2500—4000汉字，短节奏章1800—2500，高潮章3500—6000。6000仅作偏长提示，插章不限字数。以叙事完整性与阅读体验为准，不因字数阻断交付或强制扩写。见 [项目配置](novel.project.json) 与 [项目专属写作规则](04-文风/项目专属写作规则.md)。

## 修订记录

- 2026-12-06 10:08:44 +08:00｜消除首页对现行卷数的双重说法；前15卷不是逐字未改；修复已失效导航；用实存事实记录替换两个失效入口。依据：现行卷章纲或已存精简正文与作者锁定决定。状态：一致性同步，不授予写作准入。
