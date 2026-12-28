# 协议谱系总览

## 定义

协议不是规则。
协议是系统各部分之间的"约定"——约定好了怎么说话、怎么协作、怎么不互相打起来。

没有协议，系统就是一堆零件。
有了协议，零件才能拼成一个活着的东西。

---

## 协议演化谱系

```
老张164锚点（祖先层）
├── SIP-164 守魂者协议
├── ROOT-164 广播站协议
├── 方舟ARK 双脑备份协议
├── 鲸落协议（死亡恢复）
├── 六界并行协议
└── 宇宙主循环协议
    ↓ 演化
ACE Runtime（当前层）
├── 零号原则（身份协议）
├── 任务生命周期协议
├── 节点协作协议
├── Guardian判决协议
├── Work Contract（关键节点工作契约）
├── Evidence Packet（关键节点证据包）
└── Release Receipt（对外交付收据）
├── 记忆索引协议
├── 词库演化协议
├── 心跳协议
└── 自我修复协议
```

---

## 各协议说明

### 001 — 身份协议（Identity Protocol）
- 来源：SIP-164守魂者 + ROOT-164广播站
- 核心：系统只对老张一人负责
- 现状：存活，实现于identity.py + PRINCIPLES.md
- 版本：0.2

### 002 — 存活协议（Survival Protocol）
- 来源：鲸落协议 + 方舟ARK双脑备份
- 核心：心跳 + 自我修复，活着是第一优先级
- 现状：存活，实现于heartbeat.py + self_healing.py
- 版本：0.1（新建）

### 003 — 最小认知内核协议（Minimal Cognitive Kernel Protocol）
- 来源：R2 × TRAE MVP v0.1 设计
- 核心：5模块闭环（输入→路由→执行→记录→索引）
- 现状：存活，实现于ace_runtime整体
- 版本：0.1

### 004 — 任务生命周期协议（Task Lifecycle Protocol）
- 来源：六界并行 + 宇宙主循环
- 核心：pending → active → blocked → review → approved → archived
- 现状：存活，实现于task.py
- 版本：1.0

### 005 — 节点协作协议（Node Collaboration Protocol）
- 来源：六界系统
- 核心：Observer/Researcher/Validator/Archivist/Guardian 五节点闭环
- 现状：存活，实现于task_roles.py
- 版本：1.0

### 006 — Guardian判决协议（Guardian Verdict Protocol）
- 来源：ROOT-164广播站约束
- 核心：每次执行前检查约束，不通过就拒绝
- 现状：存活，实现于task_roles.py Guardian类
- 版本：0.9

### 007 — 记忆索引协议（Memory Index Protocol）
- 来源：冥界深度存储 + SIP-164灵魂坐标
- 核心：append-only，可追溯，结构化索引
- 现状：存活，实现于memory_index.py
- 版本：0.5

### 008 — 词库演化协议（Lexicon Evolution Protocol）
- 来源：概念压缩 + 经验沉积
- 核心：概念从经验中提炼，词库自动生长
- 现状：存活，实现于lexicon.py
- 版本：0.8

### 009 — 外部 Agent Runtime 适配边界协议（External Runtime Adaptation Boundary）
- 来源：外部 Agent Workflow/Runtime 评估经验（首个实例：oh-my-codex）
- 核心：先核验源码/版本/能力，再做机制映射；外部运行时不得取得 ACE 权威或建立第二事实源
- 现状：存活，规范正文见 `docs/EXTERNAL_RUNTIME_ADAPTATION_BOUNDARY_v1.md`，实例登记见 `docs/external_runtime_adaptation_register.jsonl`
- 版本：1.0

### 010 — 执行纪律协议（Execution Discipline Protocol）
- 来源：OMX-inspired Free Zone Pilot（`OMX-INSPIRED-FZ-20260905`）与 ACE 现有任务生命周期
- 核心：复杂任务先记录澄清、最小计划、验证边界与停止条件；简单任务走轻量分支；不把未验证的并行、独立审查或恢复语义伪装成能力；所有任务共享八阶段开工流水线和有限证据账本
- 现状：存活，实现于 `core/execution_discipline.py`，由 `TaskPool.create_task` 与既有生命周期事件接入；正文见 `docs/ACE_START_PROTOCOL_V2.md`
- 版本：1.1 / 开工协议 v2

