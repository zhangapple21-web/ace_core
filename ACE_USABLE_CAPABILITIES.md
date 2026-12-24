# ACE 可用能力总表

这是 ACE 主线唯一的“可用能力入口”。以后判断某项成果能不能直接用于 ACE，先看这张表；其他窗口的记忆、实验报告、队列卡和镜像都只能作为证据或历史材料，不能替代这里的状态。

## 状态口径

- **主线可用**：代码在 `ace_core`，有可重复命令和回归测试；可以从这里调用。
- **主线已有**：代码在 `ace_core`，但只在已有调用者/测试范围内成立，不代表已经接入所有运行路径。
- **候选未切换**：已经有实现和证据，但生产运行仍使用旧路径；不能当作已启用。
- **待修/不纳入**：发现的问题或实验材料，先留在队列/证据仓，不复制进主线。

## 现在可以直接用的能力

| 能力 | 状态 | 主线入口 | 复算命令 | 当前边界 |
|---|---|---|---|---|
| 任务胶囊、回程端口、恢复和只读回看 | **主线可用** | `core/worker_capsule.py`、`ops/worker_capsule_cli.py` | `py -3.11 -m pytest ops/test_worker_capsule.py ops/test_worker_capsule_cli.py -q` | 目前是显式 CLI/演练入口；F01/F02/F08 等接入与异质执行环境问题仍未全部关闭，不能宣称 daemon 已默认使用它 |
| 跨进程死亡恢复演练 | **主线可用** | `ops/worker_capsule_death_drill.py` | `py -3.11 -m ops.worker_capsule_death_drill first` | 演练和生产只读探针已留证；它证明恢复面，不等于所有 worker 都已迁移 |
| 证据准入与重复候选判定 | **主线可用** | `core/evidence_admission.py`、`core/evidence_admission_compat.py`、`core/task_admission.py`、`core/beneficiary_check.py` | `py -3.11 -m pytest ops/test_evidence_admission.py ops/test_evidence_admission_compat.py ops/test_beneficiary_check.py -q` | 已把 registry 的显式 validator arm、阈值对象和 fail-closed 语义并入原文件；旧 `evaluate_candidate()` 入口保持兼容 |
| 因子回放与 walk-forward 校验 | **主线可用** | `core/factor_replay.py` | `py -3.11 -m pytest ops/test_research_adapters_and_replay.py -q` | 已把 registry 的可声明时间格式、拒绝原因和自定义字段键并入原文件；仍然是 research-only，不产生生产建议 |
| 生产记忆统一入口 | **主线已有** | `MemoryGateway → MemoryIndex`（`core/memory_gateway.py`、`core/memory_index.py`、`ace_daemon.py`） | `python -m pytest ops/test_memory_gateway.py -q` | 当前源码和注入回归验证唯一 facade，MemoryIndex 为后端；不证明真实在线进程或 MemoryKernel 切换 |

## 有价值但暂不切换的能力

| 能力 | 状态 | 现在的唯一正本 | 为什么不直接启用 |
|---|---|---|---|
| Memory Kernel / Hindsight 风格检索 | **候选未切换** | `core/memory_kernel.py`、Hindsight 排序候选 | MemoryKernel 不是当前生产后端；切换前须完成迁移闸、回滚闸和独立运行验证，不能因文件存在就认定启用 |
| `ace_capability_registry` 的登记尺和大量窗口审计件 | **证据/候选** | `C:\轻量项目\ace_capability_registry` | 可复用的行为已经合并到主线原有文件；registry 的独立 `capabilities/` 包不再复制，避免形成第二套入口 |

## 明确不纳入主线的内容

以下内容继续保留在各自证据仓，不复制、不伪装成可用能力：

- Qwen F01–F05、F08 队列卡中尚未关闭的接入/池闸/重复键/异质执行环境问题；
- 只有记忆、自述或桌面报告，没有主线文件、测试和回执三件套的成果；
- 只改审计尺、计数口径或卡片正文，未改变 ACE 运行行为的治理材料；
- registry 的 `CANDIDATE` 包、临时探针、会话目录脚本和未进版本层的回执。

## 固化规则

1. 新成果只能先登记在本文件，必须写清主线入口、复算命令、边界和验收状态。
2. 只有“主线可用/主线已有”才允许被其他 ACE 代码或任务说明引用。
3. “候选未切换”只能通过现有迁移/验收路径推进，不能另起一套 daemon、memory index、TaskPool 或能力入口。
4. 任何状态升级都必须带主线提交号、可重跑命令和 focused regression；没有这三项，状态保持不变。

最后复核：2026-09-29（Asia/Shanghai）。

2026-12-24 源码口径校正候选：依据主线 05b4de4 的 AceDaemon 初始化、MemoryGateway facade 和本地回归修正错误的候选标记；不据此升级其他能力或声称已完成线上验证。
