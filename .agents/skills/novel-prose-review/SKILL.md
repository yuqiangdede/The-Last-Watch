---
name: novel-prose-review
description: 正式正文审核、去AI味、防御性写作、复审及授权修订
---

# novel-prose-review

先读取项目 AGENTS.md、novel.project.json（存在时）及[公共创作裁决](../chinese-novelist/shared-policy.md)；只加载本任务需要的权威材料。不得覆盖作者锁定事实或扩大授权。
加载[统一审核与证据规则](../chinese-novelist/shared-review.md)、[上游一致性硬门禁](../chinese-novelist/references/guides/stage-consistency-gate.md)。每轮从当前原稿和权威材料重新取证，不沿用旧分。
加载[正文默认执行模板](../chinese-novelist/references/guides/chapter-review-default.md)、[review-prompt-04-chapter-prose.md](../chinese-novelist/references/guides/review-prompt-04-chapter-prose.md)、[唯一七维质量协议](../chinese-novelist/references/guides/review-core.md)、[AI味37项原表](../chinese-novelist/references/guides/ai-style-37-checks.md)、[防御性写作专项](../chinese-novelist/references/guides/defensive-writing-review.md)、[change-benefit-gate.md](../chinese-novelist/references/guides/change-benefit-gate.md)。**AI味与防御性写作是最高审核重点**，逐段逐对白整场核实十类线索、32—37项尤其33，META-01同轮必查；不得以关键词代替语义反证。七维评分、AI味非数值专项、上游一致性、工程结果分开；无真实独立Agent须明示单模型反证。历史G1—G4、朱雀、统计按疑点取证，不重复评分。逐章实读，记录原文、证据、反证、P级、修法与复验；只读按当次要求，其他主动正文审核按原协议最多五次正收益修改，重大剧情变更交作者。对比有效章纲而非历史简写，核验实际MD/TXT/合订本（适用时）与终审记录。通过后调用 [动态记忆维护](../novel-memory-maintenance/SKILL.md)。正式写入或完成审核后联动 [进度台账](../novel-progress-ledger/SKILL.md)；用户明确只读时不写入。
