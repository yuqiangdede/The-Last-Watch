---
name: novel-chapter-outline-writing
description: 撰写或按授权修订章纲、逐章规划及插章章纲
---

# novel-chapter-outline-writing

先读取项目 AGENTS.md、novel.project.json（存在时）及[公共创作裁决](../chinese-novelist/shared-policy.md)；只加载本任务需要的权威材料。不得覆盖作者锁定事实或扩大授权。
再读取[规划共享规范](../chinese-novelist/shared-planning.md)和[多轴命运交织写作法](../chinese-novelist/references/guides/multi-axis-destiny-writing.md)的对应部分。
先执行[stage-entry-gate.md](../chinese-novelist/references/guides/stage-entry-gate.md)：目标卷当前有效卷纲有正式通过证据，否则阻断。每卷一份章纲，编号章与插章同卷归档。每章默认三至五句话，具体写本章目标、事件、冲突、人物选择与结果、必要代价及承接；避免抽象主题、任务清单和流水账。结合[hook-techniques.md](../chinese-novelist/references/guides/hook-techniques.md)、[webnovel-hook-design.md](../chinese-novelist/references/guides/webnovel-hook-design.md)、[narrative-causality-reader.md](../chinese-novelist/references/guides/narrative-causality-reader.md)安排悬念、进展、回报和变化，不要求机械断章或每章打脸。逐篇核对卷纲核心事件、人物动机、时序、伏笔、插章收益与章数；合理细化允许，不重构作者锁定情节。写入后维护派生章节索引（项目若有）与下游影响清单，调用 [章纲审核](../novel-chapter-outline-review/SKILL.md)。不另写强制简写。正式写入或完成审核后联动 [进度台账](../novel-progress-ledger/SKILL.md)；用户明确只读时不写入。

整卷创作沿用既有卷文件，依次组织本卷总体规划、覆盖全部篇目的章段分布、逐章纲要。总体规划和章段继承有效卷纲的预算、核心事件与顺序；逐篇仅列编号或插章位置、标题和三至五句具体故事，不强加重复字段。兼顾娱乐、人物欲望、实际回报与连续性；轻微逻辑问题自然消化，不增加低价值手续或解释。完成一卷后立即按章纲审核 Skill 独立审核并迭代；首次审核低于85分时逐轮修复并复审，达到85分且满足验收门禁即停止；三轮修复后仍低于85分即停止并继续下一卷，五轮为绝对上限。保留综合质量最佳且无新增重大矛盾的受审版本，未通过篇目仍不得写正文。不改冻结卷纲。

## 成稿组织：一书一份卷纲，每卷一份章纲

- 成稿在项目指定的路径维护。未配置时，《崖边戍卒》这类目录布局用 03-剧情/卷纲/卷大纲.md 作为全书唯一卷纲；所有分卷目标、章段、高潮、卷间承接、终局规划及需要的通读梗概均写入同一文件。单卷修改也直接修改本文件的相应卷节；不新建每卷的卷纲、逐章分配副本、TXT卷纲镜像或另一份通读卷纲。
- 逐章事件只在章纲管理：03-剧情/章大纲/第NN卷.md，每卷一份，编号及非编号插章放回对应卷，不用跨卷合册，不在章纲目录并列正式稿、旧版和新版。跨卷方案是临时设计，获采用后归并到那一份卷纲并同步受影响的分卷章纲；被替换的稿由版本历史保留，不作为现行入口。
- 规划支持材料、已定世界规则、人物主档、创作进度及审稿记录不是第二份卷纲。改动后检查两类源稿、交叉引用及生成索引；候选必须显式标出待审，文件归并不继承旧审核，不开启下游写作权限。
