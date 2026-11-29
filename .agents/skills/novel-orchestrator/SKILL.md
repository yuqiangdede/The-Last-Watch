---
name: novel-orchestrator
description: 小说创作总控；识别意图、调度独立 Skill、控制上游准入、跨阶段交付
---

# novel-orchestrator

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
