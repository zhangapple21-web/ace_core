# ACE 非对称效用：失败经验可回评

状态：PROPOSAL_ONLY / OFFLINE。保留历史 R1 #022 由用户报告的恢复性
调度思想；当前四态、权重更新和复核规则是现代工程补全，不宣称原始代码同构。

## 先复用家里的资产

- `core/evolution_kernel.py::make_packet/validate_packet/assess_promotion`：
  既有候选收据与独立比较边界。本方案复用。
- `core/closed_loop_engine.py::ClosedLoopEngine.evaluate`：既有 baseline/change
  指标比较，拒绝模型自报收益。+1 仅由现有 canonical 比较与 painful_review 得出。
- `core/experience_deposition.py`：已有 lesson/COUNTEREXAMPLE 和普通经验沉淀。
  复核失败记录未来经既有治理归档，不加平行失败数据库。
- `core/evolution_kernel.py::route_learning`：内部失败优先于外部新素材。
  本方案只生成复核候选，不再造 scheduler。
- `core/governed_external_miner.py`：现有复访周期思想；本实验参数是 7 天
  可调整，不改变该生产模块。
- PR #21 的 `neuro_symbolic_claims.project_minimal_claim_core`：实际使用
  权重选可选根，再执行必须的前提/反证闭包，权重不能删除该闭包。
- PR #13 数值场和 PR #21 行为场的概念与公式不同；不混用不同模型激活坐标。

## 四态和权重

候选历史由可信调用者提供，按确定性事件顺序重放。
初始 PENDING；效用整数单位默认 1000，+200，-100，下限 100，上限 2000，
避免浮点漂移、长期归零或无限增长：

```
w_next = min(w_max, w + eta_plus)    if u == +1
         w                           if u ==  0
         max(w_min, w - eta_minus)    if u == -1
```

现有评估 PROMOTE 映射 CORE/+1（这里仅指实验针对性收益，绝不授予生产晋升）；
有测量但无改善映射 SUBMERGED/-1；执行失败或回归映射 FAILED/-1；
其他不足、评估和证据冲突映射 PENDING/0。不是根据文字或模型置信度自行奖励。
不把“没有证据证明好”直接等同于失败。每次失败保留候选标识、原因、
证据指纹、原评估收据指纹、时间、版本、上下文和决策。
历史由调用者保留、独立固定 digest；本函数只读、不写入、不执行。

## 回评路径

新来源内容指纹、新上下文、新版本或距上次事件超过复核周期才能 REEVALUATE。
FAILED/SUBMERGED 必须先回 PENDING，权重不改变；只在新的已绑定实验
经现有 gate 重新验收后上浮。不同 event_id 不能反复用同一上下文/版本/内容
证据给自己加分；原失败记录保留，即使以后重新 CORE。
仅用手写的 +1 或 fake measurable_gain 不能绕开原比较。
一条新证据不必来自旧模型：来源的真实性、权限和结果真实性由调用方独立核验，
SHA-256 只证明绑定及完整性。128 个事件或 1 MiB 上限触发拒绝，不静默丢最早的事件，
调用方之后需通过现有归档路径处理，当前实现不自动分段/持久化。

复核目标通过现有 route_learning 选取：仍处于失败状态的内部经验即使权重
处于下限，只要新版本等触发条件成立，仍优先于无关外部新候选。
已恢复的历史失败不再自动算当前故障。

## 实际进入最小核心

`project_reviewed_claim_core` 只从当前 scope/context/version 且有绑定
canonical review 的 CORE 中按权重选有限个可选根。源内容键须为
`claim:<规范原子 SHA-256>`，避免一个成功的实验被贴到另一条主张。
任务/身份必需根始终保留，检测出的反证也由原有闭包保留。
因此四态是候选效用状态，结构 minimal_core 可含 PENDING/FAILED 的
必要制约与反例；两种状态不是同一个真实性标签。未上浮项仍在调用方
原数据，不因本轮没有选择而删除。旧上下文或版本的 CORE 不自动用于新任务。

## 验证

```bash
python -m pytest -q ops/test_candidate_utility.py ops/test_evolution_kernel.py \
  ops/test_evolution_kernel_sources.py ops/test_closed_loop_engine.py \
  ops/test_candidate_resonance.py ops/test_cognitive_handoff.py \
  ops/test_behavioral_memory_probe.py ops/test_neuro_symbolic_claims.py \
  ops/test_neuro_symbolic_lifecycle.py
```

96 项相关测试通过。合成 failure_rate 0.2→0.3 失败、版本更新复核、
0.2→0.1 改善，实际走原有 canonical 比较，FAILED(900)→PENDING(900)→CORE(1100)；
十二次失败仍保留 12 条失败历史，权重下限 100；同一证据重复奖励拒绝。
当前 CORE 可进入实际最小闭包，但反证仍在、需复核，版本变化使过时选项退出。
无生产写入、无真实模型调用、无长期记忆晋升。历史 #022 原件本轮未直接定位；
用户报告中的 R1/JOS/CIC/CCO/MACS 线索保留原始证据边界。
