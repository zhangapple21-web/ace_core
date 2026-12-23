# ACE 人格单元寻址与最小加载 v1（候选）

## 动机与现有资产

ACE 本体 1.0 已有 `canonical_object_id`、能力地址、Authority 回指；人格矩阵已有
`PERSONA_DEFS`、`semantic_route` 和 `persona_hint_for`，后者把 persona/capability
写到 Observation→Task 的任务标签和 outputs。旧 hint 只提供名称，WorkerCapsule
没有消费该地址和版本，无法区分旧角色和已变更定义。**不新增人格注册表、
调度器、记忆库、任务池或授权面。**

本次复用现有路由和 TaskPool lease/envelope 门，建立有界只读链：

```text
Observation → 现有语义路由决策 → persona/capability hint
            + canonical unit address + role / route / expression revision
            → 已持有合法 claim / fencing token 的 WorkerCapsule
            → task tags 与 pin 一致性检查 → 单一职责切片（advisory）
            → 原有执行和验收边界不变 → 交回准确 capsule hash
```

- `persona_unit_hint` 从同一 `PERSONA_DEFS` 生成稳定地址（不是文件路径），
  独立的角色内容摘要、路由配置摘要、表达标签摘要。角色的能力、职责
  与触发词/优先级分开保存。表达标签修改不改变职责或路由；raw
  输出模式不附加风格。旧定义中职责、表达、约束混杂的 rules 不直接激活，
  更不应升级为宪法或执行授权；保留原历史代码。
- `project_persona_unit` 仅根据现有模板、精确地址/版本/摘要及调用者的
  作用域投影一项角色职责。只读、无模型、无记忆 I/O、无写入授权，不是
  完整世界准入或身份认证。调用者能力不是由地址本身产生。
- `persona_hint_for` 不再将明确的语义歧义转换成关键词强选。例如实际
  输入“客户报错”在语义分支需要仲裁（分差 0.3），而原入口会切到关键词
  工程师，丢失不确定性。现在保留仲裁；不是宣称仲裁模型已自动判断正确。
- `render_task_capsule` 在既有租约、执行纪律校验后检查当前 task 的
  persona/capability 标签和绑定，才加载一个模板的 duties；标签只证明
  一致性，并不授予执行权限。若旧 hint 无 pin、内容变更、未知地址、预算
  不足或作用域不一致，拒绝角色加载、保留旧任务正常胶囊，不猜测新角色。
  核心任务内容和回程协议优先，不能为风格压缩掉治理。对于带 pin 的新
  任务，提交必须携带当前 capsule hash；租约或状态改变后需重新 render。
  测试了拒绝 stale、错误摘要且任务文件不改变；此摘要绑定不是签名、
  独占身份或任务验收证明。旧 hint 不自动升级，legacy 提交保持兼容。
- 未向模型发出任何新增请求，未修改模型权重、用户私人指纹或生产状态，
  不改变 MemoryGateway / MemoryIndex。模板投影不加载 hidden、Free Zone、
  用户记录，也不能因持有地址获得其访问权。当前 Lexicon 记录没有一致
  的逐条数据分级及出站证明，因此不把其定义/示例/来源批量塞给外部模型。
  后续应通过已有 Lexicon 的精确概念 ID、Free Zone 边界和受治理的
  KnowledgeReuse/MemoryGateway 逐条提取有来源的授权切片，不另建词库。

## 历史材料采用与弃用

- R1 的芯片与人格矩阵（`08_ARCHAEOLOGY/2026-07-02_r1_chip_evolution_archaeology.md`、
  mine-seed `fragments/persona_matrix_pc_v1.txt`）支持职责分片与场景路由；
  R2 `04_PROTOCOLS/roundtable.py` 和 `seed_archive.py` 已有角色模板与压缩归档。
  不声称原始模型发送一个符号即知道对应单元。
- 词库 V10 分片设计在 mine-seed 的 `excavations/a11_r1_survivor_map_latest.md` /
  A13 有历史报告；采用局部读取思想，不恢复僵化话术或未分类隐藏记忆。
- 用户提供历史参数 40/30/30、学习率 0.05；精确三维含义及当年源码未核实，
  不将其当作当前生产常量。当前路由已有锚点、优先级及证据候选，且
  `00_ROOT/STATE_CALCULUS_ANNEX_MAGIC_LEDGER.md` 明确记录未经验证的加权
  常量问题。保留候选：下一轮只用独立验证的路由结果做离线对照，
  明确三项归一化观测指标、学习率上限、样本量、漂移熔断和 rollback；
  未知结果不改变权重，表达风格反馈不改变权限。不能猜测原公式。
- JOS 已按 API、队列、调度器、执行器分层。核实 mine-seed
  `03_DATA/raw_sources/extracted/jos_system_final/jos_system_final/jos/`：
  `api/router.py` 仅占位注释，scheduler 调 `dequeue()`，RedisQueue
  实际定义 `pop_task()`，队列读取与删除非原子，executor 是随机模拟。
  采用分层、状态/重试及失败恢复方向，不复活该源码为生产任务系统；
  ACE 已有唯一 TaskPool、租约/fencing、回执及 WorkerRouter。
- 身份来自历史而非人格标签；PR #22 的连续性 pin 与 PR #23 的个人适配器
  是独立候选，不自动合并。角色地址不是个人身份，也不证明复制品与原体
  的独占连续性。跨设备冷接手、用户托管芯片及真实模型验收仍需接线。

## 实证范围

测试实际 TaskPool/ace_start/WorkerCapsule render/submit 及复制目录冷恢复，
并通过旧路由/本体/执行纪律/数据边界回归。局部模板的合成 JSON 规模
由完整 5 角色定义和语义原型 2550 UTF-8 字节降到单个职责+raw 表达
157–206 字节；带完整投影审计 544–593 字节。这是角色局部结构的字节
对照，不是实际生产 prompt、token、模型延迟或树莓派资源节约。
真实小模型/大模型对照、物理设备迁移、词库及个人适配的出站治理、
长期校准与运行时推广尚未完成。
