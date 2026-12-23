# ACE 模型网关：能力路由与传输边界（候选 v1）

## 结论

网关不是另一个 Agent。ACE 现有控制面决定需求、准入、能力和任务；传输层只负责把已选的模型请求送出去、返回结果和调用证据。宿主保留自己的执行权限。不要复建第二个路由器、TaskPool、模型注册表或记忆库。

### 已有资产（基线 05b4de4）

| 责任 | 现有实现 / 证据 | 采用策略 |
| --- | --- | --- |
| 意图、观测、任务准入 | `core/governance/intent_contract.py`、`core/observation_to_task.py`、`core/task.py` | 复用；GCS 是上游认知/意图设计方向，不声称已找到同名生产 GCS 模块 |
| 能力 → 候选算力 | `core/miner_pool/capability_routing.py`、`model_router.py`、`task_profiles.py` | 复用候选顺序、限制、健康和证据晋升，不在网关重做 |
| 模型发现及可用性 | `core/governance/provider_registry.py`、`core/oneapi_model_catalog.py`、`providers/free_model_discovery.py`、`provider_watchdog.py` | 目录是可用性观测，不是任务胜任证据 |
| 执行/协议 | `MinerPool.chat`、`OpenAICompatibleProvider`、`OneAPIProvider` | 复用调用和 fallback 收据；新增可选主机绑定 |
| 有工具的执行器与结果 | `core/worker_router.py`、`core/opencode_worker.py`、`core/task_roles.py`、`core/outcome_receipt.py` | 工具执行仍归 Worker，验收仍归原任务治理，不由 HTTP 200 替代 |
| 连续性 | AceDaemon / MemoryGateway；结构化 checkpoint、个人适配器另有候选 | 不把个人指纹及私有记忆转发给网关；更换算力不更换用户和身份 |

## 历史证据与边界

- `08_ARCHAEOLOGY/ops/ACE_PROXY_FORENSICS_REPORT.md` 2026-07-01 已记录 ACE Proxy、BackendPool、TaskProfile 及模型 ID 不一致引发的失败；这是历史取证，不是可运行代理源码。
- `research/model_pool_transport_closure_20260908.json` 记录 3000 OneAPI/LiteLLM、3002 Responses 兼容层在 2026-09-08 的目录和实际 HTTP 200 收据；能力路由仍由上游拥有，生产晋升标为待证据。两个端口不能互相证明健康。
- `docs/ACE_R1_PORT_BOUNDARY_VS_DRAWERS_20260912.md` 将 Zola 列为第三方 checkout；`08_GOVERNANCE/loop_guardian/dead_task_census_20261015.json` 记录 3001 的旧启动任务失效且目标文件缺失。10 月的成功与后续失效可以同时成立。不能从这些收据声称目前在线。
- `core/miner_pool/providers/opencode_cli.py` 是后续真实代码：直接启动 OpenCodeWorker；工作目录为临时目录，停用 ACE 手册 staging。但临时目录并不是 OS 权限隔离，不能据此视为无工具模型 API。历史 Mac 映射、proxy_flexible.py、executor_flexible.py、web_service.py 与 3001 relay 的完整原始实现依然未恢复。PR #12 的蓝图保留历史线索，本文不制造历史继承事实。
- 不复活失效服务，不复制账号、凭据、历史用户内容，不接管第三方 App 或其流量。未来宿主通过其正式可配置 API 接入。

## 可运行的第一步

现有 synthesis / classification 等 profile 把 3001 代理和 CLI twin 放在模型候选队列中。不受限制的原有 fallback 可能从 HTTP 模型通道转成启动一个 Agent；从文本返回不能判断执行边界。新入口仍是 `MinerPool.chat`，由已授权的宿主控制面传入 **精确已验证模型路线与配置端点**：

```python
result = existing_pool.chat(
    task_type="synthesis",
    messages=[{"role": "user", "content": "Public synthetic question"}],
    data_boundary={"data_class": "PUBLIC"},
    model_api_route_pins={
        "glm:glm-4-flash": "https://example.invalid/v1",
        "nim:nvidia/nemotron-3-ultra-550b-a55b": "https://backup.invalid/v1",
    },
)
```

上面为合成示例，必须换成当前已授权且验证过的配置。此参数不是由 prompt、外部客户端请求体或模型决定的权限；没有接入可远程调用的新 HTTP 服务。旧调用不传参数时保持现有行为（`LEGACY_PROFILE`），不会突然停掉原有免费任务。严格入口通过现有 profile、watchdog、数据门与 retry 调度：

1. route pin 缺失/非法、端点变化、不在准入候选中不调用。明确 agent executor / known agent-relay 即使被误列入 pin 也拒绝。未知 adapter 不等于模型 API。
2. 严格入口不将 Agent CLI 当 API fallback；重试只在允许的模型/配置端点集合内。选定 spec 仍需通过原路由，不信任手造 spec。
3. 每次调用收据标记传输类型；严格入口要求响应显式返回对应模型 label，没有 label、替换 label 或工具调用结果不得视为成功。没有把工具调用交给 proxy 执行。
4. 模型报告的 label 只是标签证据，并非权重指纹或上游鉴定；HTTP adapter 也不证明网关内部绝无 Agent、透明 fallback、协议转换或重定向。固定的是本地配置绑定；受信任网关自身还需独立后端证据、独立用量和路由收据，不能仅凭端点或 `/models` 自证。3000 可以在完成独立验证后被明确绑定，3001 历史 agent relay 不作为 model API。
5. 不改变 PRIVATE/CORE 与 STRUCTURE/CAPABILITY 外发限制，不保留请求正文、密钥和 endpoint 在新增路由证据中；不写记忆、不授予权限。

## 后续最小验收闭环

- 在已授权的主机上找回实际 3000/3002 launcher/config 或采用其正式开放接口，核验协议及当前每条 backend，独立绑定并核对响应标签与用量。确认 fallback 是否由 ACE 显式管理（网关内部不应无证据地换模型）。
- 若需要使用 OpenCode，作为受授权 Worker 单列工具、文件、网络、执行结果和验收；如果要使用其纯模型资源，优先官方模型接口或能证明只做传输的中继，不从 Agent 会话伪装成 API。免费不是权限。
- 主机配置建立严格入口 pin 的可信来源后，再把一个现有受控任务接入，复跑模型切换、失效、拒绝与恢复四种现场情况。此次没有切换现有生产 caller、没有新增网络入口、没有启用新后台进程；multi_chat 和其他 legacy 调用尚不使用严格 pin。
- 跨模型连续性另需同一独立 ACE 身份/任务检查点在两个真实模型上的对照，保持个人指纹本地与出站批准边界。通过适配器和路由的验证不是认知等价或用户体验验收。