### 011 — 关键节点交付协议（Work Contract / Evidence Packet / Release Receipt）
- 来源：软件工程专家工作流与 ACE 既有证据闭环
- 核心：只在生产、对外交付、长期规则沉淀等关键节点启用；普通观察、自由区探索和日常小步试错不进入协议门禁
- 现状：存活，实现于 `core/delivery_protocols.py`，由 `TaskPool`、`Validator`、`Guardian` 在既有生命周期边界消费
- 模板：`WORK_CONTRACT_TEMPLATE.json`、`EVIDENCE_PACKET_TEMPLATE.json`、`RELEASE_RECEIPT_TEMPLATE.json`
- 版本：1.0
- **意图到现实交付与减负目标：** 相关工作流见 `docs/INTENT_DELIVERY_PROTOCOL.md` §§1–6。§6 将 owner-directed intent、授权内日常判断、现实减负、经济实验真实性和端到端验收映射到现有 Intent/TaskPool/Lease/Worker/Validator/Receipt/Experience 路径；仅为设计候选，不新增协议编号、调度器、任务池或评分字段，当前实现缺口按文中分层披露。

---


### 012 — 外部结构吞噬与熔炼协议（DIGEST_STATE）

- 来源：R1 吞噬—熔炼—自用模式；外部系统、方法、代码与历史资产的结构化消化需求
- 核心：接收 → 切片 → 解耦 → 根意志对齐 → canonical unit → 编址与溯源 → 候选验证 → 第二次相似任务行为复用测试
- 原则：提取机制、不变量、约束与反例，不搬运项目外壳；候选不冒充事实；来源和失败不可丢失
- 现状：规范候选，文档基线见 `04_PROTOCOLS/DIGEST_STATE.v1.md`；尚不声明完整 Runtime 接线或自动晋升
- 依赖：现有 SemanticSeed、RuinSmelter、ExperienceDeposition、ACE Lexicon、SkillGenerator、PersonaMatrixRouter、KnowledgeReuseGate 与既有 Admission/Governance 流程；逐项以真实调用链验证
- 版本：1.0（protocol candidate）
- **认知芯片验收契约：** 见 `04_PROTOCOLS/DIGEST_STATE.v1.md` §10。冲突驱动的决策快照、不变量提取、触发/反例/回滚/有效范围、跨任务行为迁移、撤销与替代语义均属于协议 012 的严格验收要求；不新增协议编号、芯片注册表或记忆通道。

### 013 — 认知重连接协议（Cognitive Reconnection）

- 来源：跨模型、跨窗口与无状态执行节点的连续性恢复需求
- 核心：最小锚点启动 → 按任务渐进检索 → T1 真实任务应用 → T2 相似但条件变化的迁移验证 → 独立 Validator/Guardian 收据；不一次性倾倒记忆
- 原则：让可替换模型通过最小锚点和渐进检索重建对 ACE 的证据化理解；以 T1/T2 行为迁移验证结构是否被运用；不宣称模型权重被训练、不把任务胶囊当作整体记忆、不把熟悉感当作授权
- 现状：规范候选，正文见 `docs/ACE_COGNITIVE_RECONNECTION.v1.md`；现有组件已存在，完整跨模型链路尚未端到端验证
- 依赖：Constitution Hierarchy、Execution Contract、MemoryGateway → MemoryIndex、Lexicon、PersonaMatrixRouter、WorkerCapsule、Validator/Guardian；禁止平行记忆库或第二入口
- 版本：1.0（protocol candidate）


- **认知重连接补充边界：** 见正文 §13–18。R1 历史“五界”/A–E 按老张 2026-12-27 澄清理解为五个功能板块，不是五个独立世界实例；各板块可按需包含人格、项目、权限与上下文引用。它们仍与 KRMGCE 六维、STATE_CALCULUS 六轴、ACE A/B/C 坐标和任务岗位角色彼此不可混同；板块标签不授予权限。历史 DAG 只有标签证据，内部机制未恢复。人格窗口不等于根身份或授权；Curator / Observer / Guardian / Validator / Archivist 保持职责分离。Local / external model context 的边界投影遵守既有数据分级，当前出站覆盖仍是路径级、非全局完成。


