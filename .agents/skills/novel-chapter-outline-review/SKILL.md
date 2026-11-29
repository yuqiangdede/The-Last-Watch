---
name: novel-chapter-outline-review
description: 审核或复审单章、连续章、整卷章纲，默认只审不改
---

# novel-chapter-outline-review

先读取项目 AGENTS.md、novel.project.json（存在时）及[公共创作裁决](../chinese-novelist/shared-policy.md)；只加载本任务需要的权威材料。不得覆盖作者锁定事实或扩大授权。
加载[统一审核与证据规则](../chinese-novelist/shared-review.md)、[上游一致性硬门禁](../chinese-novelist/references/guides/stage-consistency-gate.md)。每轮从当前原稿和权威材料重新取证，不沿用旧分。
加载[六大类36项原表](../chinese-novelist/references/guides/outline-review.md)、[规划审核执行模板](../chinese-novelist/references/guides/review-prompt-02-volume-chapter-outline.md)；选择章纲口径。六类权重：逻辑20、人物25、商业娱乐25、结构节奏25、文学世界观4、影视传播1。85分、P级和证据规则不变。逐篇对照有效卷纲，检查开篇抓手、剧情净推进、人物行动与知情、事件因果、情绪回报、章间连续性、钩子和插章位置；整卷不得抽样。输出36项、折算、逐章证据矩阵及问题优先级、真实反方/降级说明、应保留内容及准入结论。默认只审不改；授权修改调用章纲撰写并对新版本复审。不存在强制简写阶段；通过对应章纲才能直接写正文。不审正文措辞及37项。正式写入或完成审核后联动 [进度台账](../novel-progress-ledger/SKILL.md)；用户明确只读时不写入。

整卷创作任务且作者授权修订时：完成全卷初稿后立即独立审核。首次达到85且无阻断项时，按净收益执行至多一轮定点优化并最终复核；若优化损害已达标版本则回滚。首次未达标时按P0、P1及有明显收益的P2定点修复，每轮重审完整当前稿，最多十轮；任一轮满足85、无未解决P0/P1和一致性、版本及完整性门禁即停止。十轮仍未通过则保留质量最高且无新增重大矛盾的版本，记录各轮评分、遗留问题和根因，停止该轮修复并报告；作者明确允许时可以继续下一卷，未通过状态和正文准入门禁不变。不得为追分或轻微逻辑问题增加低价值内容；每轮真实评分和证据按项目记录机制归档。本机制仅适用于章纲，不扩展至卷纲或正文。
