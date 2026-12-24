# ACE 架构总览

## 核心架构原则

**每个个人 ACE 对其已授权的用户负责。** 历史设计里的“只对老张负责”描述的是原始个人实例，不是产品全局固定身份或凭证。

这决定了所有架构选择：
- 身份、连续性与记忆治理本地优先 → 云端模型可选，不让供应商成为这些状态的唯一持有者
- 不需要外部模型做主 → 外部模型是工具，ACE是家
- 单个人生态、统一主体、持续记忆 → 外来能力和其他独立 ACE 可在各自授权边界内协作
- 用户主权不等于无边界执行 → 向外行动仍遵守现有根级安全、授权、证据和合规约束

### 认知底座边界（2026-08-25 收敛）

ACE 是认知底座，不是某个 Application、Workload 或模型的外壳。

| 层 | 回答的问题 | 内容 |
|----|------------|------|
| ACE Core / Capability | 系统稳定地会做什么 | Observation、Discovery、Research、Validation、Governance、Distillation、Knowledge |
| Workload / Application | 哪个领域提出需求 | Finance、Archaeology、Research、Self-Evaluation |
| Work | 现在具体什么值得做 | 有 source、reason、evidence、value、budget、lifecycle 的需求 |
| Execution Fabric | 谁或什么来执行 | Local、Tool、ModelPool、API、Human |

```text
Reality
  ↓
Observation
  ↓
Work Discovery
  ↓
Assessment ── No Valuable Work ──→ Idle / Watch
  ↓                                      │
Allocation                               │
  ↓                                      │
Execution Fabric                         │
  ↓                                      │
Validation → Distillation → Repository ──┘
                          ↓
                 Next Observation
```

模型、工具和 Worker 是可替换的执行资源。Scheduler 可以按时间触发 Observation / Discovery，但时钟事件本身不是 Valuable Work 的证据；TaskPool 仍是唯一生产任务池。应用只能请求 Work、接收 Capability、产出结果并回灌 Evidence；不能修改 ACE Core。

### 认知中枢与执行节点分工

ACE 的认知中枢负责理解整体变化、方向判断、证据收敛和长期沉淀；Trae、Codex 后台任务及其他 Agent 只是可替换的执行节点或责任位置承载者。执行节点负责观察、实验、修复和提交收据，认知中枢负责区分事实/推断/未知、判断是否形成能力，并决定 promote、reject、rollback 或升级人工决策。任何节点都不能把自己的进程状态、模型输出或局部项目当作 ACE 本体。详见 `docs/ACE_COGNITIVE_EXECUTION_PROTOCOL.v1.md` 与 `00_ROOT/COGNITIVE_CHARTER.md`。

---

## 三层架构（来自九层架构的收敛）

### 治理层（Guardian）
- 守护判决：每次执行前检查约束
- 身份验证：确保是老张的系统
- 连续性检查：确保是同一个ACE

### 调度层（Scheduler + Worker）
- 任务调度：决定下一步做什么
- 任务派发：分给对应节点执行
- 结果收集：汇总各节点执行结果
- 经验沉积：执行结果沉淀到知识库

### 记忆层（Memory + Lexicon）
- 记忆索引：所有记忆的统一入口
- 词库系统：概念和关系的压缩表示
- 经验库：公理、约束、模式、教训
- eco_layer：原始行为数据的存储

---

## 核心节点

| 节点 | 职责 | 输入 | 输出 |
|------|------|------|------|
| Observer | 观察与记录 | 环境事件 | 记忆条目 |
| Researcher | 分析与深挖 | 待研究碎片 | 考古发现 |
| Validator | 验证与挑错 | 研究结论 | 验证报告 |
| Archivist | 归档与沉淀 | 验证通过的结果 | 归档 + 经验 |
| Guardian | 守护判决 | 执行请求 | 通过/拒绝 |
| TaskCreator | 发现任务 | 观察结果 | 新建任务 |
| FragmentScanner | 扫描碎片 | 磁盘文件 | 碎片索引 |

---

## 生产数据流

```
Reality（对话、文件、事件、运行态、Repository）
    ↓
Observer 观察记录
    ↓
Work Discovery 形成有证据的 Candidate
    ↓
Assessment / Admission
    ├─ 无价值工作 → Idle / Watch
    └─ 合格 Work → 唯一 TaskPool
                         ↓
Scheduler 提供服务机会
    ↓
Work Allocation 选择执行类别
    ↓
Execution Fabric 执行（Local / Tool / Model / Human）
    ↓
Validator 验证结果
    ↓
Guardian 判决（检查约束）
    ↓
Archivist 归档结果
    ↓
ExperienceDeposition 经验沉淀
    ↓
记忆层更新 ←→ 词库更新
    ↓
心跳 + 自我修复（每轮循环）
```

---

## 闭环机制

系统不是一次性的，每次运行形成闭环：
1. 输入 → 处理 → 输出 → 经验沉淀 → 下次输入参考
2. 问题 → 检测 → 修复 → 验证 → 正常运行
3. 心跳中断 → 死亡记录 → 重启 → 复活记录

---

## 同步机制

两个仓库，同步不同资产：
- **ace-core**（代码仓库）：core/、06_RUNTIME/、08_ARCHAEOLOGY/
- **mine-seed**（考古仓库）：02_MEMORY/、09_KNOWLEDGE/、03_CLUSTERS/

同步是备份，不是依赖。本地数据永远优先。

Repository 是 source of truth；Git 只提供版本化传输、diff、lineage 和同步能力。Git 行为不自动等价于文明行为，Discovery 也不自动授权 Commit / Push。

---

版本：0.2.0
建立日期：2026-06-27
更新日期：2026-08-25
来源：九层架构考古发现收敛
