# ACE 冷接手、语义激活及经验继承：组合候选

状态：隔离集成草稿；不是生产晋升。基线 `05b4de434e01c3c90e3fe0d186167ae3b66c6294`。

目标不是让模型背更多对话，而是让一次项目中已验证的判断转为另一次项目可获取的结构材料。执行节点离开后，下一次任务读取持久化的约束、职责与证据引用，而不是要求用户重新解释；语义地址是引用，不能自动授予访问权或身份。

## 收拢来源

| 候选 | 固定提交 | 用途 |
|---|---|---|
| #15 | `1a9c7c7ffa37efea947243451b467e8c9f508c36` | 便携测试范围（保留 Windows 与缺失本地协调模块的显式限制） |
| #20 | `3aeb137cc0806fc94370181b3fc532970a935654` | 验证结果绑定、经验沉淀、可搬移知识引用与实际接手 |
| #25 | `f8084a47c08500d0e54a5932892a2e6bfc4df209` | 同一身份下的职责地址、路由/表达分离与当前 brief 绑定 |

#20 已包含 #14/#18 的成果，未重复叠加。#13/#17/#19/#21/#22/#23/#24 仍为独立候选，不在本次组合范围。没有直接修改 main、生产 AceDaemon、写锁或 MemoryGateway/MemoryIndex 权威。

## 组合而不是相邻测试

真实 TaskPool 中完成并绑定一次纠错结果 → ExperienceDeposition → join-index → 拷贝到另一工作目录、删除并重建派生索引 → 第二个任务的 lease → KnowledgeReuseGate → 同一个 WorkerCapsule 同时携带经验引用和按地址解析的人格职责 → 确定性脚本读取指针、执行检查 → 结果交回，实际产物引用回执回指原任务。

未修复组合时，111 项相关测试通过，但新增的 addressed 场景在 6000 字符的默认预算中返回 `HOLD/persona_capsule_budget`；在放大预算的诊断渲染中该场景需要 6502 字符（该次环境路径与合成任务），说明模块单测不是组合可用性证明。

修复：只保留一份非目标限制（保留于预留 FORBIDDEN 区）；未知项仅在完整字符串已出现在 UNKNOWNS 时去掉 ledger 中重复的展示，计数保留；不删除原任务数据。压缩回程标签与结果字段说明，保留 8 条可粘贴命令及所有允许字段、实际治理条件、停止条件。角色正文用单个由角色/路由/投影哈希共同派生的 activation_revision 绑定，三个完整哈希仍在结构化回执；合成测试证实角色地址不变、路由 revision 更新后旧 brief 被拒，任务文件不变。组合场景在默认 6000 字符且不发生正文截断时同时取得两类材料。极端预算/长路径仍可 HOLD，不能为了加载角色而挤掉任务核心。

## 真实 POSIX 回程缺口

历史 `08_GOVERNANCE/evidence/posix_face_probe_20260928.json` 明确只验证 Windows 上的 POSIX shell 语法，未验证非 Windows 操作系统。原 `worker_capsule.py` 将 `py -3.11` 固定输出，原 literal 测试在没有 py launcher 时静默 return。现保持 Windows 命令前缀，在 POSIX 由本次 render 的实际 Python 解释器构造命令，并正确引用路径/已填动态参数。换宿主后重新 render，不复用旧主机路径。native shell 测试在真实 Linux 执行由正文逐字提取的可直接执行命令，检查实际返回 JSON、租约和状态；含空格和字面美元符号的 pool 路径也可正确定位。未声称已验证 Windows 此修订或树莓派实物。

## 边界

验收是合成任务、真实本地文件/CLI 与两个工作目录，未调用任何真实模型、未传用户私人记录、未接入机器人或第二台物理主机。两样本的脚本基线错误批准 1 次，继承规则后 0 次，只证明有因果路径和受控示例，不证明真实模型学习飞跃或用户体验普遍改进。后续用相同非私人任务在经授权的真实不同模型/设备上比较成本、理解正确性和冷恢复；个人偏好与权限来源另行验收。不要将组合候选当作生产链已全部自动接通。

### 验证口径

Python 3.12.16 / pytest 9.2.0 / NumPy 2.5.5。全量收集 2154 项无收集错误；尚未执行全量。
最终冷接手/角色/CLI/知识复用相关 114 项通过：

```bash
python -m pytest -q ops/test_outcome_learning_continuity.py ops/test_persona_unit_activation.py ops/test_worker_capsule.py ops/test_worker_capsule_cli.py ops/test_knowledge_reuse.py ops/test_knowledge_join_index.py ops/test_knowledge_reuse_daemon_stage.py ops/test_knowledge_governance_reuse_merge.py
```

同一组合在最终归档前的一处引用标题措辞收紧（明确 authorized access）之前，扩展至 #15 主线/协调/权限范围：208 passed，4 skipped（77.72s）。措辞收紧后，重新执行上述 114 项及 2154 项收集。Windows、缺失本地模块和全量运行仍未验证；不能相加为总通过数。
