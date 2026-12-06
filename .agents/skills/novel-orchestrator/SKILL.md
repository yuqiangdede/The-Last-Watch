---
name: novel-orchestrator
description: 小说创作总控；识别意图、调度独立 Skill、控制上游准入、跨阶段交付
---

# novel-orchestrator

## 成稿组织：一书一份卷纲，每卷一份章纲

- 成稿在项目指定的路径维护。未配置时，《崖边戍卒》这类目录布局用 03-剧情/卷纲/卷大纲.md 作为全书唯一卷纲；所有分卷目标、章段、高潮、卷间承接、终局规划及需要的通读梗概均写入同一文件。单卷修改也直接修改本文件的相应卷节；不新建每卷的卷纲、逐章分配副本、TXT卷纲镜像或另一份通读卷纲。
- 逐章事件只在章纲管理：03-剧情/章大纲/第NN卷.md，每卷一份，编号及非编号插章放回对应卷，不用跨卷合册，不在章纲目录并列正式稿、旧版和新版。跨卷方案是临时设计，获采用后归并到那一份卷纲并同步受影响的分卷章纲；被替换的稿由版本历史保留，不作为现行入口。
- 规划支持材料、已定世界规则、人物主档、创作进度及审稿记录不是第二份卷纲。改动后检查两类源稿、交叉引用及生成索引；候选必须显式标出待审，文件归并不继承旧审核，不开启下游写作权限。

## 调度原则
先读取项目 AGENTS.md、novel.project.json（存在时）及[公共创作裁决](../chinese-novelist/shared-policy.md)；只加载本任务需要的权威材料。不得覆盖作者锁定事实或扩大授权。
当前任务按下表只选择对应 Skill；混合任务按依赖顺序执行，不同时加载全部方法库。旧 chinese-novelist 入口仅作兼容转发。完整生命周期和滚动规划见[规划共享规范](../chinese-novelist/shared-planning.md)，现行六步闭环为卷纲撰写→审核通过→章纲撰写→审核通过→正文撰写→审核。立项依次完成商业定位、世界观、人物小传、总纲；已有项目只补必要缺口。新写章纲须卷纲当前版本通过，新写正文须对应章纲当前版本通过；禁止先写下游再补审核。审核无授权时规划不改；正文按原正收益协议。批量按实际目标逐篇核验；不冒充独立 Agent、全量覆盖或提交。历史简写仅明确要求时加载[历史简写维护](../chinese-novelist/historical-brief.md)。

| 任务 | 独立 Skill |
|---|---|
| 商业定位 | [novel-positioning](../novel-positioning/SKILL.md) |
| 世界观设计 | [novel-worldbuilding](../novel-worldbuilding/SKILL.md) |
| 人物小传 | [novel-character-design](../novel-character-design/SKILL.md) |
| 全书总纲设计及审核 | [novel-master-outline](../novel-master-outline/SKILL.md) |
| 卷纲撰写 | [novel-volume-writing](../novel-volume-writing/SKILL.md) |
| 卷纲审核 | [novel-volume-review](../novel-volume-review/SKILL.md) |
| 章纲撰写 | [novel-chapter-outline-writing](../novel-chapter-outline-writing/SKILL.md) |
| 章纲审核 | [novel-chapter-outline-review](../novel-chapter-outline-review/SKILL.md) |
| 正文撰写 | [novel-prose-writing](../novel-prose-writing/SKILL.md) |
| 正文审核 | [novel-prose-review](../novel-prose-review/SKILL.md) |
| 设定维护 | [novel-setting-maintenance](../novel-setting-maintenance/SKILL.md) |
| 进度管理 | [novel-progress-ledger](../novel-progress-ledger/SKILL.md) |
| 动态记忆维护 | [novel-memory-maintenance](../novel-memory-maintenance/SKILL.md) |

用户只说“审核第N章”默认定位正式正文；明确“审核章纲/卷纲”走对应独立 Skill。全书总纲审核用 master-outline 模块。进度查询走 ledger；设定清理走 setting-maintenance；事实回写走 memory-maintenance。写作、审稿、设定维护彼此不越权。
