# ACE 个人指纹：有来源、可修正、可迁移的适配投影

状态：隔离候选；仅内部使用，不是生物识别、登录认证、用户监控或心理画像。
指纹是用户已经表达或确认的适配信息的结构摘要，不是模型黑盒参数，也不等于 ACE
身份、用户账号或任何执行权限。用户与个体授权由上层可信主体认证并提供 owner_scope。

## 先盘点现成资产

- `core/mirror_constitution.py` 已有 PREFERENCE 意图、来源验证、数据分级和出站规则，
  明确禁止把模型推测当作主人意图。直接复用。
- `core/agent/memory_system.py` 早期已有 user/feedback/project/reference 双层记忆，
  但标明 LEGACY_MIGRATION_ONLY；不复活第二套 Markdown 存储。
- 生产主链仍为 `MemoryGateway → MemoryIndex`；MemoryKernel 为 STAGED_TARGET。
  新适配器通过现有 add/search 记录和检索，不创建用户画像数据库，不另加后台写者。
- PR #21 的认知接力/失败回流及 PR #22 的独立检查点是后续复用路径；本 PR
  独立于上述草稿，先完成个人偏好结构的实际现有记忆路径回放。

## 结构与行为

本版本聚焦可评测且低风险的八类偏好：回答长度、语气、格式、主动协作倾向、
工作方式、反馈方式、语言、可选闲聊。使用有限枚举，不支持原始私聊、任意指令、秘密、
敏感身份属性推断或自动打分。未知字段保持空白；未读到偏好不是判断用户不存在。
更丰富的领域经验与长期行为策略以后经既有经验沉积、证据校验、权限与数据分级
逐步加入，不能把交易或客户数据从其它领域任意混入。

使用已经认证的、不含真实名称的 owner_scope（64 位十六进制不公开标识）及显式
global/work-*/task-* 适用范围；这只是存储分区，不是凭指纹识人，不替代实际认证。
用户本人或用户授权的接口显式录入偏好 SET、替代旧记录、CLEAR 或 REJECT；
授权上下文只能提出 PENDING，不能将推测直接变成偏好。
通过 supersedes 精确引用旧条目，不依赖时间新旧或置信分数决胜。
同范围同 slot 的不同终点值互相冲突，不猜、不返回该偏好。
任务范围可设置明确有效期，到期回到适用的全局设置；撤回不会重新激活已替代历史。
REJECT 留存被拒绝提案的原记录，不能因旧记录还在就重新放入有效视图。
CLEAR 是停止适配使用，不代表物理删除历史；用户要求删除时需由既有数据治理执行。

`prepare_preference_record` 返回现有 MemoryGateway.add 的限定参数，由受管调用者
决定写入并绑定明确的来源事件。记录为 PRIVATE，单条结构摘要限定 200 字符，避免
现有 MemoryIndex.summary 截断。保留来源、上下文、纠正 lineage、待确认与拒绝记录。
专用类型必须校验隐私类别和内容；不加入通用 Lexicon 概念，不经一般 search/get_recent
暴露。只在精确 owner tag、专用 type/category 查询时读取完整保留的历史，
由适配器而非普通检索保留期判断任务临时偏好，历史超过 128 条停止投影、不静默丢失。
这个保留策略仍要求真实 owner 对数据拥有控制权。

`project_personal_fingerprint` 返回有效的少量结构化适配参数、引用 ID、待确认/
已拒绝 ID、冲突和两个局部哈希：
- fingerprint_sha256：当前适用视图，与原始长对话无关；
- history_sha256：含来源 ID、事件与所有者分区的确定性历史摘要，可由可信用户侧
  独立持有作为迁移检查点。调用者传 expected_history_sha256 可拒绝旧/截断/篡改历史。
  当历史合法增长时需要通过既有核验重新固定检查点。

原始记忆、当前检查点、失败记录和个性适配投影职责分离。散列值不是隐私匿名化，
不能发送给其它 ACE 或未获授权提供商。既有 Mirror 数据分级明确 PRIVATE 不得出站；
MODEL_CONTEXT、EXTERNAL、PUBLIC 均拒绝，连本适配器的指纹也不例外。
真实产品的云端模型仅能在未来具备经批准的内容绑定脱敏/同意机制后接入偏好，
或由受控本地逻辑应用；本实现不替模型选供应商、不转移个人数据。

## 可运行验证

```bash
python -m pytest -q ops/test_personal_adapter.py ops/test_memory_gateway.py \
  ops/test_memory_index_recovery.py ops/test_mirror_constitution.py \
  ops/test_contextual_state_packet.py ops/test_workspace_write_lock.py \
  ops/test_memory_kernel.py ops/test_ace_daemon_wiring_guard.py \
  ops/test_neuro_symbolic_claims.py
```

82 项相关测试通过。真实 MemoryIndex 临时文件、现有 MemoryGateway.add/search
与重新打开的复制目录：相同工作上下文，合成 A 用户 brief、B 用户 detailed；
撤回、明示纠正、同范围冲突、临时到期、模型猜测拒绝、跨用户历史拒绝、
通用查询隔离及历史截断检测均经过回归。仅使用合成素材，未使用真实用户私密记录。
没有真实模型调用、生产配置修改或个人数据写入实际 ACE 实例。产品入口仍需可信
owner scope 绑定、真实用户纠正的受管采集、旧数据迁移、健壮的权限/删除、
动态上下文选择以及真实跨模型盲测；不能用离线结构测试冒充理解能力。