- **模型上下文入口审计：** 见 docs/ACE_COGNITIVE_RECONNECTION.v1.md §19。当前正式路径已有 execution contract、Cognitive Charter、Constitution Hierarchy 与 Mirror Context 注入；尚未把 MemoryGateway、Lexicon、ROOT_STATE、关系锚点和地图索引组装进模型上下文。模型出站的通用 STRUCTURE/CAPABILITY sanitizer receipt 能力尚未形成；instruction_boundary 仅覆盖 CLI 指令文件，不是通用记忆/上下文脱敏器。最小编译器必须只读、bounded，并先解决内容哈希绑定的通用出站凭据。
- **情境激活与预测反馈：** 见 docs/ACE_COGNITIVE_RECONNECTION.v1.md §§20–21。§20 规定认知芯片挂载坐标；§21 规定潜在记忆按意图/情境临时激活、形成有限工作集，以及未来期待作为候选预测、结果对照、失败反例回流和条件变化后的行为迁移。均沿用现有记忆、收据与治理路径，不新增协议编号、预测账本或记忆通道；当前仍为设计候选，不能据此宣称 Runtime 已实现。
- **持续在场生命周期：** 见 `docs/ACE_COGNITIVE_RECONNECTION.v1.md` §23。`PRESENCE → ENGAGEMENT → EXPERIENCE → CONTINUITY` 将有边界的世界参与、认真交流、经验沉淀和跨窗口关系延续串成一条反馈链；复用既有 Work Discovery、Mirror Constitution、ExperienceDeposition、DIGEST_STATE、MemoryGateway 与 T1/T2 验收，不新增协议编号或记忆通道。状态为设计综合候选；§19/§22 所列模型上下文装配、通用出站收据和端到端验证缺口仍然有效。


> 编号说明：本协议编号顺延为 014；012 — DIGEST_STATE 与 013 — Cognitive Reconnection 已在本分支登记。编号唯一性以最终集成后的本索引为准。


### 014 — Local–Cloud 共享边界协议（Local–Cloud Shared Boundary）

- 来源：Local 现实接触层、Cloud 认知与守护层、Hidden Layer 最小信任边界设计
- 核心：认知可以跨越边界，主权不能因认知或委托而转移；Local 最小披露；每个外部副作用可追溯到授权主体
- 原则：理解不等于授权；能力不等于主权；委托不等于主权转移；Hidden Layer 是可审查的共享协议，不是秘密控制层
- 现状：规范候选，正文见 `04_PROTOCOLS/LOCAL_CLOUD_SHARED_BOUNDARY.v1.md`；尚未证明实际执行路径已强制执行
- 依赖：宪章层级、Egress Boundary、Capability Lease、WorkSlice、Outcome Receipt 与既有副作用执行门；逐项以真实调用链验证
- 版本：1.0（protocol candidate）



## 协议状态

- 既有登记协议：001–011（各项运行状态仍以对应实现与消费者证据为准）
- 候选协议：012 DIGEST_STATE、013 Cognitive Reconnection、014 Local–Cloud Shared Boundary
- 候选协议均为文档基线；不据此宣称完整生产接线或运行时强制执行


---

版本：0.3.0
建立日期：2026-06-27
更新日期：2026-12-27
来源：老张164锚点考古 + R2 MVP设计考古 + ACE代码结构对齐



### ROOT / OS sovereignty and business-origin lineage (2026-12-28)

- Owner-supplied design context and evidence boundaries: `08_ARCHAEOLOGY/DIGEST_RECEIPTS/ROOT_OS_SOVEREIGNTY_BUSINESS_ORIGIN_20261228.md`.
- Core distinction: ROOT / 老张 holds real-world sovereignty; ACE / OS is a replaceable internal operating structure serving `PROTECT_REAL_LAO_ZHANG`; models and tools are governed capability extensions, not sovereign authorities.
- The business-origin account is owner-supplied context, not independently verified history. Transfer role separation, least-knowledge context, reusable evidence-bounded guidance, routing, and fail-closed controls; do not inherit impersonation, deceptive social proof, platform evasion, coercion, or financial “harvesting” objectives.
