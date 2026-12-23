# ACE 忒修斯之船：外部检查点与分叉核验

**状态：只读运维候选；不修改运行时、原有写锁、MemoryGateway 或治理权限。**

问题出自 ACE 当前可迁移、可继承目标，不追求复原历史实现。现有
`core/continuity_audit.py` 已绑定母板、运行态和本地连续性收据链。
`08_ARCHAEOLOGY/2026-07-01_continuity_evolution_endpoint.md` 对统一身份、
器官分工和新个体的独立血缘有历史设计说明，此处仅借其方向。

## 实际发现：三种局部正确但不足以认定“同一个体”的情况

在真实文件目录测试运行原有 auditor：

1. 复制完整收据链，两个目录分别继续记录：源返回 CONTINUITY_VERIFIED，
   副本返回 CONTINUITY_VERIFIED_AFTER_MIGRATION。两者各自局部链有效。
2. 未经明确验收修改母板，第一次为 CONTINUITY_CHANGED_UNATTESTED，
   第二次稳定读取得到 CONTINUITY_VERIFIED。它说明本地快照稳定，
   不能证明修改经过授权或原有身份连续。
3. 把账本截成内部哈希仍有效的旧前缀，原审计仍 CONTINUITY_VERIFIED。
   因为没有独立持有的历史末端，无法发现回滚。

原状态字段的兼容语义保留，补充明确 non_claims。新增只读模式并使用
同一份 ledger，不是第二套身份系统、账本或守护进程。

## 真正可操作的迁移检查

迁移前，在一份独立可信的位置保存源工作区已有的收据检查点（本输出
不包含私人记忆/原始路径正文，但指纹仍属用户控制数据）：

```bash
python ops/run_continuity_audit.py --root /path/ace --export-pin > /trusted/offline/ace-pin.json
```

必须在源 ledger 已经记录且母板与最近收据一致时导出。pin 的 schema、
genesis hash、tip hash、条目数、anchor set hash 源于已有链。
pin 的可信保管与授权**必须独立于待验证副本**；不得在目标副本上临时生成
pin 后把它当成原机证据。不要上传私人 pin 到共享网络。

复制完成、目标 daemon 尚未开始追加记录时：

```bash
python ops/run_continuity_audit.py --root /path/ace-copy --verify-pin /trusted/offline/ace-pin.json
```

| 返回 | 工程含义 |
|---|---|
| PIN_MATCH | 精确快照与独立检查点一致；不证明旧机已停或独占身份 |
| PIN_IS_ANCESTOR | 本地有可靠的共同前缀及后续记录；不能把新记录视为已授权 |
| ANCHORS_CHANGED_REVIEW_REQUIRED | pin 之后曾有不一样的母板，即使后来恢复；需既有治理复核 |
| TRUNCATED_BEFORE_PIN | 历史短于已保存末端，不接受 |
| PIN_NOT_IN_LOCAL_LINEAGE | 共享创世但 pin 不在指定位置；可能篡改/分支 |
| DISTINCT_GENESIS / MISSING_LEDGER / INVALID_SNAPSHOT | 不能宣称继承原记录 |

只有 PIN_MATCH 的 CLI 退出码为 0；其余需要明确复核（退出 2）。
pin 不是验收收据、不是签名、不是所有权凭证。若内容演化，必须在既有
验收流程确认之后由受信任持有人重新建立外部 pin，不允许工具自行接受。
本命令不决定任何实际 daemon 操作。

## 两个 ACE 的历史诊断

有权限访问两个明确的本地工作区时：

```bash
python ops/run_continuity_audit.py --root /path/ace-a --compare-root /path/ace-b
```

- DISTINCT_GENESIS：不同创世收据（同一初始代码可形成独立记录，不证明所有者不同）。
- SAME_TIP_COPY_UNDISTINGUISHED：完全相同历史，无法判断是备份还是同时工作的副本。
- LEFT/RIGHT_IS_ANCESTOR：一方是另一方的前缀，不代表哪方权威。
- COMMON_HISTORY_DIVERGED：共享已验证前缀，两份账本后续分叉，停止自动归并。
- INVALID_LEDGER / NO_HISTORY_TO_COMPARE：没有有效比较基础。

新增流程全部不写 ledger 或 latest，不启动 daemon、不访问模型、不改变执行权限。
真实文件复制、双分支、完整前缀截断、自洽重哈希、改动复原、独立创世及实际 CLI
均有 pytest 覆盖。

## 后来者的未完成经验

- 精确复制无法证明独占迁移。要保证两个联网 ACE 不同时冒用同一身份，需要
  由用户掌握的身份/设备授权与迁移交接证明（撤销旧执行权、可信新机确认）。
  本条目不发放该凭证、不自动 fencing、不创建中心化身份服务。
- 同源能力种子并非共享身份或私人记忆。现有 lineage/fork 诊断只说明账本历史；
  跨个体能力包需单独设计权限、来源、可回退版本和验证路径，不能复制私有 ledger。
- 本地链与外部 pin 能发现已知分叉、已知截断，不可能观察未知离线副本，
  不保证后续自洽记录的语义、真实性或治理授权，也不证明 daemon 正在运行。
- 当前测试为同一主机上独立文件目录与不同 host 标记的可重复实验；
  尚无真实两台设备迁移验收，未接长期行为记忆/物理设备。

## 回归附带修复

原主线的运行身份收据测试在 Linux 上重现失败：使用本机
`os.path.basename` 解析 Windows Scheduler 的解释器路径，且原办法仅检查
文件名子串是否出现在整条命令。改用 Windows 路径语义与首个解释器 token
精确 basename（同时核对可用的 OS executable 观察），防止另一程序仅在
参数中提及 pythonw.exe 就被误判。仍不宣称完整命令行语义或真实 Windows
进程已测试。

80 项相关测试通过（连续性、身份、冷迁移诊断、守护进程连线、记忆网关、
写锁及运行身份收据）。尚未运行全量 pytest 或真实 Windows 调度服务。
