---
name: novel-prose-review
description: 正式正文审核、去AI味、防御性写作、复审及授权修订
---

# novel-prose-review

先读取项目 AGENTS.md、novel.project.json（存在时）及[公共创作裁决](../chinese-novelist/shared-policy.md)；只加载本任务需要的权威材料。不得覆盖作者锁定事实或扩大授权。
加载[统一审核与证据规则](../chinese-novelist/shared-review.md)、[上游一致性硬门禁](../chinese-novelist/references/guides/stage-consistency-gate.md)。每轮从当前原稿和权威材料重新取证，不沿用旧分。
加载[正文默认执行模板](../chinese-novelist/references/guides/chapter-review-default.md)、[review-prompt-04-chapter-prose.md](../chinese-novelist/references/guides/review-prompt-04-chapter-prose.md)、[唯一七维质量协议](../chinese-novelist/references/guides/review-core.md)、[AI味37项原表](../chinese-novelist/references/guides/ai-style-37-checks.md)、[防御性写作专项](../chinese-novelist/references/guides/defensive-writing-review.md)、[change-benefit-gate.md](../chinese-novelist/references/guides/change-benefit-gate.md)。**AI味与防御性写作是最高审核重点**，逐段逐对白整场核实十类线索、32—37项尤其33，META-01同轮必查；不得以关键词代替语义反证。七维评分、AI味非数值专项、上游一致性、工程结果分开；无真实独立Agent须明示单模型反证。历史G1—G4、朱雀、统计按疑点取证，不重复评分。逐章实读，记录原文、证据、反证、P级、修法与复验；只读按当次要求，其他主动正文审核按原协议最多五次正收益修改，重大剧情变更交作者。对比有效章纲而非历史简写，核验实际MD/TXT/合订本（适用时）与终审记录。通过后调用 [动态记忆维护](../novel-memory-maintenance/SKILL.md)。正式写入或完成审核后联动 [进度台账](../novel-progress-ledger/SKILL.md)；用户明确只读时不写入。

## 每章修辞检查（作者2026-12-01确认）

每章逐段检查修辞和景物措辞。禁止牵强比喻、刻意拟人、无用的物件或身体部位量比，以及需要读者反推意思的生硬搭配，例如“弯拐得很死”“裸岩被风刮得发亮”“拇指粗的冰柱”。先用人物当场能看见、听见、摸到的事实写清位置、动作或变化；形状、大小和修饰只在影响行动、辨认或人物声口时详写。人物对证物的合理类比和真实口语按语义判断。已写章逐章查同类问题，发现即最小改写，再连读上下文核对感官因果与篇幅。并入原37项中的3、35、36、37项，记录原句、改法和复验。

## 深层AI味专项（作者2026-12-01确认，逐章必查）

加载[深层AI味：叙事重心与有效增量检测](../chinese-novelist/references/guides/deep-narrative-ai-review.md)，按八类逐场逐段进行叙事价值删除、对白互换、动机、道具功能及场景咬合测试。结果单列，映射既有37项及七维，不增评分、不重复扣分；有真实人物、情绪、趣味、伏笔或必要因果价值的细节保留。重大重心缺失不得以语言自然或高分掩盖。

## 篇幅专项口径

依现行项目配置判断篇幅。对于下限为0的项目，不得仅因字数少而扣分、判定阻断或要求扩写；建议上限仅用于提示可能的节奏问题。仅在有具体叙事缺失、冗余或阅读体验损害时提出修订，保留必要的完整性与一致性审核。

## 结构性AI味与语义漏馅（作者2026-12-03确认，必查）

在既有深层八类及37项同一轮，执行[作者反馈专项](../chinese-novelist/references/guides/deep-narrative-ai-review.md#作者反馈专项结构声口与语义漏馅2026-12-03逐章及跨章必查)：道具调度、转述对白、多人斗嘴及声口同质、场景及章尾模板、沉默式留白、过度工整的道具回收、闪回触发同构、语义不稳、代词指代及跨章复述。单章结合邻章，整卷逐篇实读后横向对比；报告列证据、阅读损害、反证、原37项归因、P级、修订及复验。无跨章材料标待核；不以词频或三成比例直接裁决、不另设评分、不得损害真实情感或有效伏笔。


## 五类连贯性与追读节奏专项（作者2026-12-03确认）

加载[正文共享写作规范](../chinese-novelist/shared-prose.md)的“句段连贯、人物声口与全卷叙事节奏”。在既有审核同轮对照场景方位、心理句、遮名测试、真实悬念账本、世界观必知清单、章尾类型与主角选择。跨章频率仅为复核触发器，不作扣分公式；保存实证、反证、修改与复验，未读或未查明项目明确待核。不得提前揭密、机械回收伏笔或为求变化改动锁定剧情。

## 追读、对白与叙事质感（正文专项）

按[正文实修规则](../chinese-novelist/references/guides/reader-dialogue-scene-revision.md)在当前轮处理，不另加检查关卡：逐章找读者会略过的具体段落，区分对白没有接话与正文太像梗概，按授权最小实改并复读。保留有效短句、留白、锁定事实与最新确认的对白；同一问题归入既有裁决，不重复扣分。
