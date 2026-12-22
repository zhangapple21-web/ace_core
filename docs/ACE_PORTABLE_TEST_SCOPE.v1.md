# ACE 可移植测试边界 v1

2026-12-22 · `main@05b4de434e01c3c90e3fe0d186167ae3b66c6294` · 测试入口调整，不改变生产权限、写入或运行时。

## 发现

干净 Git 克隆并安装 pytest 与 requests 后，原全量 pytest 在收集时有 3 个错误：`agent_team.active_work_manifest` 和 `agent_team.coordination_ledger` 不存在。`.gitignore` 明确把 `agent_team/` 作为本地协作及临时执行材料排除；八条备份/集成分支定点读取也未找到这两个 Python 文件。不能由 Git 缺失证明本地原件不存在。不得为让测试变绿编造实现或将整个协作目录和本地状态上传。

原 `ops/test_runtime_authority_audit.py` 在模块顶部导入本地 manifest，导致完全不依赖该组件的生产权限测试也被阻止。Windows Task Scheduler 的 `install_tasks.ps1 -Check` 则确实要求 Windows PowerShell，Linux 上不存在该宿主能力。

## 测试入口约定

- 普通干净克隆：仅当上述本地模块本身未提供时，明确报告相应测试为 SKIPPED；语法错误、模块内部缺失的其他依赖和断言错误仍失败。独立的 runtime authority 测试不再被本地导入拖住。
- Windows Task Scheduler 检查只在 Windows 运行。Windows 本机缺 PowerShell 或检查失败仍须报错；非 Windows 平台不能宣称此宿主入口已验证。
- 需要完整宿主协作验证时，先恢复真实本地源，再显式设置 `ACE_REQUIRE_LOCAL_COORDINATION=1` 运行。例如 PowerShell: `$env:ACE_REQUIRE_LOCAL_COORDINATION='1'; python -m pytest -q -rs ops/test_active_work_manifest.py ops/test_coordination_ledger.py ops/test_runtime_authority_audit.py`。缺模块仍是错误，不会跳过。未接入的本地协调元数据不拥有生产 TaskPool 权威。
- 恢复项目可移植性优先从原件中分离可审计的纯源代码、测试与公开契约；现场 JSON、路径、私有记录和凭据仍保持本地，不应通配上传。此轮没有本地 Windows 原件，不能声称宿主协议完整复验。

## 验证结果

Python 3.12、pytest 9.2.0、Linux 干净克隆：

- 原全量收集：2113 tests collected, 3 errors。
- 调整后全量收集：2123 tests collected，两个本地模块测试文件明确跳过，零收集错误。收集不等于执行。
- 权限、24h 主线、锁、daemon 接线及本地协调测试组：112 passed, 4 skipped（两个本地模块、一个本地 owner 测试及一个 Windows 专用测试）。
- 增加显式严格开关后复跑受影响的权限及宿主入口：9 passed, 4 skipped；严格模式在缺源情况下返回收集错误，符合预期。
- 未执行全量 2123 项；Windows 宿主覆盖和真实本地协调覆盖仍未解决。结果必须同时报告 passed、skipped、errors，不以跳过冒充通过。
