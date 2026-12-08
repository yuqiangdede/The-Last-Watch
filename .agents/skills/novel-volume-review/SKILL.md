---
name: novel-volume-review
description: 审核或复审全书卷纲、单卷卷纲，默认只审不改
---

# novel-volume-review

先读取项目 AGENTS.md、novel.project.json（存在时）及[公共创作裁决](../chinese-novelist/shared-policy.md)；只加载本任务需要的权威材料。不得覆盖作者锁定事实或扩大授权。
加载[统一审核与证据规则](../chinese-novelist/shared-review.md)、[上游一致性硬门禁](../chinese-novelist/references/guides/stage-consistency-gate.md)。每轮从当前原稿和权威材料重新取证，不沿用旧分。
加载[六大类36项原表](../chinese-novelist/references/guides/outline-review.md)和[规划审核执行模板](../chinese-novelist/references/guides/review-prompt-02-volume-chapter-outline.md)，选择卷纲口径，不套章纲权重。六类权重：逻辑10、人物25、商业娱乐30、结构节奏20、文学世界观10、影视传播5。85分退出标准、无未解决P0或实质P1、版本、就绪度及一致性均按原表。
实读目标卷纲和确认总纲及必要人物、世界规则、相邻卷；全书审逐卷覆盖。重点看读者期待、主角主动性、人物独立命运、独立故事与高潮、情绪回报、阶段成长、重复套路、跨卷因果和伏笔。执行七种审阅视角及真实独立反方/明确降级；给出36项、折算、证据、P级、最多10条高价值修法和应保留设计。只审不改；作者授权后调用卷纲撰写模块修订，再针对新版本独立复审。不套正文37项。正式写入或完成审核后联动 [进度台账](../novel-progress-ledger/SKILL.md)；用户明确只读时不写入。

**程序化剧情为优先必查专项**：按 [统一专项规范](../chinese-novelist/references/guides/outline-review.md#程序化剧情专项卷纲章纲审核必查优先处理) 逐卷检查主要事件、高潮与跨卷重复模式；低价值手续、协调、等待、任务流水线和用流程替代胜负的情节优先建议删除、压缩、合并或重构。报告单列专项证据、删减测试、P级和后续风险；严重损害追读的结构性问题按既有P1/P0阻断，不新增分表或权重。保留真正有戏剧价值的职业过程和情感慢戏。

**防御性写作逐卷必查**：按[删句测试和权力案例](../chinese-novelist/references/guides/outline-review.md#防御性写作卷纲逐卷必查)处理预先免责、权限复述和替人物申辩。先查实际情节是否已经说明，复核授权、撤权与后果仍能接上；不按否定词计数，不增加一套评分。
