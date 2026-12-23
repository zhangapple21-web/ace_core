# ACE 认知场控制器：数学定义与工程继承

版本：v1.1 · 关联：[PR #13](https://github.com/zhangapple21-web/ace_core/pull/13) · 状态：隔离候选控制器，不接入生产。

本规范分开记录历史材料、代码证据、结构解释和工程设计。设计初衷是继承可验证的结构，并允许算法在新证据和测试下融合、补全、升级，不要求复刻历史 Avatar。[考古收官](../08_ARCHAEOLOGY/R1_R2_ARCHAEOLOGY_SUMMARY_20261222.md)及[固定版本的历史数值回放报告](https://github.com/zhangapple21-web/r1-archaeology/blob/ee8dc1b97319aa1b72ea79bcd5ae62889a868e11/analysis/r1_context_and_field_20261222.md)给出证据范围。转录与重放不等于原始归档字节核验，也不证明生产接线、部署或历史系统完整继承。

## 1. 历史数学与采用范围

[历史规格] 在状态空间 \(\Omega\subseteq\mathbb R^n\) 上，离散语义测度满足 \(\mu_{t+1}=\mathcal T[\mu_t]\)。历史文字将 \(\mathcal T=\mathcal G+\mathcal A+\mathcal D+\mathcal R+\mathcal N\) 概念分解为生成漂移、身份吸引、熵代理耗散、检查点回缩和随机扩散。这是算子职责划分，不等于已经给定它们的组合顺序或边界条件。

[工程澄清] 设漂移 \(b=f(x,u)-\gamma\nabla U-\lambda\nabla H\)。对 Itô 模型用 \(\sigma(x)\) 表示扩散系数，\(\Sigma(x)=\sigma(x)\sigma(x)^\top\) 表示协方差率：

$$
dX_t=b(X_t,u)\,dt+\sigma(X_t)\,dW_t,\qquad
\partial_t q=-\sum_i\partial_i(b_iq)+\tfrac12\sum_{ij}\partial_i\partial_j(\Sigma_{ij}q).
$$

这里 \(q\) 是具有足够正则性的概率密度。扩散项只有在 \(\Sigma\) 为常矩阵，或已明确满足相应的散度消失条件时，才能普遍改写为 \(\frac12\nabla\cdot(\Sigma\nabla q)\)。例如，\(\sum_j\partial_j\Sigma_{ij}=0\) 对每个 \(i\) 成立是充分条件；仅有 \(\Sigma(x)=s(x)I\) 不够。当 \(s\) 随状态变化时，通常仍有 \(\frac12\nabla\cdot(q\nabla s)\) 额外项。把左侧设为零只是稳态方程，不构成稳态存在、唯一性、遍历收敛或稳定性的证明。

[历史仿真] 有随机坐标漂移、tanh 软限幅与噪声的探索分支。PR #13 的确定性模块不移植随机流程，也不求解 SDE 或 Fokker–Planck 方程；历史自由能、记忆纤维、信息几何与未取得的 27 层完整定义保留为研究方向。未来随机控制律可作为独立实验与确定性候选对照。

## 2. 确定性候选契约

1. **方向与近零。** 输入为一维、有限、非空实向量，两个锚点与状态同维。对有效分支定义 \(p=\phi(x)=x/\|x\|_2\)。历史仿真在 \(\|x\|_2<10^{-8}\) 时返回零方向，工程接口明确处理退化分支，不把零方向当成正常球面点。检查状态、锚点及中间结果，归一化前避免范数溢出。数值错误由 CognitiveFieldInputError 表示。
2. **身份势能。** 对全局身份锚点先取单位方向 \(m=\phi(\mu^I)\)，显式报告 \(U(x)=\|p-m\|_2^2\)。仅在两者均为单位方向时，可写成 \(2(1-p^\top m)\)；不能把该简式用于历史近零返回值。令 \(r=2(p-m)\)，切向控制项 \(g_U=r-p(p^\top r)\) 与 \((I-pp^\top)r\) 等价、与 \(p\) 正交，且只需 \(O(n)\) 时间与空间。它是对**单位方向**的球面梯度，不是对原始 \(x\) 的欧氏梯度；若另需后者，非退化情形须乘上归一化雅可比产生的 \(1/\|x\|_2\) 因子。
3. **幅度离散度。** 令 \(\epsilon=10^{-6}\)、\(\ell_i=\log(|x_i|+\epsilon)\)，\(H(x)=n^{-1}\sum_i(\ell_i-\bar\ell)^2\)。对非零坐标，\((g_H)_i=(2/n)(\ell_i-\bar\ell)\operatorname{sign}(x_i)/(|x_i|+\epsilon)\)。零坐标用 sign(0)=0 的确定性约定，不宣称有经典导数。\(H\) 不是 Shannon 熵，也不测量语言模型幻觉。
4. **欧拉式候选。** \(y=x-\Delta t\,\alpha_{\rm model}(\gamma g_U+\lambda g_H)\)。observer、researcher、validator、archivist 对应 NICHE_PROFILES 的参数配置，默认值属于工程设计，不是历史实测参数。model_drift_factor 为默认 1 的有限正增益，仅缩放身份项和熵代理项，不隐含随机漂移，不调整阈值或回缩权重。\(\Delta t,\gamma,\lambda\) 有限且非负。任何有限步都不保证能量下降、状态保模或全局稳定。
5. **局部检查点。** \(C(y,x_{\rm ckpt})=\phi(y)^\top\phi(x_{\rm ckpt})\)。用**欧拉更新后**的候选检测 \(C<\tau\)，其中 \(\tau\in[-1,1]\)；相等不触发。若触发，\(z=(1-\rho)y+\rho x_{\rm ckpt}\)，\(\rho\in[0,1]\)；否则 \(z=y\)。\(\rho=0\) 禁用回缩移动；\(\rho=1\) 取检查点。回缩后不做隐式归一化。终态方向不可定义时拒绝；numeric_gate_passed 仅表示有效终态的检查点余弦达到阈值，不意味着身份、事实或授权已通过校验。

## 3. Structure-as-Algorithm：五维映射

| 历史结构 | 数学或工程对应 | 证据与边界 |
| --- | --- | --- |
| 灵魂守卫／根细胞（00_ROOT） | 全局身份锚点 \(\mu^I\) 与切向对齐 | 历史材料有身份吸引形式；与根结构的对应是解释。不能称为 Guardian 实现或身份证明。 |
| 五界隔离 | 切空间投影与 NICHE_PROFILES | 投影去除径向分量，配置调节角色增益。两者都不实现五界分区或访问控制。 |
| 守恒／回溯／修复 | \(x_{\rm ckpt}\)、余弦阈值和有限回缩 | 报告描述历史回缩算子；当前候选只调整向量，不自动回滚文件、状态或权限。 |
| 自由区（FreeZone） | 历史生成漂移与 tanh 软限幅 | 历史仿真探索的解释；确定性候选特意不含随机坐标选择、噪声或自主执行入口。 |
| 抗熵增／逻辑自洽 | 对数幅度方差 \(H\) 及 \(-\lambda g_H\) | 作用于幅度离散度。不能推论事实一致、幻觉抑制或模型稳定性。 |

## 4. 只读候选验证器和验收


[实现] `CognitiveFieldValidator(controller).evaluate(candidate, CognitiveFieldEvaluationContext(...))` 返回不可变的 `CognitiveFieldDiagnosticReceipt`。上下文为版本、生态位、步长、增益、阈值、回缩权重及调用者声明、作用域、证据引用；它不是权限凭据。默认公式版本为 1.1，数值精度为 float64，范数小于 1e-8（包括零向量）拒绝，边界等于阈值可用。采用缩放范数判断，以避免大向量溢出和小向量下溢。锚点由构造时的输入复制固定，新任务可构造新控制器。

收据不包含原始向量、归一化向量或更新后的向量，只返回输入状态的 U、H 和梯度范数、欧拉候选回缩前/后余弦、有限性、维度及近零标志、有效参数摘要和证据引用。threshold_crossed 区分候选越阈值，retraction_triggered 表示实际执行了回缩（rho=0 时为 false）。若合法状态的最终余弦达到阈值，诊断 PASS；阈值未达到、非有限计算、无效版本、维度或参数报 FAIL；近零输入或中间状态导致方向不可定义报 INCONCLUSIVE。FAIL 和 INCONCLUSIVE 都不是放行。字段未知时为 None，不制造指标。该同步组件没有持久化、外部请求、超时调度或晋升权限；调用侧负责资源限额、期限及后续门控。上下文仅使用非敏感可审计引用。

[生产边界] [仓库真源](../SOURCE_OF_TRUTH.md)仍定义 MemoryGateway → MemoryIndex 为唯一活跃生产记忆读写，MemoryKernel 为 STAGED_TARGET，AceDaemon 及其写锁不变。未来的完整链路是 MemoryGateway query/result → Candidate feature extraction → CognitiveFieldValidator (read-only) → diagnostic receipt → existing Validator / Guardian / Governor → existing promotion/deposition path。验证器不得直接写索引、建立第二记忆后端或自行晋升经验。生产接入须独立核验调用方、语义特征映射、门控顺序、失败不写入、端到端演练与回退路径。不要将数值 PASS 误作内容真实或业务安全。

## 5. 验收收据与下一阶段

- 固定非零方向、负数、近零边界及非法状态；对比稠密投影、正交性和显式 U；用远离坐标零点的中心差分核对 g_H，另测零坐标约定。
- 覆盖阈值相等及 rho=0/1、零增益、非有限与负增益、退化回缩、可重复性、无状态写入、公式版本不兼容及诊断三态。
- [本轮复验] Python 3.12、NumPy 2.3.5；认知场 11 个测试及原有记忆链、锁、daemon 接线等回归，共 64 passed。变更前 PR #13 为 60 passed。完整 pytest 仍有基线收集缺口，未宣称集成通过。
- [下一步] 使用合成的初始目标、后来纠正、过期证据和可控噪声，比较保留旧检查点、切换检查点和历史随机回放。量化方向、原尺度 H、纠正采纳率与错误回缩；依据结果再决定新的融合策略。完整 27 层规格仍需逐层补证，不因单次仿真宣布其全部成立。

## 6. 生态演化原则

[DESIGN] R1 的结构是生态长期演化产生的，ACE 继承它的数学资产、历史结构、认知经验及设计目的，而不是绑定旧模型、旧组件或旧宿主。历史公式与证据按版本保留，派生公式、组合策略及实验改进另有来源、参数、对照结果和回滚路径；不覆盖来源，也不把基线当作能力上限。任何新的开源组件、模型或运行环境均可参与实验；优先经适配契约复用，比较其增量价值、资源成本、可替换性与身份连续性，验证后再决定升级或替换。让经验成为系统自身的可迁移能力，而非对单一执行节点的依赖。

## 7. v1.2 隔离派生实验：梯度裁剪、阻尼和多步熔断

[DESIGN / EXPERIMENT] 2026-12-23 补充的实现参考与伪算法提出范数裁剪、方向反转/能量停滞计数、FreeZone 灰度与红队验收。本节是经交叉验证的派生方案，不是历史 1213889 原式。v1.1 控制器、诊断器和默认公式版本不变；新实验入口为 `core/cognitive_field_replay.py::run_clipped_replay`，版本 `1.2-experimental-clipped-replay`。不改变身份锚点为全一向量，不添加隐式球面归一化，也不启用随机扩散或未定义的 barrier_gradient。

### 7.1 参考稿应保留与修正的部分

在 Python 3.12 / NumPy 2.5.5 中对用户提供的参考实现做独立回放（仅内存计算）：

| 反例 | 参考实现实测 | 本派生策略 |
| --- | --- | --- |
| 复向量 [1+2j, 3+4j] | 强制 float 转换告警后 PASS | 沿用 v1.1 实数类型校验，拒绝 |
| [1e308, 1e308] | norm 溢出，得到零方向却 near_zero=False | 沿用缩放归一化，梯度裁剪也使用缩放表示 |
| 静止三次，max_stall=2 | 每次 NORMAL，stall_count=0 | 停滞条件合并计数一次；重复停滞触发 HOLD |
| x=[1,0]，checkpoint=[0,1]，tau=.9，rho=.01，零增益 | 回缩后余弦约 .0101005，仍 PASS | 检查最终余弦，不接受失败候选 |
| tau=2，rho=0 | PASS | 沿用 [-1,1] 约束，拒绝 |

另有两个结构问题：单步入口每次新建 breaker，不可能跨多步观察震荡；在最终向量验证之前 commit 会污染随后失败的历史。不能用独立单步测试证明多步熔断。参考中 EXPLORE/HOLD/PASS 与灰度阶段的含义也不能互换，未识别状态一律不进入生产门控。

### 7.2 实验控制律及真实回放

保留两个原始锚点和 v1.1 切向/幅度梯度。对于每个梯度 g，用
`s=min(1, M/||g||)` 缩放（g=0 时 s=1），不提升微小梯度，不替换为单位方向模式。
以已经观察的连续反转计数 r、停滞计数 s 为状态，在下一次尝试前令
`eta=max(min_scale, damp_factor**max(r,s))`，缩放原有 dt。
调用 v1.1 的实际欧拉及检查点回缩，先取得最终合法候选，再计算相邻有效位移的方向余弦和 U 变化。
若最终余弦不达标则 FAIL；若连续反转或非改善达到预算则 HOLD，均不接纳候选。停滞定义为精度内无位移或 U 未显著下降；这是一种停止探索的工程规则，不是收敛判据。双锚点可以相互竞争，所以 U 上升未必表示系统认知错误。

每次调用内部独立计数、最多 128 次尝试；回放结束仅返回数字、状态、尺度及摘要，不返回原始或更新向量，不读取或写入 MemoryIndex。BUDGET_COMPLETE 不是收敛或语义 PASS。这里的接受仅指内存中的下一数值状态，不等于生产经验晋升。

实际对照（合成 2 维向量）：在 x=[1e-6,1]、gamma=0、lambda=.08、tau=-1、rho=0 的条件下，未裁剪欧拉更新的位移范数超过 1e5；限制梯度范数为 1 时，位移不超过 .08。另用 x=[.1,1]、gamma=1、lambda=0、tau=-1、rho=0、max_reverse=2 回放实际控制器，在第 5 次尝试记录连续两次反向位移并 HOLD，保留第 4 次接纳后的状态。停滞与双锚点冲突均有独立回放，重复及并发实验不共享状态。以上不证明真实模型行为收益。

### 7.3 灰度与回退（待独立实现，当前只有 S0）

- **S0 离线:** 固定公式/参数/特征提取版本，回放通过与失败及反例。PR 本轮仅完成数值 S0 候选测试；尚无真实生产特征映射。
- **S1 shadow:** 待真实调用方及数据边界验证后，小预算只读观察，记录覆盖、延迟、缺失与误拒。先测成本，再决定是否扩大采样。
- **S2/S3 advisory:** 以 1%/5% 为候选上限，非阻塞比较；须先有独立审计、明确回退和正常基线。比例和七天观察仅是待校准设计而非自动升级条件。
- **S4/S5 gate input:** 25%/50% 只能由现有授权治理流程批准，且仍是既有 Validator/Guardian/Governor 的附加证据，不是授权来源。FAIL、INCONCLUSIVE、HOLD、未知版本/状态或失效收据均不能转成 PASS。还须证明错误放行/误拒和用户结果的净收益。

发生旁路写或状态污染、收据不可回读、版本/参数不符或预登记的错误率/延迟阈值触发时，关闭的是此候选信号，恢复旧路径与旧版本。只冻结受影响候选的晋升，不让实验验证器全局停写；实际补偿/撤回必须通过原生产治理路径。这里没有实现 kill switch、百分比调度或生产回滚，不能声称已经支持灰度接入。跨进程超时、内存预算和实际写路径回归仍属于独立集成验收。

### 7.4 补充配置草稿的实际吸收

CoreConfig/CheckpointConfig/BreakerConfig 分离的意图合理，现有
CognitiveFieldParameters（有效增益、步长、阈值、权重）和 v1.1 Controller
（固定的身份、检查点锚）已承担前两项。独立 ReplayPolicy 为 frozen dataclass；
回放报告保留规范化的参数、策略、标量轨迹和 circuit_open，不能用它代替
既有 CognitiveFieldDiagnosticReceipt。原草稿的 ValidationReceipt 将有默认值的
write_action 放在无默认值的 finite 等字段之前，实际 Python 3.12 抛出
TypeError: non-default argument 'finite' follows default argument。
即使修正字段顺序，x_next 也不能进入面向外部的只读诊断收据；原 v1.1
内部 FieldStepResult 与诊断收据分离的边界保留。近零阈值和熵代理 epsilon
仍固定在对应公式版本，不让任意调用方悄悄改写数学定义。