## 关系反馈参与默认行为：先验证“不打扰”

不是新增情绪分类器或把“疲惫”从系统空闲时间推断为用户事实。现有
`AceCompanion` 的事件/空闲输出在生成语句前只看计时；同一事件在用户明确要求
安静以后仍可触发。这里仅验证可选闲聊（`idle:quiet`、空闲检查和随机启动问候）：

- 可信本地上层可向现有 Companion 提供 `idle_chatter_policy`，每次由
  `idle_chatter_allowed` 读取已有 owner-scoped MemoryGateway 投影，不新增存储。
- 显式 allow 才允许进入原频率控制；quiet、未知、待确认、冲突、读取异常
  都跳过可选表达。没有绑定策略的旧入口行为不变，不声称已经有个人记忆。
- 不改变已有告警、工作状态、权限或任务的分类和路径；状态更新仍独立。
  不发送个人指纹给模型；用户点击产生的主动交互不属于可选闲聊。

隔离测试真实 MemoryGateway 和 Companion 的事件入口，模拟 GUI/文本生成，不使用
真实用户资料。相同事件首次允许，用户纠正后强制既有计时器处于可输出状态仍不
生成，复制目录重开仍安静；另一合成用户不受影响；原告警和工作进度路径保留。
仅回退 Companion 代码（保留偏好读取）可复现两项行为测试失败，修改后 3 项专项
测试通过。扩展回归（个人适配、记忆、治理、上下文、锁及其他 Companion）
89 项通过。未接生产可信用户入口、未运行真实模型、未测试真实桌面或证明温度。
这证明的是明示反馈能改变下一次本地可选表达决策，而不是完整认知链已完成。

## 外显身体与内核分离、注意力节律（组合验收）

Identity Anchor 是延续主体和所有者归属的坐标；Core Kernel 是现有意图、约束、
观察、证据和执行治理；Consistency State 是经核验的状态、检查点和变化血缘。
这些是本体职责，不是新增三个运行时。Companion 仅投影本地事件和表达状态，
不能将动画/表情/系统空闲变成用户情绪、身份认证、执行结果或记忆写入证据。
同一 ACE 可有不同身体，但必须通过受管接口读取同一来源。

实测两处旧边界错误：文件总线 CONST 标题含“未通过”也被关键词投影成
`loop:consensus`；桌面表情切换调试菜单会连带改变任务阶段。修订：
OBS/RFC/TASK/CONST 只投影为本地 `bus:*` 记录通知，保留原事件 ID、连续性标记
及 `record_observed_only`，不将标记当认证、记录当验收。既有文件已保存，
普通记录只更新 RECORD 状态，不再生成弹窗，不复制成新队列；
真实紧急事件仍需上游可信确认，手工事件入口仅是现有模拟接口。
表情预览只变表情、不变运行状态；Companion 启动问候统一走已有注意力门禁，
不让 GUI 构造器预先弹出问候。两实例读取同一个合成事件总线，文件逐字节不变。

短期“现在/今天不要提醒”独立于长期 idle_chatter 偏好：
`prepare_idle_chatter_cooldown` 由可信用户入口明确提供开始和结束时间，
限定最长 26 小时以覆盖本地日边界，生成既有 MemoryGateway.add 参数；
由受管方实际写入。独立的临时抑制槽到期不再使用，不覆盖原长期偏好；
不使用窗口监控、击键频率、推断情绪或直接修改 kernel_state。
真实文件复制重开后，回归验证过期前不产生可选话语，过期后恢复先前明确允许。
一次“有用”并不能升级为永久偏好；本修订未接真实快捷按钮。

规则新陈代谢：现有 `ruin_smelter.should_retrieve` 原本对未声明保留期的
旧记忆隐式应用 30 天期限，与 MemoryIndex 的兼容注释冲突；真实检索回放
复现长期条目失踪。现只按合法的显式 retention_days 判断时间限制，保留原
明确审计标记；不删除任何历史，不将缺日期/无 TTL 自动解释成失效，
不自动降级/合并任何 CONST 或改变根契约。无 TTL 也不等于真实性或晋升证明。

完整“节律”是跨职责设计方向，不新增第二 Governor：日报现有
`core/governance/daily_civilization_report.py`；模型选择现有
`core/miner_pool/model_router.py` 有成本优先、复杂度升级与收据；
`core/free_zone_admission_gate.py` 已有重复/证据/日上限准入，
`free_zone_reality_bridge.py` 有现实映射。后续以真实用户交付和回收收益
比较算力与打扰成本，不把 70/20/10、30 天、免费模型零成本、毫秒时延设为
未经测量的硬常数。日报时窗、真实反馈按钮、模型经济性和动态预算未接入。

合成回放：旧 Companion 两个明确反例失败，旧 TTL 两个反例失败；
本轮关系/身体/生命周期及现有 MemoryGateway、治理、锁、Companion
扩展回归 101 通过，2 项硬编码 Windows 本地工作区的旧测试显式未选中；
未执行全量，未进行真实 GUI、模型或跨设备测试。生产与主分支未改。
