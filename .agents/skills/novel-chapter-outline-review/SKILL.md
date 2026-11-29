---
name: novel-chapter-outline-review
description: 审核或复审单章、连续章、整卷章纲，默认只审不改
---

# novel-chapter-outline-review

先读取项目 AGENTS.md、novel.project.json（存在时）及[公共创作裁决](../chinese-novelist/shared-policy.md)；只加载本任务需要的权威材料。不得覆盖作者锁定事实或扩大授权。
加载[统一审核与证据规则](../chinese-novelist/shared-review.md)、[上游一致性硬门禁](../chinese-novelist/references/guides/stage-consistency-gate.md)。每轮从当前原稿和权威材料重新取证，不沿用旧分。
加载[六大类36项原表](../chinese-novelist/references/guides/outline-review.md)、[规划审核执行模板](../chinese-novelist/references/guides/review-prompt-02-volume-chapter-outline.md)；选择章纲口径。六类权重：逻辑20、人物25、商业娱乐25、结构节奏25、文学世界观4、影视传播1。85分、P级和证据规则不变。逐篇对照有效卷纲，检查开篇抓手、剧情净推进、人物行动与知情、事件因果、情绪回报、章间连续性、钩子和插章位置；整卷不得抽样。输出36项、折算、逐章证据矩阵及问题优先级、真实反方/降级说明、应保留内容及准入结论。默认只审不改；授权修改调用章纲撰写并对新版本复审。不存在强制简写阶段；通过对应章纲才能直接写正文。不审正文措辞及37项。正式写入或完成审核后联动 [进度台账](../novel-progress-ledger/SKILL.md)；用户明确只读时不写入。
