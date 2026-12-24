#!/usr/bin/env python3
"""
ACE 自动考古主循环（Daemon v2 — 深度挖矿版）

TRAE 负责叫醒，ACE 自己决定今天挖什么、怎么挖、挖多少。

决策优先级：
1. 发现已知大矿（eco_layer、Ω-FINAL）→ 按每日定量深挖
2. 发现新文件/新路径 → 扫描 + 概念提取
3. 词库有明显缺口 → 从已有材料中补全
4. 都没有 → 今日无新增，不强行产出

每日挖矿预算：不会一次挖完，可持续生长。
"""

import json
import hashlib
import os
import signal
import sys
import time
import traceback
import uuid
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from collections import defaultdict
from threading import Event, Thread

base_dir = Path(__file__).parent
sys.path.insert(0, str(base_dir))

# The archivist window's name in the shared substrate. Every record the
# lifecycle deposits says this window put it there; before this, all of them
# were anonymous and a reader could not tell the daemon's own learning from a
# helper's.
DEPOSITING_LANE = "daemon-archivist"

from core.identity import Identity
from core.lexicon import Lexicon
from core.memory_index import MemoryIndex
from core.memory_gateway import MemoryGateway
from core.disk_scanner import DiskScanner
from core.eco_parser import EcoLayerParser
from core.slice_clusterer import SliceClusterer
from core.archaeology_exporter import ArchaeologyExporter
from core.repo_syncer import RepoSyncer
from core.core_syncer import CoreSyncer
from core.task import Task, TaskPool
from core.task_roles import Observer, Researcher, Validator, Archivist, Guardian
from core.task_creator import TaskCreator
from core.fragment_index import FragmentIndex
from core.file_scanner import FileScanner
from core.knowledge_reuse import (
    KnowledgeReuseGate,
    artifact_contributions,
    build_daily_report,
    write_report,
)
from core.mine_seed_scanner import MineSeedScanner
from core.heartbeat import Heartbeat
from core.self_healing import SelfHealing
from core.web_scout import WebScout
from core.local_archaeologist import LocalArchaeologist
from core.skill_generator import SkillGenerator
from core.observation import RuntimeObserver
from core.observation_to_task import ObservationToTaskConverter
from core.self_evolution import SelfEvolutionCoordinator
from core.closed_loop_engine import ClosedLoopEngine
from core.closed_loop_background import ClosedLoopBackgroundRunner
from core.inquiry_pipeline import InquiryPipeline
from core.host_session_observer import observe_host_sessions
from core.discovery import DiscoveryCandidate, DiscoveryMode
from core.model_work_discovery import ModelWorkDiscovery
from core.daily_growth import DailyGrowthLedger
from core.finance_work_windows import FinanceWorkWindows
from core.public_sentiment_observation import PublicSentimentObservation
from core.daily_shift import DailyShift
from core.hourly_service import HourlyTaskService
from core.continuity_audit import ContinuityAuditor
from core.free_zone_model_shift import FreeZoneModelShift
from core.free_zone_autonomy import FreeZoneAutonomy
from core.free_zone_roundtable import FreeZoneRoundtable
from core.free_zone_social_room import FreeZoneSocialRoom
from core.free_zone_external_reviewer import FreeZoneExternalReviewer
from core.sandbox_society import SandboxSociety
from core.reality_gap_relay import RealityGapRelay
from core.free_zone_loop_status import FreeZoneLoopStatus
from core.free_zone_reflection_relay import FreeZoneReflectionRelay
from core.daily_learning import DAILY_LEARNING_OBSERVATION_LIMIT, DailyLearningLoop
from core.open_source_learning import OpenSourceLearningBacklog
from core.open_source_learning import CATALOG as OPEN_SOURCE_CATALOG
from core.governed_external_miner import GovernedExternalMiner
from core.external_learning_discovery import ExternalLearningDiscovery
from core.autonomous_work_allocation import AutonomousWorkAllocation
from core.stock_discovery_sources import StockDiscoverySources
from core.stock_data_reliability import StockDataBenchmark
from core.governance.evidence_registry import EvidenceRegistry
from core.governance.knowledge_governor import Governor
from core.governance.knowledge_lifecycle import LifecycleManager
from core.miner_pool.miner_pool import MinerPool
from core.miner_pool.model_router import ModelRouter
from core.repository_curator import RepositoryCurator
from core.similarity_engine import SimilarityEngine
from core.value_scorer import ValueScorer
from core.sync_manager import SyncManager
from core.provider_usage_reconciliation import refresh_latest_usage_report, safe_source_error_status
from core.outcome_receipt import OutcomeReceiptRecorder
from core.policy_feedback import PolicyCardStore
from core.video_kingdom_dispatch import VideoKingdomDispatch
from core.video_kingdom_consumer import VideoKingdomConsumer
from core.runtime_continue_gate import evaluate_daemon_boundary
from core.runtime_cognitive_think import evaluate_daemon_cognitive_think
from core.workspace_write_lock import WorkspaceWriteLock
from core.config import load_config

from core.experience_deposition import ExperienceDeposition
from core.learning_return_bridge import LearningReturnBridge
from core.video_learning_bridge_backlog import VideoLearningBridgeBacklog
from core.evolution_kernel import route_learning


# Mine-seed discovery can walk several broad, operator-owned directories.
# A daemon process only needs the answer once for a given checkout parent.
# Scope the cache to that parent (rather than globally) so temporary test
# workspaces cannot suppress discovery for the real ACE checkout.
_MINE_SEED_DISCOVERY_CACHE: Dict[str, Optional[str]] = {}
_ECO_FALLBACK_DISCOVERY_CACHE: Dict[str, List[str]] = {}
_OMEGA_FALLBACK_DISCOVERY_CACHE: Dict[str, List[str]] = {}


DAILY_BUDGET = {
    "eco_narrative": 100,
    "eco_behavioral": 150,
    "eco_structural": 100,
    "eco_transactional": 150,
    "eco_free_zone": 200,
    "slice_overview": 1,
    "slice_by_file": 1,
    "slice_by_category": 1,
    "disk_scan_paths": 2,
    "concept_extraction_budget": 10,
}


class AceDaemon:
    """ACE 自动考古主循环 v2 — 深度挖矿版"""

    @property
    def memory_index(self):
        """Compatibility alias for the one governed memory gateway."""
        return self.memory_gateway

    @memory_index.setter
    def memory_index(self, gateway):
        # Older tests and integrations construct AceDaemon via __new__ and
        # assign memory_index directly. Keep that assignment on the same
        # single backend instead of creating a second path.
        self.memory_gateway = gateway

    def __init__(self, base_dir: Path, config: dict):
        self.base_dir = base_dir
        self.config = config
        self.repository_sync_enabled = bool(
            config.get("runtime", {}).get("allow_repository_sync", False)
        )
        # External material is untrusted input.  Keep the legacy WebScout
        # disabled until an operator explicitly opts in; the governed local
        # archaeology and curated learning backlog remain available by default.
        self.external_learning_enabled = bool(
            config.get("runtime", {}).get("allow_external_learning", False)
        )
        # The old WebScout entrypoint owns its own task and knowledge writes.
        # It is not part of the governed DailyLearning contract and therefore
        # needs a distinct, deliberately exceptional opt-in.
        self.legacy_web_scout_enabled = bool(
            config.get("runtime", {}).get("allow_legacy_web_scout", False)
        )
        # This telemetry reader is opt-in so isolated unit/runtime tests never
        # reach into an operator Downloads folder.  Production may enable it,
        # but it remains read-only and cannot influence routing or finance.
        self.provider_usage_reconciliation_enabled = bool(
            config.get("runtime", {}).get("provider_usage_reconciliation_enabled", False)
        )
        learning_config = config.get("runtime", {}).get("external_learning", {})
        self.external_learning_discovery = (
            ExternalLearningDiscovery(
                sources=learning_config.get("sources") if isinstance(learning_config, dict) else None,
            )
            if self.external_learning_enabled
            else None
        )
        data_cfg = config.get("data", {})
        self.data_dir = (base_dir / data_cfg.get("memory_cache_dir", "06_RUNTIME/ace/data/memory")).resolve()
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.identity = Identity(base_dir, config)
        self.lexicon = Lexicon(self.data_dir, self.identity)
        # All production readers/writers receive this one compatibility facade.
        # Its sole backend remains MemoryIndex; the staged MemoryKernel is not
        # part of this runtime path and cannot be selected implicitly.
        self.memory_gateway = MemoryGateway(
            MemoryIndex(self.data_dir, self.identity, self.lexicon)
        )
        # Keep the old attribute as an identity alias for existing status/tests;
        # there is still exactly one gateway and one underlying backend.
        self.memory_index = self.memory_gateway
        self.disk_scanner = DiskScanner(self.identity, self.lexicon, self.memory_gateway)

        self.state_file = self.data_dir / "daemon_state.json"
        self._state_persistence_degraded = False
        self._last_state_persistence_snapshot = None
        self.state = self._load_state()

        self.concept_miner = None
        try:
            from core.concept_miner import ConceptMiner
            self.concept_miner = ConceptMiner(self.lexicon)
        except ImportError as error:
            self._log_error("concept_miner_init", str(error))

        self.eco_parser = None
        self.slice_clusterer = None
        self.exporter = None
        self.syncer = None
        self.core_syncer = None
        self.task_pool = None
        self.observer = None
        self.researcher = None
        self.validator = None
        self.archivist = None
        self.guardian = None
        self.event_listener = None
        self.experience_deposition = None
        # One Governor instance for the whole runtime.  It resolves the
        # canonical root itself, so its dedup search and record file match
        # the store that ExperienceDeposition actually writes.
        self.knowledge_governor = Governor(str(base_dir / "06_RUNTIME" / "ace"))
        self.outcome_receipt_recorder = OutcomeReceiptRecorder()
        self.learning_return_bridge = None
        self.policy_card_store = PolicyCardStore(self.data_dir / "policy_feedback")
        self.task_creator = None
        self.fragment_index = None
        self.file_scanner = None
        self.mine_seed_scanner = None
        self.web_scout = None
        self.governed_external_miner = None
        self.local_archaeologist = None
        self.skill_generator = None
        self.runtime_observer = None  # RO：持续观察者
        self.obs_to_task_converter = None  # Observation → Task 转换器
        self.self_evolution = None  # 主动发现→融合→提案协调器
        # 统一的“观察→验证→复盘→晋升/回滚”收口引擎。它不拥有第二套
        # TaskPool，也不会在没有结构化输入时自行修改生产配置。
        self.closed_loop_engine = ClosedLoopEngine(base_dir)
        self.closed_loop_background = None
        self._closed_loop_dry_run = False
        self.discovery_mode = None
        self.daily_learning = None
        self.daily_growth = None
        self.finance_work_windows = None
        self.daily_shift = None
        self.hourly_task_service = None
        # A hash-bound auditor records the continuity of the whole portable
        # motherplate.  It observes; it never becomes a second runtime or
        # changes TaskPool / Admission authority.
        self.continuity_auditor = ContinuityAuditor(base_dir)
        self.reality_gap_relay = RealityGapRelay(base_dir)
        self.free_zone_reflection_relay = None
        self.free_zone_loop_status = FreeZoneLoopStatus(base_dir)
        self.miner_pool = None
        self.model_router = None
        self.repository_curator = None  # 仓库馆长（唯一有权决定同步的 Agent）
        self.lifecycle_lock_token = None
        self.daemon_lock_token = None
        self.daemon_lock_file = self.data_dir / ".daemon.lock"
        self.workspace_write_lock = WorkspaceWriteLock(
            self.base_dir,
            owner_id="ace_daemon",
        )
        self.workspace_lock_conflict = None
        self.shutdown_event = Event()
        self.shutdown_reason = ""
        self.run_id = ""
        self._init_miners()
        self._init_export_sync()
        self._init_task_lifecycle()

    def _init_miners(self):
        """尝试初始化各挖矿模块（找不到文件也不报错，跳过即可）"""
        eco_candidates = self._find_eco_layer()
        if eco_candidates:
            try:
                self.eco_parser = EcoLayerParser(
                    eco_candidates[0],
                    lexicon=self.lexicon,
                    memory_index=self.memory_gateway,
                )
                if self.eco_parser.load():
                    pass
                else:
                    self.eco_parser = None
            except Exception:
                self.eco_parser = None

        omega_candidates = self._find_omega_final()
        if omega_candidates:
            try:
                self.slice_clusterer = SliceClusterer(
                    omega_candidates[0],
                    lexicon=self.lexicon,
                    memory_index=self.memory_gateway,
                )
                if self.slice_clusterer.load():
                    pass
                else:
                    self.slice_clusterer = None
            except Exception:
                self.slice_clusterer = None

        self.mine_seed_path = None

    def _init_export_sync(self):
        """初始化导出器和同步器（找不到mine-seed也不报错）"""
        mine_seed_path = self._find_mine_seed()
        if mine_seed_path:
            self.mine_seed_path = mine_seed_path
            if self.repository_sync_enabled:
                try:
                    self.exporter = ArchaeologyExporter(
                        ace_base_dir=self.base_dir,
                        mine_seed_path=mine_seed_path,
                    )
                    self.syncer = RepoSyncer(repo_path=mine_seed_path)
                except Exception:
                    self.exporter = None
                    self.syncer = None

        if (self.base_dir / ".git").exists() and self.repository_sync_enabled:
            try:
                self.core_syncer = CoreSyncer(
                    repo_path=str(self.base_dir),
                    remote="origin",
                    branch="main",
                    debounce_minutes=60,
                    data_class=os.environ.get("ACE_CORE_SYNC_DATA_CLASS", "PRIVATE"),
                )
            except Exception as e:
                self._log_error("core_syncer_init", str(e))
                self.core_syncer = None

        if (self.base_dir / ".git").exists():
            try:
                curator_data_dir = self.base_dir / "06_RUNTIME" / "ace" / "data" / "curator"
                mine_seed_str = str(self.mine_seed_path) if self.mine_seed_path else ""
                ace_core_str = str(self.base_dir)
                sim_engine = SimilarityEngine(str(curator_data_dir))
                val_scorer = ValueScorer(data_dir=str(curator_data_dir))
                sync_mgr = (
                    SyncManager(data_dir=str(curator_data_dir))
                    if self.repository_sync_enabled
                    else None
                )

                self.repository_curator = RepositoryCurator(
                    ace_runtime_dir=ace_core_str,
                    mine_seed_dir=mine_seed_str,
                    ace_core_dir=ace_core_str,
                    similarity_engine=sim_engine,
                    value_scorer=val_scorer,
                    sync_manager=sync_mgr,
                    data_dir=str(curator_data_dir),
                )
                print(f"[Curator] 仓库馆长已初始化 (数据目录: {curator_data_dir})")
            except Exception as e:
                self._log_error("curator_init", str(e))
                self.repository_curator = None
                print(f"[Curator] 初始化失败: {e}")
    def _init_task_lifecycle(self):
        """初始化任务生命周期系统"""
        try:
            task_pool_dir = self.base_dir / "task_pool"
            self.task_pool = TaskPool(str(task_pool_dir))
            # Free Zone 独立 TaskPool，隔离实验任务与生产任务
            freezone_pool_dir = self.base_dir / "task_pool_freezone"
            self.freezone_task_pool = TaskPool(str(freezone_pool_dir))
            # The relay writes ACE-side verification tasks, so its target must be
            # a pool the lifecycle actually serves. It was pointed at
            # freezone_task_pool, which no Researcher, Validator, or Archivist
            # reads: 67 tasks landed in pending and were never touched again,
            # while the same creator's 16 earlier tasks in the MAIN pool had gone
            # through the full lifecycle. Isolation for free-zone work is carried
            # by the admission metadata (production_integration False, next gate
            # EXISTING_ACE_ADMISSION), never by an unserved pool.
            self.free_zone_reflection_relay = FreeZoneReflectionRelay(
                self.base_dir,
                sandbox_root=self.base_dir / "07_SANDBOX" / "free_research",
                task_pool=self.task_pool,
            )
            # Canonical Knowledge writer.  Constructed before the Guardian so
            # the promotion gate can consult historical lessons.  Observer and
            # Researcher deliberately stay unwired: Observer's use of this
            # store is a knowledge-count heuristic that manufactures review work
            # every cycle (Work Conservation), and reuse of archived knowledge
            # already has one owner, ``core/knowledge_reuse.py``, wired as
            # ``_run_knowledge_reuse_stage``.  A second, keyword-based reuse
            # path would be a parallel architecture, not a repair.
            knowledge_dir = self.base_dir / "09_KNOWLEDGE"
            self.experience_deposition = ExperienceDeposition(str(knowledge_dir))
            self.observer = Observer(
                task_pool=self.task_pool,
                lexicon=self.lexicon,
                memory_index=self.memory_gateway,
                daemon_state=self.state,
            )
            model_state_dir = self.base_dir / "06_RUNTIME" / "ace" / "data" / "miner_pool"
            miner_assets_path = self.config.get("runtime", {}).get("miner_pool_assets_path")
            self.miner_pool = MinerPool(
                coze_assets_path=miner_assets_path,
                state_dir=str(model_state_dir),
            )
            self.researcher = Researcher(
                task_pool=self.task_pool,
                lexicon=self.lexicon,
                memory_index=self.memory_gateway,
                eco_parser=self.eco_parser,
                slice_clusterer=self.slice_clusterer,
                llm_router=self.miner_pool,
                run_id_supplier=lambda: self.run_id,
                policy_card_store=self.policy_card_store,
            )
            self.validator = Validator(
                task_pool=self.task_pool,
                lexicon=self.lexicon,
                memory_index=self.memory_gateway,
                llm_router=self.miner_pool,
                run_id_supplier=lambda: self.run_id,
            )
            # 验证不通过时自动向 MinerPool 发起有限轮次的质询；质询只能
            # 补证据和形成问题包，不能直接批准、改生产配置或绕过 Guardian。
            self.inquiry_pipeline = InquiryPipeline(
                validator=self.validator,
                researcher=self.researcher,
                llm_engine=self.miner_pool,
                max_rounds=3,
            )
            self.archivist = Archivist(
                task_pool=self.task_pool,
                memory_index=self.memory_gateway,
                lexicon=self.lexicon,
            )
            # Guardian is the last gate before long-term knowledge, so it must
            # be able to see historical lessons before judging a promotion.
            self.guardian = Guardian(
                task_pool=self.task_pool,
                lexicon=self.lexicon,
                memory_index=self.memory_gateway,
                experience_deposition=self.experience_deposition,
            )
            self.event_listener = None
            configured_video_root = self.config.get("runtime", {}).get("video_kingdom_root")
            self.learning_return_bridge = LearningReturnBridge(
                self.base_dir,
                video_root=configured_video_root,
            )
            fragment_dir = self.base_dir / "02_FRAGMENT_INDEX"
            self.fragment_index = FragmentIndex(str(fragment_dir))
            # Automatic production archaeology stays inside the authorized
            # workspace that contains this ACE checkout.  Operator folders
            # such as Downloads require a separate, explicitly scoped input;
            # they must never become daemon scan roots by default.
            scan_roots = [self.base_dir.parent]
            self.file_scanner = FileScanner(
                task_pool=self.task_pool,
                fragment_index=self.fragment_index,
                scan_roots=scan_roots,
                max_depth=4,
            )
            # Archived-knowledge reuse. Off unless the config says otherwise,
            # and dry-run until it is told otherwise twice. It owns no
            # scheduler: the daily shift calls it per in-flight task.
            self.knowledge_reuse = KnowledgeReuseGate(
                base_dir=self.base_dir,
                task_pool=self.task_pool,
                settings=self.config.get("runtime", {}).get("knowledge_reuse", {}),
            )
            self.researcher.knowledge_reuse_gate = self.knowledge_reuse
            self._knowledge_reuse_day = ""
            self._knowledge_reuse_entries: list = []
            self._knowledge_reuse_attached = 0
            self._knowledge_reuse_contributions: list = []
            if self.mine_seed_path:
                state_file = self.base_dir / "02_FRAGMENT_INDEX" / ".mine_seed_state.json"
                self.mine_seed_scanner = MineSeedScanner(
                    mine_seed_path=str(self.mine_seed_path),
                    state_file=str(state_file),
                    max_new_commits=5,
                )

            # 初始化本地考古扫描器
            local_arch_state = self.base_dir / "06_RUNTIME" / "ace" / "data" / "local_archaeologist_state.json"
            self.local_archaeologist = LocalArchaeologist(
                base_dir=self.base_dir,
                lexicon=self.lexicon,
                memory_index=self.memory_gateway,
                task_pool=self.task_pool,
                state_file=local_arch_state,
            )

            # 外网内容只能由显式配置启用；默认不让不可信网页进入学习链。
            if self.legacy_web_scout_enabled:
                web_scout_state = self.base_dir / "06_RUNTIME" / "ace" / "data" / "web_scout_state.json"
                self.web_scout = WebScout(
                    base_dir=self.base_dir,
                    lexicon=self.lexicon,
                    memory_index=self.memory_gateway,
                    task_pool=self.task_pool,
                    state_file=web_scout_state,
                )

            # 初始化技能生成器
            skills_dir = self.base_dir / "09_KNOWLEDGE" / "skills"
            self.skill_generator = SkillGenerator(
                skills_dir=skills_dir,
                task_pool=self.task_pool,
            )

            # 初始化 task_creator，传入 skill_generator
            self.task_creator = TaskCreator(
                task_pool=self.task_pool,
                base_dir=self.base_dir,
                lexicon=self.lexicon,
                memory_index=self.memory_gateway,
                skill_generator=self.skill_generator,
            )

            # 初始化 RO（Runtime Observer）和 Observation → Task 转换器
            obs_data_dir = self.base_dir / "06_RUNTIME" / "ace" / "data" / "observations"
            self.runtime_observer = RuntimeObserver(str(obs_data_dir))
            self.obs_to_task_converter = ObservationToTaskConverter(
                observer=self.runtime_observer,
                task_pool=self.task_pool,
            )
            self.self_evolution = SelfEvolutionCoordinator(
                base_dir=self.base_dir,
                observer=self.runtime_observer,
                task_pool=self.task_pool,
            )
            self.closed_loop_background = ClosedLoopBackgroundRunner(
                engine=self.closed_loop_engine,
                miner_pool=self.miner_pool,
                task_pool=self.task_pool,
            )
            # Discovery and execution must observe the same routing authority.
            # Reusing the MinerPool router keeps provider health, capability
            # mapping, and fallback evidence on one control plane; the
            # compatibility fallback is only for legacy test doubles.
            self.model_router = getattr(self.miner_pool, "router", None) or ModelRouter()
            stock_discovery = StockDiscoverySources(
                observer=self.runtime_observer,
                base_dir=str(self.base_dir),
            )
            stock_benchmark = StockDataBenchmark(str(stock_discovery.evidence_dir))

            def refresh_finance_live_data():
                refreshed = stock_benchmark.refresh_live_operations(
                    rounds=1,
                    sources=("pytdx", "sina"),
                )
                refresh = refreshed.get("incremental_refresh", {})
                return {
                    "status": "completed",
                    "completed_at": refreshed.get("completed_at"),
                    "sources": refresh.get("sources", []),
                    "operations": refresh.get("operations", []),
                    "refreshed_probe_count": refresh.get("refreshed_probe_count", 0),
                    "benchmark_path": str(stock_benchmark.evidence_dir / "stock_data_benchmark_latest.json"),
                }
            self.discovery_mode = DiscoveryMode(
                task_pool=self.task_pool,
                observer=self.runtime_observer,
                base_dir=str(self.base_dir),
                model_router=self.model_router,
                candidate_sources=stock_discovery.candidate_sources(),
            )
            self.model_work_discovery = ModelWorkDiscovery(
                discovery=self.discovery_mode,
                report_path=str(
                    self.base_dir
                    / "06_RUNTIME"
                    / "ace"
                    / "data"
                    / "model_work_discovery_latest.json"
                ),
                evidence_revision_provider=stock_discovery.evidence_revision,
            )
            self.daily_growth = DailyGrowthLedger(
                self.task_pool,
                str(self.base_dir / "06_RUNTIME" / "ace" / "data" / "daily_growth_latest.json"),
            )
            self.finance_work_windows = FinanceWorkWindows(
                str(self.base_dir / "06_RUNTIME" / "ace" / "data"),
                observer=self.runtime_observer,
                data_refresh=refresh_finance_live_data,
                candidate_snapshot_provider=stock_discovery.early_opportunity_snapshot,
                # The daemon already owns the cycle cadence.  During the
                # moving discovery window each cycle must observe again so a
                # forming candidate can be captured before it becomes late.
                refresh_each_cycle=True,
                public_sentiment=PublicSentimentObservation(
                    str(self.base_dir / "06_RUNTIME" / "ace" / "data")
                ),
                # A stalled data-admission blocker routes one bounded review
                # task through the existing pool instead of repeating the
                # research action that already failed.
                task_pool=self.task_pool,
            )
            self.daily_shift = DailyShift(
                self.task_pool,
                str(self.base_dir / "06_RUNTIME" / "ace" / "data"),
            )
            self.hourly_task_service = HourlyTaskService(
                str(self.base_dir / "06_RUNTIME" / "ace" / "data")
            )
            governance_dir = self.base_dir / "08_GOVERNANCE"
            self.open_source_learning_backlog = OpenSourceLearningBacklog(self.task_pool)
            # 视频王国学习收据只通过 ACE Evolution Kernel 的单向桥进入既有
            # DailyLearningLoop；它不是第二任务池，也没有生产执行权。
            self.video_learning_bridge = VideoLearningBridgeBacklog(
                self.task_pool,
                governance_dir / "video_learning_bridge" / "packets.jsonl",
            )
            # 新的外部矿源入口是受治理的只读 WebScout，不启用旧旁路 WebScout。
            # 每个 daemon 周期最多抓取一个未处理仓库，之后仍由同一个
            # TaskPool → Researcher → Validator → Guardian 生命周期接管。
            governed_targets = [
                item for item in OPEN_SOURCE_CATALOG
                if "video" in (item.get("title", "") + item.get("objective", "")).lower()
                or item.get("id") in {"story-claw", "awesome-seedance", "arcreel-workbench", "huobao-drama-boundaries"}
            ]
            governed_cfg = self.config.get("runtime", {}).get("governed_external_mining", {})
            if not isinstance(governed_cfg, dict):
                governed_cfg = {}
            self.governed_external_miner = GovernedExternalMiner(
                base_dir=self.base_dir,
                task_pool=self.task_pool,
                miner_pool=self.miner_pool,
                targets=governed_targets,
                # 生产配置必须显式打开；临时/单测配置即使允许普通外部学习，
                # 也不能因为构造 daemon 就发起网络抓取。
                enabled=self.external_learning_enabled and governed_cfg.get("enabled", False),
                max_readme_chars=int(governed_cfg.get("max_readme_chars", 12000)),
                timeout=int(governed_cfg.get("timeout_seconds", 20)),
                revisit_after_hours=int(governed_cfg.get("revisit_after_hours", 168)),
                discovery_interval_hours=int(governed_cfg.get("discovery_interval_hours", 24)),
            )
            self.daily_learning = DailyLearningLoop(
                data_dir=str(self.data_dir / "daily_learning"),
                discovery=self.discovery_mode,
                converter=self.obs_to_task_converter,
                task_pool=self.task_pool,
                evidence_registry=EvidenceRegistry(str(governance_dir)),
                knowledge_governor=self.knowledge_governor,
                lifecycle_manager=LifecycleManager(str(governance_dir / "daily_learning_lifecycle.jsonl")),
                internal_candidate_sources=[
                    self._daily_learning_candidates,
                    self.video_learning_bridge.candidates,
                    self.open_source_learning_backlog.candidates,
                ],
                external_discoverer=(self.external_learning_discovery.discover if self.external_learning_discovery else None),
                learning_router=route_learning,
                knowledge_dir=str(self.base_dir / "09_KNOWLEDGE"),
            )
            self.lifecycle_lock_file = task_pool_dir / ".lifecycle.lock"
        except Exception as e:
            self._log_error("task_lifecycle_init", str(e))
            # Do not wipe a constructed TaskPool. Later-stage failures
            # (timezone, finance windows) must not kill the evening clock.

        self.heartbeat = Heartbeat(self.data_dir)
        self.self_healing = SelfHealing(self.data_dir)

    def _find_mine_seed(self) -> Optional[str]:
        """自动寻找 mine-seed 仓库 — 不硬编码路径"""
        cache_key = str(self.base_dir.parent.resolve())
        if cache_key in _MINE_SEED_DISCOVERY_CACHE:
            return _MINE_SEED_DISCOVERY_CACHE[cache_key]

        candidates = []

        trae_work = Path.home() / ".trae" / "work"
        if trae_work.exists():
            try:
                for repo_dir in trae_work.glob("*/repos/mine-seed"):
                    repo_dir = repo_dir.resolve()
                    git_dir = repo_dir / ".git"
                    if git_dir.exists():
                        candidates.append(str(repo_dir))
            except Exception:
                pass

        search_roots = [
            self.base_dir.parent,
            Path.home() / "Documents",
            Path.home() / "projects",
            Path.home() / "workspace",
        ]
        for root in search_roots:
            if not root.exists():
                continue
            try:
                for p in root.rglob("mine-seed/.git"):
                    if p.is_dir():
                        candidates.append(str(p.parent))
                        if len(candidates) >= 3:
                            return candidates[0]
            except Exception:
                pass

        result = candidates[0] if candidates else None
        _MINE_SEED_DISCOVERY_CACHE[cache_key] = result
        return result

    def _repository_sync_status(self) -> str:
        """Describe export/sync readiness without conflating it with discovery."""
        if not self.mine_seed_path:
            return "mine_seed_not_found"
        if not self.repository_sync_enabled:
            return "sync_disabled_but_mine_seed_found"
        if not self.exporter or not self.syncer:
            return "sync_initialization_failed"
        return "sync_ready"

    def _find_eco_layer(self) -> List[str]:
        """自动寻找 eco_layer.json — 不硬编码路径"""
        local_candidates = self._discover_json_files([self.base_dir], "eco_layer*.json")
        if local_candidates:
            return local_candidates

        search_roots = [
            self.base_dir.parent,
            Path.home() / "Downloads",
            Path.home() / "Desktop",
        ]
        cache_key = "|".join(str(root.resolve()) for root in search_roots)
        if cache_key not in _ECO_FALLBACK_DISCOVERY_CACHE:
            _ECO_FALLBACK_DISCOVERY_CACHE[cache_key] = self._discover_json_files(
                search_roots, "eco_layer*.json"
            )
        return list(_ECO_FALLBACK_DISCOVERY_CACHE[cache_key])

    def _find_omega_final(self) -> List[str]:
        """自动寻找 Ω-FINAL — 不硬编码路径"""
        keywords = ["omega_final", "Ω_FINAL", "R1_Ω", "r1_final", "final_state"]
        local_candidates = self._discover_json_files([self.base_dir], "*.json", keywords)
        if local_candidates:
            return local_candidates

        search_roots = [
            self.base_dir.parent,
            Path.home() / "Downloads",
            Path.home() / "Desktop",
        ]
        cache_key = "|".join(str(root.resolve()) for root in search_roots)
        if cache_key not in _OMEGA_FALLBACK_DISCOVERY_CACHE:
            _OMEGA_FALLBACK_DISCOVERY_CACHE[cache_key] = self._discover_json_files(
                search_roots, "*.json", keywords
            )
        return list(_OMEGA_FALLBACK_DISCOVERY_CACHE[cache_key])

    @staticmethod
    def _discover_json_files(search_roots: List[Path], pattern: str,
                             keywords: Optional[List[str]] = None) -> List[str]:
        candidates = []
        for root in search_roots:
            if not root.exists():
                continue
            try:
                for path in root.rglob(pattern):
                    if not path.is_file():
                        continue
                    if keywords and not any(keyword.lower() in path.name.lower() for keyword in keywords):
                        continue
                    candidates.append(str(path))
                    if len(candidates) >= 3:
                        return candidates
            except Exception:
                pass
        return candidates

    def _load_state(self) -> dict:
        if not self.state_file.exists():
            for temporary in self.data_dir.glob(f"{self.state_file.name}.*.tmp"):
                try:
                    with open(temporary, "r", encoding="utf-8") as f:
                        state = json.load(f)
                    os.replace(temporary, self.state_file)
                    return state
                except (OSError, ValueError, json.JSONDecodeError):
                    continue
            return {
                "last_run": None,
                "last_backup": None,
                "last_scan_paths": {},
                "last_lexicon_count": 0,
                "last_memory_count": 0,
                "daily_summaries": [],
                "discovered_paths": [],
                "mining_progress": {
                    "eco_layer": {},
                    "slices": {},
                },
                "errors": [],
            }
        try:
            with open(self.state_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError, json.JSONDecodeError) as error:
            for temporary in self.data_dir.glob(f"{self.state_file.name}.*.tmp"):
                try:
                    with open(temporary, "r", encoding="utf-8") as f:
                        state = json.load(f)
                    os.replace(temporary, self.state_file)
                    return state
                except (OSError, ValueError, json.JSONDecodeError):
                    continue
            raise RuntimeError(f"无法恢复 daemon_state.json: {error}") from error

    def _save_state(self):
        temporary = self.state_file.with_suffix(f".json.{uuid.uuid4().hex}.tmp")
        with open(temporary, "w", encoding="utf-8") as f:
            json.dump(self.state, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        # Windows scanners/readers may briefly hold the destination without
        # changing its contents.  A single sharing denial must not kill the
        # sole daemon after the complete temporary state has been fsynced.
        # Retry only the known transient access/share errors; every other I/O
        # failure still propagates, and the temp file remains recoverable when
        # the bounded retry budget is exhausted.
        for attempt in range(5):
            try:
                os.replace(temporary, self.state_file)
                return
            except OSError as error:
                transient = isinstance(error, PermissionError) or getattr(
                    error, "winerror", None
                ) in {5, 32, 33}
                if not transient or attempt == 4:
                    if transient:
                        # A scanner/editor can hold the destination briefly on
                        # Windows.  The fully fsynced snapshot remains in the
                        # same directory and _load_state() can recover it on
                        # the next lifecycle boundary.  Do not kill the sole
                        # daemon merely because this checkpoint could not be
                        # published atomically right now.
                        self._state_persistence_degraded = True
                        self._last_state_persistence_snapshot = str(temporary)
                        return
                    raise
                time.sleep(0.05 * (2 ** attempt))

    def _begin_cycle_progress(self) -> None:
        self.state["cycle_progress"] = {
            "current_stage": None,
            "started_at": datetime.now().isoformat(),
            "completed_stages": [],
        }
        self._save_state()

    def _start_cycle_stage(self, stage: str) -> float:
        progress = self.state.setdefault("cycle_progress", {})
        progress["current_stage"] = stage
        self._save_state()
        return time.monotonic()

    def _complete_cycle_stage(self, stage: str, started_at: float) -> None:
        progress = self.state.setdefault("cycle_progress", {})
        completed = progress.setdefault("completed_stages", [])
        completed.append({
            "stage": stage,
            "duration_seconds": round(time.monotonic() - started_at, 6),
            "completed_at": datetime.now().isoformat(),
        })
        progress["current_stage"] = None
        self._save_state()

    def _finalize_cycle(self, outcome: str, reason: str = "") -> None:
        """Persist an explicit cycle terminal state for every exit path."""
        progress = self.state.setdefault("cycle_progress", {})
        current = progress.get("current_stage")
        if current:
            progress.setdefault("completed_stages", []).append({
                "stage": current,
                "outcome": outcome,
                "reason": reason,
                "completed_at": datetime.now().isoformat(),
            })
        progress["current_stage"] = None
        progress["cycle_status"] = outcome
        progress["stop_reason"] = reason
        progress["finished_at"] = datetime.now().isoformat()
        self._save_state()
        daily_shift = getattr(self, "daily_shift", None)
        if daily_shift is not None:
            try:
                daily_shift.build(daemon_state_path=str(self.state_file))
            except Exception as error:
                self._log_error("daily_shift_terminal_refresh", str(error))

    def _recover_stale_cycle(self) -> None:
        """Close a cycle left open by an interrupted or killed prior run."""
        progress = self.state.get("cycle_progress", {})
        if not isinstance(progress, dict) or not progress.get("current_stage"):
            return
        stale_run_id = self.state.get("run_id")
        reason = f"stale_cycle_recovered:{progress.get('current_stage')}"
        progress.setdefault("completed_stages", []).append({
            "stage": progress.get("current_stage"),
            "outcome": "interrupted",
            "reason": reason,
            "previous_run_id": stale_run_id,
            "completed_at": datetime.now().isoformat(),
        })
        progress["current_stage"] = None
        progress["cycle_status"] = "interrupted"
        progress["stop_reason"] = reason
        progress["finished_at"] = datetime.now().isoformat()
        self.state["last_exit_reason"] = reason
        self.state["last_exit_time"] = datetime.now().isoformat()
        self._save_state()

    def _start_stage_heartbeat(self, stage: str, interval_seconds: float = 15.0):
        """Keep the liveness proof fresh while a synchronous stage is running.

        Curator work can legitimately take minutes.  The daemon loop must not
        block the only heartbeat writer during that interval, otherwise an
        external observer cannot distinguish slow work from a dead process.
        This is a liveness-only pulse; it does not schedule work or alter the
        cycle state machine.
        """
        stop_event = Event()

        def pulse():
            while not stop_event.wait(interval_seconds):
                self.heartbeat.beat(reason=f"stage:{stage}")
                self.heartbeat.status["current_stage"] = stage
                self.heartbeat.status["stage_heartbeat_at"] = datetime.now().isoformat()
                self.heartbeat._save()

        self.heartbeat.beat(reason=f"stage:{stage}")
        self.heartbeat.status["current_stage"] = stage
        self.heartbeat.status["stage_heartbeat_at"] = datetime.now().isoformat()
        self.heartbeat._save()
        thread = Thread(target=pulse, name=f"ace-{stage}-heartbeat", daemon=True)
        thread.start()
        return stop_event, thread

    @staticmethod
    def _stop_stage_heartbeat(handle) -> None:
        if not handle:
            return
        stop_event, thread = handle
        stop_event.set()
        thread.join(timeout=2.0)

    def request_shutdown(self, reason: str) -> None:
        if not self.shutdown_event.is_set():
            self.shutdown_reason = reason
            self.shutdown_event.set()

    def _handle_shutdown_signal(self, signum, frame) -> None:
        self.shutdown_event.set()

    def _install_shutdown_handlers(self) -> Dict[int, Any]:
        handlers = {}
        for signal_name in ("SIGINT", "SIGTERM", "SIGBREAK"):
            value = getattr(signal, signal_name, None)
            if value is None:
                continue
            try:
                handlers[value] = signal.getsignal(value)
                signal.signal(value, self._handle_shutdown_signal)
            except (ValueError, OSError):
                pass
        return handlers

    def _restore_shutdown_handlers(self, handlers: Dict[int, Any]) -> None:
        for signum, handler in handlers.items():
            try:
                signal.signal(signum, handler)
            except (ValueError, OSError):
                pass

    def _checkpoint_shutdown(self, reason: str) -> None:
        exit_time = datetime.now().isoformat()
        self.heartbeat.mark_stopping(
            reason=reason,
            pid=os.getpid(),
            run_id=self.run_id,
            exit_time=exit_time,
        )
        self.state["last_exit_reason"] = reason
        self.state["last_exit_time"] = exit_time
        self.state["pid"] = os.getpid()
        self.state["run_id"] = self.run_id
        outcome = "failed" if reason.startswith("fatal_error:") else (
            "handoff_required" if reason == "CONTINUE_GATE_CLOSED" else (
                "interrupted" if reason in {"keyboard_interrupt", "shutdown_requested"} else "completed"
            )
        )
        self.state["run_status"] = outcome
        self._finalize_cycle(outcome, reason)
        self._save_state()
        if reason.startswith("fatal_error:"):
            self.heartbeat.mark_dead(
                reason=reason,
                pid=os.getpid(),
                run_id=self.run_id,
                exit_time=exit_time,
            )

    def _checkpoint_startup(self) -> None:
        """Persist the identity of the live run before its first cycle starts."""
        # Keep the previous terminal record as geological evidence, but bind it
        # explicitly to the previous run so dashboards cannot present an old
        # crash as the status of the just-started daemon.
        if self.state.get("last_exit_reason") or self.state.get("last_exit_time"):
            self.state["previous_run_exit"] = {
                "run_id": self.state.get("run_id"),
                "reason": self.state.get("last_exit_reason"),
                "at": self.state.get("last_exit_time"),
                "recorded_at": datetime.now().isoformat(),
            }
        self.state["pid"] = os.getpid()
        self.state["run_id"] = self.run_id
        self.state["run_started_at"] = datetime.now().isoformat()
        self.state["run_status"] = "alive"
        # A newly started daemon is a fresh continuation context.  A prior
        # handoff receipt must never silently authorize the old context.
        self.state["continuation_context_fresh"] = True
        self.state["continue_gate_failure_count"] = 0
        self.state["continue_gate_prior_attempt_without_receipt"] = False
        # A fresh process gets one chance to re-probe the configured local
        # model gateway.  Do not inherit a stale provider-degraded latch from
        # a previous run and close the gate before the health probe executes.
        self.state["continue_gate_provider_degraded"] = False
        self.state["continue_gate_fallbacks_configured"] = True
        continuity_auditor = getattr(self, "continuity_auditor", None)
        if continuity_auditor is not None:
            try:
                snapshot = continuity_auditor.current_anchor_snapshot()
                self.state["loaded_anchor_set_sha256"] = snapshot["anchor_set_sha256"]
                self.state["loaded_anchor_snapshot_at"] = datetime.now().isoformat()
                self.state["loaded_anchor_snapshot_reasons"] = snapshot["reason_codes"]
            except Exception as error:
                # Missing adoption evidence must remain visible rather than
                # being replaced with a guessed disk version.
                self.state.pop("loaded_anchor_set_sha256", None)
                self.state["loaded_anchor_snapshot_error"] = type(error).__name__
        self._save_state()

    def _record_continuity(self, event: str) -> Dict[str, Any]:
        """Persist a whole-system continuity receipt at lifecycle boundaries.

        A receipt is evidence, not an execution claim: it does not create
        work, call a model, or assert that a natural cycle has completed.
        """
        try:
            return self.continuity_auditor.audit(
                record=True,
                runtime_context={
                    "event": event,
                    "pid": os.getpid(),
                    "run_id": self.run_id or None,
                    "sole_daemon_lock_held": bool(self.daemon_lock_token),
                },
            )
        except Exception as error:
            self._log_error("continuity_audit", str(error))
            return {"continuity_status": "CONTINUITY_AUDIT_FAILED", "error": str(error)}

    def run_periodic_backup(self) -> Dict[str, Any]:
        from ops.backup_data import backup_runtime

        backup_dir, manifest = backup_runtime(self.base_dir)
        result = {
            "path": str(backup_dir),
            "manifest": manifest,
            "completed_at": datetime.now().isoformat(),
        }
        self.state["last_backup"] = {
            "path": result["path"],
            "completed_at": result["completed_at"],
            "asset_count": len(manifest["assets"]),
            "manifest_version": manifest["version"],
        }
        self._save_state()
        return result

    def _backup_due(self) -> bool:
        interval = self.config.get("runtime", {}).get("backup_interval_seconds", 86400)
        if interval <= 0:
            return True
        last_backup = self.state.get("last_backup") or {}
        completed_at = last_backup.get("completed_at")
        if not completed_at:
            return True
        try:
            elapsed = (datetime.now() - datetime.fromisoformat(completed_at)).total_seconds()
        except (TypeError, ValueError):
            return True
        return elapsed >= interval

    def _log_error(self, module: str, error: str, context: str = ""):
        """记录错误，但不中断主循环"""
        err_entry = {
            "time": datetime.now().isoformat(),
            "module": module,
            "error": error,
            "context": context[:200],
        }
        if "errors" not in self.state:
            self.state["errors"] = []
        self.state["errors"].insert(0, err_entry)
        self.state["errors"] = self.state["errors"][:50]

    def _model_pipeline_metrics(self) -> Dict[str, Any]:
        metrics = {
            "scope": "retained_admitted_task_traces",
            "api_call_predicate": "none",
            "success_predicate": "none",
            "reasoning_tasks_created": 0,
            "model_tasks_created": 0,
            "retained_admitted_trace_count": 0,
            "task_types": {},
            "production_task_calls": 0,
            "providers": {},
            "selected_models": {},
            "api_called": 0,
            "api_result": {},
            "fallback": {},
            "trace_complete": 0,
        }
        if not self.task_pool:
            return metrics
        for task in self.task_pool.list_tasks(limit=10000):
            outputs = task.outputs if isinstance(task.outputs, dict) else {}
            admission = outputs.get("model_task_admission")
            if not isinstance(admission, dict) or admission.get("eligible") is not True:
                continue
            classification = str(admission.get("classification", ""))
            if classification not in {"reasoning", "strategic", "execution"}:
                continue
            if f"task_type:{classification}" not in task.tags:
                continue
            metrics["model_tasks_created"] += 1
            metrics["task_types"][classification] = metrics["task_types"].get(classification, 0) + 1
            if classification == "reasoning":
                metrics["reasoning_tasks_created"] += 1
            traces = outputs.get("model_execution", [])
            if not isinstance(traces, list):
                continue
            for trace in traces:
                if not isinstance(trace, dict):
                    continue
                metrics["retained_admitted_trace_count"] += 1
                metrics["production_task_calls"] += 1
                provider = trace.get("provider")
                if isinstance(provider, str) and provider:
                    providers = metrics["providers"]
                    providers[provider] = providers.get(provider, 0) + 1
                selected_model = trace.get("selected_model")
                if isinstance(selected_model, str) and selected_model:
                    selected_models = metrics["selected_models"]
                    selected_models[selected_model] = selected_models.get(selected_model, 0) + 1
                if trace.get("api_called") is True:
                    metrics["api_called"] += 1
                api_result = trace.get("api_result")
                if isinstance(api_result, str) and api_result:
                    api_results = metrics["api_result"]
                    api_results[api_result] = api_results.get(api_result, 0) + 1
                if "fallback" in trace:
                    fallback = str(bool(trace["fallback"])).lower()
                    fallbacks = metrics["fallback"]
                    fallbacks[fallback] = fallbacks.get(fallback, 0) + 1
                if trace.get("trace_complete") is True:
                    metrics["trace_complete"] += 1
        return metrics

    def get_status(self) -> dict:
        lex_stats = self.lexicon.get_stats()
        mem_stats = self.memory_gateway.get_stats()

        eco_info = None
        if self.eco_parser:
            eco_info = {
                "loaded": True,
                "layers": self.eco_parser.get_layer_stats(),
            }

        slice_info = None
        if self.slice_clusterer:
            slice_info = {
                "loaded": True,
                "total_slices": self.slice_clusterer.total_slices,
            }

        export_info = None
        if self.repository_sync_enabled and self.exporter and self.syncer:
            export_info = {
                "mine_seed_found": True,
                "target_dir": "03_DATA/research/r1_archaeology",
            }

        task_info = None
        if self.task_pool:
            task_stats = self.task_pool.get_stats()
            task_info = task_stats

        knowledge_info = None
        if self.experience_deposition:
            try:
                knowledge_info = self.experience_deposition.get_stats()
            except Exception:
                pass

        fragment_info = None
        if self.fragment_index:
            try:
                fragment_info = self.fragment_index.get_stats()
            except Exception:
                pass

        web_scout_info = None
        if self.web_scout:
            try:
                web_scout_info = self.web_scout.get_stats()
            except Exception:
                pass

        local_arch_info = None
        if self.local_archaeologist:
            try:
                local_arch_info = self.local_archaeologist.get_stats()
            except Exception:
                pass

        skill_info = None
        if self.skill_generator:
            try:
                skill_info = self.skill_generator.get_stats()
            except Exception:
                pass

        observation_info = None
        if self.runtime_observer:
            try:
                observation_info = self.runtime_observer.get_stats()
            except Exception:
                pass

        return {
            "lexicon": {
                "concepts": lex_stats.get("total_concepts", 0),
                "categories": lex_stats.get("total_categories", 0),
            },
            "observations": observation_info,
            "memory_index": {
                "total": mem_stats.get("total", 0),
                "by_type": mem_stats.get("by_type", {}),
            },
            "eco_parser": eco_info,
            "slice_clusterer": slice_info,
            "export_sync": export_info,
            "task_pool": task_info,
            "knowledge": knowledge_info,
            "closed_loop_engine": {
                "contract_version": "ace.closed_loop_engine.v1",
                "receipt_path": str(self.closed_loop_engine.ledger_path),
                "state_path": str(self.closed_loop_engine.state_path),
                "background_bridge": "ready" if self.closed_loop_background else "unavailable",
                "plan_path": str(self.closed_loop_background.plan_path) if self.closed_loop_background else "",
            },
            "fragment_index": fragment_info,
            "local_archaeologist": local_arch_info,
            "web_scout": web_scout_info,
            "skills": skill_info,
            "last_run": self.state.get("last_run"),
            "mining_progress": self.state.get("mining_progress", {}),
        }

    def discover_scan_targets(self) -> List[Dict[str, Any]]:
        targets = []
        already_scanned = set(self.state.get("last_scan_paths", {}).keys())
        # Historical memory can contain paths that predate the current
        # workspace-only boundary.  A remembered source is evidence about the
        # past, never a renewed authorization to inspect an operator folder.
        authorized_root = self.base_dir.parent.resolve()

        for entry in self.memory_gateway.search(limit=500):
            src = entry.get("source_path", "")
            if src and src not in already_scanned:
                parent_path = Path(src).parent
                try:
                    parent_path.resolve().relative_to(authorized_root)
                except (OSError, ValueError):
                    continue
                parent = str(parent_path)
                if parent and parent not in already_scanned:
                    targets.append({
                        "path": parent,
                        "source": "memory_index_derived",
                        "reason": "从授权工作区内的记忆索引路径扩展",
                        "priority": 2,
                    })
                    already_scanned.add(parent)

        return targets

    def decide_today_task(self) -> Dict[str, Any]:
        """
        决定今天做什么。

        决策优先级（v2）：
        1. eco_layer 有未挖完的层 → 按每日预算挖一层
        2. Ω-FINAL 切片未分析完 → 按每日预算做一种分析
        3. 有新路径可扫描 → 磁盘扫描
        4. 词库有明显缺口 → 从已有材料中补全
        5. 都没有 → 今日无新增
        """
        lex_stats = self.lexicon.get_stats()
        mem_stats = self.memory_gateway.get_stats()
        current_concepts = lex_stats.get("total_concepts", 0)
        current_memories = mem_stats.get("total", 0)

        last_concepts = self.state.get("last_lexicon_count", 0)
        last_memories = self.state.get("last_memory_count", 0)

        new_since_last = {
            "new_concepts": current_concepts - last_concepts,
            "new_memories": current_memories - last_memories,
        }

        scan_targets = self.discover_scan_targets()
        mining_progress = self.state.get("mining_progress", {})

        decision = {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "decided_at": datetime.now().isoformat(),
            "current_state": {
                "concepts": current_concepts,
                "memories": current_memories,
                "since_last": new_since_last,
            },
            "scan_targets_count": len(scan_targets),
            "actions": [],
        }

        if self.eco_parser:
            eco_task = self._decide_eco_task(mining_progress)
            if eco_task:
                decision["actions"].append(eco_task)

        if self.slice_clusterer:
            slice_task = self._decide_slice_task(mining_progress)
            if slice_task:
                decision["actions"].append(slice_task)

        if scan_targets and len(decision["actions"]) < 3:
            priority_targets = sorted(
                scan_targets,
                key=lambda x: x.get("priority", 0),
                reverse=True,
            )
            decision["actions"].append({
                "type": "disk_scan",
                "targets": priority_targets[:DAILY_BUDGET["disk_scan_paths"]],
                "reason": f"发现 {len(scan_targets)} 个可扫描路径",
            })

        weak_categories = []
        for cat, count in lex_stats.get("categories", {}).items():
            if count <= 2:
                weak_categories.append(cat)
        # A daemon cycle runs every few minutes, while a persistent category
        # gap is one piece of work until either its identity changes or fresh
        # material arrives on a later day.  Re-running extraction on the same
        # empty evidence every cycle makes the Daily Shift look active without
        # producing learning, and can eventually flood downstream observers.
        # Keep the decision identity deliberately narrow: category names only,
        # not volatile counters such as total concept count.
        lexicon_gap_signature = tuple(sorted(str(cat) for cat in weak_categories))
        previous_gap_attempt = self.state.get("lexicon_gap_attempt", {})
        already_attempted_today = (
            isinstance(previous_gap_attempt, dict)
            and previous_gap_attempt.get("date") == decision["date"]
            and tuple(previous_gap_attempt.get("signature", [])) == lexicon_gap_signature
        )
        if weak_categories and not already_attempted_today and len(decision["actions"]) < 4:
            decision["actions"].append({
                "type": "lexicon_gap",
                "categories": weak_categories,
                "reason": f"有 {len(weak_categories)} 个分类概念数<=2，需要补充",
            })

        if not decision["actions"]:
            decision["actions"].append({
                "type": "no_new_discovery",
                "reason": "已知矿已挖完今日份、无新路径、无明显缺口，今日以稳",
            })

        return decision

    def _decide_eco_task(self, progress: dict) -> Optional[Dict[str, Any]]:
        """决定今天挖 eco_layer 的哪一层、从哪里开始"""
        eco_progress = progress.get("eco_layer", {})
        layer_stats = self.eco_parser.get_layer_stats()

        for layer in self.eco_parser.LAYER_PRIORITY:
            if layer not in layer_stats:
                continue

            layer_progress = eco_progress.get(layer, {"offset": 0, "last_mined": None})
            total = layer_stats[layer]["count"]
            offset = layer_progress.get("offset", 0)

            if offset >= total:
                continue

            today_budget = DAILY_BUDGET.get(f"eco_{layer}", 100)
            remaining = total - offset

            if remaining > 0:
                mine_count = min(today_budget, remaining)
                return {
                    "type": "eco_mining",
                    "layer": layer,
                    "layer_name": layer_stats[layer]["name"],
                    "offset": offset,
                    "count": mine_count,
                    "total": total,
                    "remaining": remaining,
                    "reason": (
                        f"{layer_stats[layer]['name']}共{total}条，"
                        f"已挖{offset}条，今日挖{mine_count}条"
                    ),
                }

        return None

    def _decide_slice_task(self, progress: dict) -> Optional[Dict[str, Any]]:
        """决定今天做切片的哪种分析"""
        slice_progress = progress.get("slices", {})

        analysis_order = [
            ("overview", "切片总览统计", 1),
            ("by_file", "按文件聚类", 1),
            ("by_category", "按功能类别聚类", 1),
            ("core_modules", "识别核心模块", 1),
            ("config_files", "提取配置文件", 1),
        ]

        for mode, name, per_day in analysis_order:
            done_today = slice_progress.get(f"{mode}_done_today", 0)
            last_done_date = slice_progress.get(f"{mode}_last_date", "")
            today = datetime.now().strftime("%Y-%m-%d")

            if last_done_date != today or done_today < per_day:
                return {
                    "type": "slice_mining",
                    "mode": mode,
                    "mode_name": name,
                    "reason": f"切片考古：{name}",
                }

        return None

    def execute_eco_mining(self, action: Dict) -> Dict[str, Any]:
        """执行 eco_layer 挖矿"""
        if not self.eco_parser:
            return {"error": "eco_parser not available"}

        layer = action["layer"]
        offset = action["offset"]
        count = action["count"]

        try:
            result = self.eco_parser.mine_layer(
                layer=layer,
                max_entries=count,
                offset=offset,
                auto_index=True,
            )

            mining_progress = self.state.setdefault("mining_progress", {})
            eco_progress = mining_progress.setdefault("eco_layer", {})
            layer_progress = eco_progress.setdefault(layer, {"offset": 0})
            layer_progress["offset"] = offset + result.get("mined", 0)
            layer_progress["last_mined"] = datetime.now().isoformat()
            layer_progress["total_mined"] = layer_progress["offset"]

            try:
                report = self.eco_parser.generate_deep_report(mining_progress)
                if "error" not in report:
                    report_json = json.dumps(report, ensure_ascii=False)[:3000]
                    self.memory_gateway.add(
                        title=f"eco_layer深度考古报告",
                        content=report_json,
                        memory_type="eco_analysis_report",
                        category="考古发现",
                        source="eco_parser:deep_report",
                        tags=["eco_layer", "deep_analysis", layer],
                    )
                    result["report"] = True
            except Exception:
                pass

            return result
        except Exception as e:
            self._log_error("eco_mining", str(e), f"layer={layer}")
            return {"error": str(e), "layer": layer}

    def _mine_concepts_from_eco(self, eco_result: Dict, action: Dict) -> int:
        """从eco挖矿结果中提炼新概念并加入词库"""
        if not self.eco_parser or not self.concept_miner:
            return 0

        layer = action.get("layer", "")
        offset = action.get("offset", 0)
        count = min(action.get("count", 100), 200)

        try:
            samples = self.eco_parser.sample_layer(layer, count=count, offset=offset)
            if not samples:
                return 0

            text_chunks = [{"content": s["content"]} for s in samples if len(s.get("content", "")) > 100]
            if not text_chunks:
                return 0

            result = self.concept_miner.batch_mine(
                text_chunks,
                source=f"eco:{layer}",
                max_total_concepts=DAILY_BUDGET["concept_extraction_budget"],
            )

            return result.get("added", 0)
        except Exception as e:
            self._log_error("eco_concept_mining", str(e), f"layer={layer}")
            return 0

    def execute_slice_mining(self, action: Dict) -> Dict[str, Any]:
        """执行切片聚类分析"""
        if not self.slice_clusterer:
            return {"error": "slice_clusterer not available"}

        mode = action["mode"]

        try:
            result = self.slice_clusterer.mine(mode=mode, auto_index=True)

            mining_progress = self.state.setdefault("mining_progress", {})
            slice_progress = mining_progress.setdefault("slices", {})
            today = datetime.now().strftime("%Y-%m-%d")

            last_date = slice_progress.get(f"{mode}_last_date", "")
            if last_date == today:
                slice_progress[f"{mode}_done_today"] = slice_progress.get(f"{mode}_done_today", 0) + 1
            else:
                slice_progress[f"{mode}_last_date"] = today
                slice_progress[f"{mode}_done_today"] = 1

            slice_progress[f"{mode}_total_done"] = slice_progress.get(f"{mode}_total_done", 0) + 1

            return result
        except Exception as e:
            self._log_error("slice_mining", str(e), f"mode={mode}")
            return {"error": str(e), "mode": mode}

    def execute_disk_scan(self, targets: List[Dict[str, Any]]) -> Dict[str, Any]:
        results = {
            "scanned": 0,
            "new_files": 0,
            "new_indexed": 0,
            "protected_memory_skips": 0,
            "new_concepts_added": 0,
            "details": [],
        }

        last_scan = self.state.get("last_scan_paths", {})

        for target in targets:
            path = target["path"]
            try:
                scan_result = self.disk_scanner.scan_path(
                    path,
                    max_depth=3,
                    max_files=150,
                    auto_index=True,
                )
                files_count = scan_result.get("files", 0)
                indexed = scan_result.get("indexed_count", 0)
                protected = scan_result.get("protected_memory_skips", 0)

                last_scan[path] = {
                    "last_scanned_at": datetime.now().isoformat(),
                    "files": files_count,
                    "interesting": scan_result.get("interesting_count", 0),
                }

                results["scanned"] += 1
                results["new_files"] += scan_result.get("interesting_count", 0)
                results["new_indexed"] += indexed
                results["protected_memory_skips"] += protected
                results["details"].append({
                    "path": path,
                    "files": files_count,
                    "interesting": scan_result.get("interesting_count", 0),
                    "indexed": indexed,
                    "protected_memory_skips": protected,
                })
            except Exception as e:
                self._log_error("disk_scan", str(e), f"path={path}")
                results["details"].append({"path": path, "error": str(e)})

        self.state["last_scan_paths"] = last_scan
        return results

    def extract_new_concepts(self) -> int:
        """
        从最近索引的记忆中提取新概念。
        使用 concept_miner 真正提炼，不是占位。
        """
        if not self.concept_miner:
            return 0

        if not self.concept_miner:
            return 0

        try:
            recent_entries = self.memory_gateway.search(limit=200)
            if not recent_entries:
                return 0

            text_chunks = []
            for entry in recent_entries:
                # A cycle summary is telemetry produced by this daemon.  It is
                # evidence that a cycle ran, not new source material to mine.
                # Feeding it back into the concept miner creates a closed
                # loop in which zero-output status prose is repeatedly
                # reinterpreted as learning input.
                if entry.get("type") == "cycle_summary":
                    continue
                content = entry.get("content", "")
                if len(content) > 50:
                    text_chunks.append({"content": content})

            if not text_chunks:
                return 0

            result = self.concept_miner.batch_mine(
                text_chunks,
                source="daemon_daily_extract",
                max_total_concepts=DAILY_BUDGET["concept_extraction_budget"],
            )

            return result.get("added", 0)
        except Exception as e:
            self._log_error("concept_extraction", str(e))
            return 0

    def auto_archive_files(self) -> List[Dict[str, Any]]:
        archived = []
        recent = self.memory_gateway.search(limit=50)

        for entry in recent:
            concepts = [c.get("name", "") for c in entry.get("related_concepts", [])]
            category = entry.get("category", "未分类")
            src_path = entry.get("source_path", "")
            if not src_path:
                continue

            archive_dir = self._determine_archive_path(concepts, category)
            archived.append({
                "source": src_path,
                "archive_category": archive_dir,
                "concepts": concepts[:3],
            })

        return archived

    def _determine_archive_path(self, concepts: List[str], category: str) -> str:
        category_map = {
            "灵魂资产": "02_CONSTRAINT",
            "架构分层": "03_ARCHITECTURE",
            "架构模式": "03_ARCHITECTURE",
            "核心机制": "04_PROTOCOL",
            "治理原则": "02_CONSTRAINT",
            "身份系统": "01_LEXICON",
            "ACE概念": "06_RUNTIME",
            "核心组件": "03_ARCHITECTURE",
            "恢复机制": "05_MEMORY",
            "演化机制": "07_SEEDS",
            "考古发现": "08_ARCHAEOLOGY",
            "身体层": "09_BODY",
        }

        for concept in concepts:
            concept_data = self.lexicon.get_concept(concept) or {}
            cat = concept_data.get("category", "")
            if cat in category_map:
                return category_map[cat]

        if category in category_map:
            return category_map[category]

        return "00_INBOX"

    @staticmethod
    def _process_start_time_epoch(pid: int) -> float | None:
        """Return a Windows process creation time for PID-reuse detection."""
        if os.name != "nt" or pid <= 0:
            return None
        try:
            import ctypes
            from ctypes import wintypes

            handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
            if not handle:
                return None
            try:
                creation = wintypes.FILETIME()
                exit_time = wintypes.FILETIME()
                kernel_time = wintypes.FILETIME()
                user_time = wintypes.FILETIME()
                ok = ctypes.windll.kernel32.GetProcessTimes(
                    handle,
                    ctypes.byref(creation),
                    ctypes.byref(exit_time),
                    ctypes.byref(kernel_time),
                    ctypes.byref(user_time),
                )
                if not ok:
                    return None
                ticks = (creation.dwHighDateTime << 32) | creation.dwLowDateTime
                return ticks / 10_000_000 - 11_644_473_600
            finally:
                ctypes.windll.kernel32.CloseHandle(handle)
        except (AttributeError, OSError, TypeError, ValueError):
            return None

    def _lifecycle_lock_owner_alive(
        self, pid: int, created_at: float | None = None
    ) -> bool:
        if pid <= 0:
            return False
        if pid == os.getpid():
            if created_at is None:
                return True
            started_at = self._process_start_time_epoch(pid)
            # Even the current PID can be a stale lock record in tests or
            # after a restart.  Do not bypass the creation-time guard merely
            # because the numeric PID happens to match this process.
            return not (started_at is not None and started_at > float(created_at) + 2.0)
        if os.name == "nt":
            import ctypes

            handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
            if not handle:
                return False
            try:
                exit_code = ctypes.c_ulong()
                if not ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code)):
                    return False
                if exit_code.value != 259:
                    return False
            finally:
                ctypes.windll.kernel32.CloseHandle(handle)
            if created_at is not None:
                started_at = self._process_start_time_epoch(pid)
                # A reused PID is not the process that created this lock.
                # Keep a small clock-skew tolerance for filesystem timestamps.
                if started_at is not None and started_at > float(created_at) + 2.0:
                    return False
            return True
        try:
            os.kill(pid, 0)
        except OSError:
            return False
        return True

    def _publish_lock(self, lock_file: Path, token: str) -> bool:
        temporary = lock_file.with_name(f"{lock_file.name}.{uuid.uuid4().hex}.tmp")
        try:
            with open(temporary, "w", encoding="utf-8") as handle:
                json.dump({
                    "pid": os.getpid(),
                    "run_id": self.run_id,
                    "token": token,
                    "created_at": time.time(),
                }, handle)
                handle.flush()
                os.fsync(handle.fileno())
            try:
                os.link(temporary, lock_file)
            except FileExistsError:
                return False
            return True
        finally:
            try:
                temporary.unlink()
            except FileNotFoundError:
                pass

    def _read_lock_owner(self, lock_file: Path) -> dict:
        try:
            return json.loads(lock_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return json.loads(lock_file.read_text(encoding="utf-8"))

    def _acquire_workspace_write_lock(self) -> bool:
        self.workspace_write_lock.run_id = self.run_id
        result = self.workspace_write_lock.acquire()
        if result.get("acquired"):
            self.workspace_lock_conflict = None
            return True
        self.workspace_lock_conflict = result
        return False

    def _release_workspace_write_lock(self) -> None:
        self.workspace_write_lock.release()

    def _acquire_daemon_lock(self) -> bool:
        lock_file = self.daemon_lock_file
        if not self.run_id:
            self.run_id = uuid.uuid4().hex
        token = f"{os.getpid()}:{time.time_ns()}"
        for _ in range(2):
            try:
                owner = self._read_lock_owner(lock_file)
            except FileNotFoundError:
                if self._publish_lock(lock_file, token):
                    self.daemon_lock_token = token
                    return True
                continue
            except (json.JSONDecodeError, OSError, ValueError):
                try:
                    lock_file.unlink()
                except FileNotFoundError:
                    pass
                continue
            if self._lifecycle_lock_owner_alive(
                int(owner.get("pid", 0)), owner.get("created_at")
            ):
                return False
            try:
                lock_file.unlink()
            except FileNotFoundError:
                pass
        return False

    def _release_daemon_lock(self) -> None:
        if not self.daemon_lock_token:
            return
        try:
            owner = json.loads(self.daemon_lock_file.read_text(encoding="utf-8"))
            if owner.get("token") == self.daemon_lock_token:
                self.daemon_lock_file.unlink()
        except (FileNotFoundError, json.JSONDecodeError):
            pass
        finally:
            self.daemon_lock_token = None

    def _acquire_lifecycle_lock(self) -> bool:
        lock_file = getattr(self, "lifecycle_lock_file", None)
        if not lock_file:
            return True
        token = f"{os.getpid()}:{time.time_ns()}"
        for _ in range(2):
            try:
                descriptor = os.open(str(lock_file), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            except FileExistsError:
                try:
                    owner = json.loads(lock_file.read_text(encoding="utf-8"))
                    if self._lifecycle_lock_owner_alive(
                        int(owner.get("pid", 0)), owner.get("created_at")
                    ):
                        return False
                    lock_file.unlink()
                except (FileNotFoundError, json.JSONDecodeError, OSError, ValueError):
                    try:
                        lock_file.unlink()
                    except FileNotFoundError:
                        pass
                continue
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                json.dump({"pid": os.getpid(), "token": token, "created_at": time.time()}, handle)
            self.lifecycle_lock_token = token
            return True
        return False

    def _release_lifecycle_lock(self) -> None:
        lock_file = getattr(self, "lifecycle_lock_file", None)
        if not lock_file or not self.lifecycle_lock_token:
            return
        try:
            owner = json.loads(lock_file.read_text(encoding="utf-8"))
            if owner.get("token") == self.lifecycle_lock_token:
                lock_file.unlink()
        except (FileNotFoundError, json.JSONDecodeError):
            pass
        finally:
            self.lifecycle_lock_token = None

    def recover_task_pool(self, now: Optional[str] = None) -> List[str]:
        if not self.task_pool:
            return []
        self.task_pool.recover_incomplete_transitions()
        reclaimed = self.task_pool.reclaim_stale_leases(now=now)
        return [task.task_id for task in reclaimed]

    def _daily_learning_candidates(self) -> List[Any]:
        if not self.runtime_observer:
            return []
        candidates = []
        # Candidate discovery must not be crowded out by unrelated high-volume
        # observations. RuntimeObserver already retains a bounded 200-record
        # window, so inspect that full existing window without creating a new
        # source index or an unbounded scan.
        for observation in self.runtime_observer.get_recent(
            limit=DAILY_LEARNING_OBSERVATION_LIMIT
        ):
            candidate = self._data_health_learning_candidate(observation)
            if candidate is None:
                candidate = self._checkup_failure_learning_candidate(observation)
            if candidate is not None:
                candidates.append(candidate)
        return candidates

    def _data_health_learning_candidate(self, observation) -> Optional[Any]:
        if not observation.auto_generated or observation.source != "stock_discovery":
            return None
        state = observation.system_state if isinstance(observation.system_state, dict) else {}
        health = state.get("stock_data_health")
        degraded = state.get("degraded_sources")
        if not isinstance(health, dict) or not isinstance(degraded, dict):
            return None
        source_metrics = health.get("summary", {}).get("sources", {})
        if not isinstance(source_metrics, dict):
            return None
        evidence = []
        for source, metrics in degraded.items():
            if not isinstance(source, str) or not isinstance(metrics, dict):
                continue
            measured = source_metrics.get(source, metrics)
            if not isinstance(measured, dict):
                continue
            evidence.append({
                "source": source,
                "source_ref": f"{health.get('path', 'runtime_observation')}#{source}",
                "content": json.dumps({
                    "availability": measured.get("availability"),
                    "field_completeness": measured.get("field_completeness"),
                    "coverage": measured.get("coverage"),
                    "consistency": measured.get("consistency"),
                }, ensure_ascii=False, sort_keys=True),
                "confidence": 0.95,
                "author": "stock_data_benchmark",
                "source_location": health.get("path", "runtime_observation"),
                "metadata": {
                    "source_tier": "technical_primary",
                    "publisher": source,
                    "upstream_identity": measured.get(
                        "upstream_identity", "UNVERIFIED"
                    ),
                    "independence_group": measured.get(
                        "independence_group", "UNVERIFIED"
                    ),
                    "lineage_observable": bool(
                        measured.get("lineage_observable", False)
                    ),
                    "directness": "primary",
                    "retrieval_method": "runtime_benchmark",
                    "cross_validation_source": "internal",
                    "observation_id": observation.obs_id,
                },
            })
        if len(evidence) < 2:
            return None
        fingerprint = f"stock_data_health_learning:{observation.signature or observation.obs_id}"
        learning = {
            "why_learn": "Independent runtime measurements show multiple data sources below production thresholds.",
            "learning_objective": "Establish the measured failure boundaries and permitted offline fallback roles for degraded data sources.",
            "required_evidence": ["two independent degraded source measurements"],
            "mastery_criteria": ["Record each source metric, failure boundary, and verification result in the governed learning outcome."],
        }
        candidate = DiscoveryCandidate(
            fingerprint=fingerprint,
            title="学习多源数据退化的运行边界",
            description=observation.description,
            reason=learning["why_learn"],
            objective=learning["learning_objective"],
            completion_criteria=learning["mastery_criteria"][0],
            verification_method="Reinspect the recorded benchmark path and compare each source metric with its production threshold.",
            priority="medium",
            task_type="reasoning",
            severity="high",
            candidate_source="stock_data_health",
            metadata={"learning": learning},
        )
        return candidate, evidence

    def _failed_checkup_probe_details(self, payload: Any) -> Optional[Dict[str, Any]]:
        if not isinstance(payload, dict):
            return None
        details: Dict[str, Any] = {}
        for key in ("returncode", "stdout", "stderr", "error"):
            if key not in payload or payload[key] is None:
                continue
            value = payload[key].strip() if isinstance(payload[key], str) else payload[key]
            if value != "":
                details[key] = value
        if not details:
            return None
        if "error" not in details and details.get("returncode") in (0, None):
            return None
        return details

    def _checkup_failure_learning_candidate(self, observation) -> Optional[Any]:
        if not observation.auto_generated or observation.source != "checkup_history":
            return None
        state = observation.system_state if isinstance(observation.system_state, dict) else {}
        snapshot = state.get("checkup_snapshot")
        if not isinstance(snapshot, dict) or snapshot.get("overall") not in {"error", "warning"}:
            return None
        checks = snapshot.get("checks")
        if not isinstance(checks, dict):
            return None
        path = state.get("checkup_path") or "checkup_history"
        evidence = []
        for name, payload in checks.items():
            if not isinstance(name, str):
                continue
            details = self._failed_checkup_probe_details(payload)
            if details is None:
                continue
            evidence.append({
                "source": name,
                "source_ref": f"{path}#{name}",
                "content": json.dumps(details, ensure_ascii=False, sort_keys=True),
                "confidence": 0.95,
                "author": "checkup_probe",
                "source_location": path,
                "metadata": {
                    "source_tier": "technical_primary",
                    "publisher": name,
                    "upstream_identity": f"ops.{name}",
                    "independence_group": f"checkup_probe:{name}",
                    "lineage_observable": True,
                    "directness": "primary",
                    "retrieval_method": "checkup_snapshot",
                    "cross_validation_source": "internal",
                    "observation_id": observation.obs_id,
                },
            })
        if len(evidence) < 2:
            return None
        fingerprint = f"checkup_failure_learning:{observation.signature or observation.obs_id}"
        learning = {
            "why_learn": "Independent checkup probes failed with captured diagnostics, exposing a runtime failure boundary.",
            "learning_objective": "Establish the measured failure diagnostics and permitted recovery boundary for independent checkup probes.",
            "required_evidence": ["two independent failed checkup probe diagnostics"],
            "mastery_criteria": [
                "Record each failed probe diagnostic, independence group, and verification result in the governed learning outcome."
            ],
        }
        candidate = DiscoveryCandidate(
            fingerprint=fingerprint,
            title="学习巡检独立探针失败边界",
            description=observation.description,
            reason=learning["why_learn"],
            objective=learning["learning_objective"],
            completion_criteria=learning["mastery_criteria"][0],
            verification_method="Reinspect the recorded checkup snapshot and compare each failed probe diagnostic with its independence group.",
            priority="medium",
            task_type="reasoning",
            severity="high",
            candidate_source="checkup_failure",
            metadata={"learning": learning},
        )
        return candidate, evidence

    def run_daily_learning(self, run_date: Optional[str] = None) -> Dict[str, Any]:
        date = run_date or datetime.now().date().isoformat()
        if not self.daily_learning:
            return {
                "date": date,
                "mode": "none",
                "outcome": "NO_VALID_LEARNING_TARGET",
                "reason": "daily_learning_unavailable",
                "no_side_effects": True,
            }
        return self.daily_learning.run(date)

    def _refresh_shenwen_daily_cost(self, run_date: Optional[str] = None) -> Dict[str, Any]:
        date = run_date or datetime.now().date().isoformat()
        health_calls = self.state.get("shenwen_daily_health", {}).get(date, {}).get("calls", [])
        health_total = 0.0
        health_successful = 0
        for call in health_calls:
            if not isinstance(call, dict) or not call.get("success"):
                continue
            cost = call.get("cost", {})
            amount = cost.get("total_usd", 0) if isinstance(cost, dict) else 0
            if isinstance(amount, (int, float)):
                health_total += amount
                health_successful += 1

        task_total = 0.0
        task_successful = 0
        task_call_count = 0
        for task in (self.task_pool.list_tasks(limit=10000) if self.task_pool else []):
            traces = task.outputs.get("model_execution", []) if isinstance(task.outputs, dict) else []
            for trace in traces:
                if not isinstance(trace, dict):
                    continue
                if trace.get("provider") != "shenwen":
                    continue
                if not str(trace.get("at", "")).startswith(date):
                    continue
                task_call_count += 1
                if trace.get("api_result") != "success":
                    continue
                cost = trace.get("cost", {})
                amount = cost.get("total_usd", 0) if isinstance(cost, dict) else 0
                if isinstance(amount, (int, float)):
                    task_total += amount
                    task_successful += 1

        summary = {
            "currency": "USD",
            "total_usd": round(health_total + task_total, 12),
            "successful_calls": health_successful + task_successful,
            "total_calls": len(health_calls) + task_call_count,
            "health_call_count": health_successful,
            "task_call_count": task_call_count,
            "updated_at": datetime.now().isoformat(),
        }
        self.state.setdefault("shenwen_daily_cost", {})[date] = summary
        return summary

    def _refresh_provider_usage_billing(self) -> Dict[str, Any]:
        """Refuse raw account-export intake from a production daemon.

        A redacted aggregate report may be inspected separately under an
        explicit operator workflow.  The daemon must never discover or parse
        a raw usage CSV from Downloads, even if a legacy config flag remains.
        """
        result = {
            "status": "DISABLED_RAW_EXPORT_NOT_AUTHORIZED",
            "state": {
                "status": "DISABLED_RAW_EXPORT_NOT_AUTHORIZED",
                "checked_at": datetime.now().isoformat(),
                "reason": "raw_provider_export_intake_is_not_a_daemon_capability",
            },
        }
        self.state["shenwen_provider_usage_billing"] = result["state"]
        return result

    _PRODUCTION_LABOR_PROVIDERS = frozenset({"shenwen_ds41", "shenwen", "glm", "oneapi"})

    def _miner_pool_provider_names(self):
        miner_pool = getattr(self, "miner_pool", None)
        names = set()
        if miner_pool is None:
            return names
        available = getattr(miner_pool, "available_providers", None)
        if callable(available):
            try:
                available = available()
            except Exception:
                available = None
        if isinstance(available, (list, tuple, set, frozenset)):
            names.update(str(item) for item in available if item)
        providers = getattr(miner_pool, "_providers", None)
        if isinstance(providers, dict):
            names.update(str(item) for item in providers.keys() if item)
        return {item.lower() for item in names}

    def _production_fallbacks_configured(self):
        """True when a production labor channel can still do work.

        Daily health probe failures are not the same as having no fallback.
        DS41 / Shenwen / GLM / OneAPI remaining in MinerPool must keep the
        continuation gate open so the miner does not sit idle all day.
        """
        return bool(self._miner_pool_provider_names() & self._PRODUCTION_LABOR_PROVIDERS)

    def _sync_continue_gate_from_daily_health(self, health_result):
        record = health_result.get("record") if isinstance(health_result, dict) else None
        calls = record.get("calls") if isinstance(record, dict) else None
        calls = calls if isinstance(calls, list) else []
        successful = sum(1 for call in calls if isinstance(call, dict) and call.get("success") is True)
        health_failed = bool(calls) and successful < len(calls)
        fallbacks = self._production_fallbacks_configured()
        if not fallbacks:
            fallbacks = any(
                isinstance(call, dict)
                and call.get("success") is True
                and str(call.get("provider") or "").lower() in self._PRODUCTION_LABOR_PROVIDERS
                for call in calls
            )
        self.state["continue_gate_provider_degraded"] = health_failed
        self.state["continue_gate_fallbacks_configured"] = fallbacks
        self._save_state()
        return {
            "successful": successful,
            "total": len(calls),
            "health_failed": health_failed,
            "fallbacks_configured": fallbacks,
        }

    def _run_shenwen_daily_health(self, run_date: Optional[str] = None) -> Dict[str, Any]:
        date = run_date or datetime.now().date().isoformat()
        records = self.state.setdefault("shenwen_daily_health", {})
        existing = records.get(date)
        existing_failed = isinstance(existing, dict) and any(
            call.get("success") is not True for call in (existing.get("calls") or [])
        )
        recovery_probe_done = self.state.get("shenwen_daily_health_recovery_probe_date") == date
        if date in records and (not existing_failed or recovery_probe_done):
            return {"date": date, "executed": False, "record": records[date]}

        calls = []
        for task_type, model in (
            ("strategic", "gpt-5.6-terra"),
            ("execution", "deepseek-v4.1-flash"),
        ):
            try:
                response = self.miner_pool.chat(
                    task_type=task_type,
                    messages=[{"role": "user", "content": "Return OK."}],
                    system_prompt="Daily provider health check. Return only OK.",
                    max_retries=1,
                    max_tokens=8,
                    data_boundary={"data_class": "PUBLIC", "source_scope": "AUTHORIZED_PROJECT_CONTEXT"},
                )
            except Exception as error:
                response = {"success": False, "error": str(error)}
            calls.append({
                "task_type": task_type,
                "expected_model": model,
                "success": bool(response.get("success")),
                "provider": str(response.get("provider", "")),
                "model": str(response.get("model", "")),
                "usage": dict(response.get("usage", {})),
                "cost": dict(response.get("cost", {})),
                "latency_ms": response.get("latency_ms", 0),
                "attempts": list(response.get("attempts", [])),
                "error": str(response.get("error", "")),
                "at": datetime.now().isoformat(),
            })

        record = {"date": date, "calls": calls, "completed_at": datetime.now().isoformat()}
        records[date] = record
        if existing_failed:
            self.state["shenwen_daily_health_recovery_probe_date"] = date
        self._refresh_shenwen_daily_cost(date)
        self._save_state()
        return {"date": date, "executed": True, "record": record}

    def _task_production_policy(self) -> Dict[str, bool]:
        pending_tasks = len(self.task_pool.list_tasks(status="pending", limit=10000)) if self.task_pool else 0
        high_priority_tasks = sum(
            len(self.task_pool.list_tasks(status="pending", priority=priority, limit=10000))
            for priority in ("critical", "high")
        ) if self.task_pool else 0
        backlog_protected = pending_tasks >= 20
        return {
            "backlog_protected": backlog_protected,
            "file_scanner": not backlog_protected,
            "observer": not backlog_protected,
            # Discovery is an observation responsibility, not execution
            # throughput.  A LOCAL backlog must not suppress the bounded,
            # date-idempotent ModelWorkDiscovery window.
            "discovery": True,
            "task_creator": not backlog_protected,
            "priority_producers": True,
            "low_value_production": not backlog_protected,
            "daily_learning": True,
            "dependency_recovery": True,
            "pending_tasks": pending_tasks,
            "high_priority_tasks": high_priority_tasks,
        }

    def _project_verified_policy_cards(self, result: Optional[Dict[str, Any]] = None) -> int:
        if not self.task_pool:
            return 0
        policy = getattr(self, "policy_card_store", None)
        known_card_ids = {
            card.get("card_id")
            for card in (policy.list_cards() if policy else [])
            if card.get("card_id")
        }
        projected = 0
        ready = []
        deposition = getattr(self, "experience_deposition", None)
        for task in self.task_pool.list_tasks(limit=10000):
            if policy is not None:
                try:
                    card = policy.project(task)
                except (OSError, ValueError, TypeError, RuntimeError) as exc:
                    # A damaged optional ranking store cannot stop evidence
                    # returning to the authoritative experience path.
                    self._log_error("policy_feedback_projection", type(exc).__name__, task.task_id)
                    policy = None
                    card = None
                if card and card.get("card_id") not in known_card_ids:
                    known_card_ids.add(card["card_id"])
                    projected += 1
            if deposition and deposition.verified_archive_ready(task):
                ready.append(task.task_id)
        # Reuse this existing scan of independently verified outcomes. Archive
        # deposition ran before a late receipt existed; reconcile at most eight
        # current sources per cycle, without creating a new queue or verifier.
        if ready:
            from core.knowledge_reuse import knowledge_source_revision

            ready.sort()
            cursor = getattr(self, "_verified_archive_cursor", "")
            order = [tid for tid in ready if tid > cursor] + [tid for tid in ready if tid <= cursor]
            for task_id in order[:8]:
                self._verified_archive_cursor = task_id
                try:
                    current = self.task_pool.load_task(task_id)
                    if not deposition.verified_archive_ready(current):
                        continue
                    before = knowledge_source_revision(deposition.index_path)
                    deposition.deposit_from_task(current, lexicon=getattr(self, "lexicon", None), lane=DEPOSITING_LANE)
                    if result is not None and before != knowledge_source_revision(deposition.index_path):
                        result["verified_experience_reconciled"] = result.get("verified_experience_reconciled", 0) + 1
                except (OSError, ValueError, TypeError, RuntimeError) as exc:
                    if result is not None:
                        result["verified_experience_reconcile_failures"] = result.get("verified_experience_reconcile_failures", 0) + 1
                    self._log_error("experience_verified_reconcile", type(exc).__name__, task_id)
        return projected

    def _refresh_governed_external_mining_receipts(self) -> int:
        """把统一生命周期的实际阶段回写到外部矿工收据。

        外部矿工创建任务时只能知道抓取、模型和入队；Researcher、Validator、
        Guardian 是后续阶段。若不回写，收据会永远显示 PENDING，造成“只写了
        文档”的假象。这里读取既有审计事件，不推断成功，未发生的阶段仍保持
        PENDING。
        """
        if not self.task_pool:
            return 0
        refreshed = 0
        latest_external = None
        for task in self.task_pool.list_tasks(limit=10000):
            outputs = task.outputs if isinstance(task.outputs, dict) else {}
            external = outputs.get("external_mining")
            if not isinstance(external, dict):
                continue
            actors = {str(item.get("actor", "")) for item in task.audit_log if isinstance(item, dict)}
            events = {str(item.get("event", "")) for item in task.audit_log if isinstance(item, dict)}
            lifecycle = external.setdefault("lifecycle", {})
            projection = {
                "researcher": "COMPLETED" if "researched" in events or "researcher" in actors else "PENDING",
                "validator": "COMPLETED" if "validated" in events or "validator" in actors else "PENDING",
                "guardian": "COMPLETED" if task.guardian_decision else "PENDING",
                "archivist": "COMPLETED" if task.status == "archived" or "archivist" in actors else "PENDING",
                "task_status": task.status,
                "guardian_decision": task.guardian_decision or "",
                "outcome_receipt": (outputs.get("outcome_receipt") or {}).get("status", "PENDING"),
                "production_integration": False,
            }
            # A projection must converge. Stamping `updated_at` from the wall
            # clock on every cycle made the value differ from the stored copy
            # forever, so every external-mining task was rewritten every cycle
            # (~20 atomic writes) and its real modification time became noise.
            # Compare the semantic fields first; stamp the time only when one
            # of them actually moved.
            semantic_changed = any(lifecycle.get(name) != value for name, value in projection.items())
            if semantic_changed:
                lifecycle.update(projection)
                lifecycle["updated_at"] = datetime.now().isoformat()
                outputs["external_mining"] = external
                task.outputs = outputs
                if self.task_pool.update_task(task):
                    refreshed += 1
            if latest_external is None or task.updated_at > latest_external.updated_at:
                latest_external = task
        if latest_external is not None and self.governed_external_miner:
            try:
                report_path = self.governed_external_miner.report_path
                report = json.loads(report_path.read_text(encoding="utf-8")) if report_path.exists() else {}
                if report.get("task_id") == latest_external.task_id:
                    lifecycle = latest_external.outputs.get("external_mining", {}).get("lifecycle", {})
                    report["status"] = "COMPLETED_CHAIN" if all(
                        lifecycle.get(stage) == "COMPLETED"
                        for stage in ("researcher", "validator", "guardian", "archivist")
                    ) else "QUEUED"
                    report["chain"] = {
                        "web_scout": "FETCHED",
                        "miner_pool": "COMPLETED",
                        "task_pool": "CREATED",
                        "researcher": lifecycle.get("researcher", "PENDING"),
                        "validator": lifecycle.get("validator", "PENDING"),
                        "guardian": lifecycle.get("guardian", "PENDING"),
                        "archivist": lifecycle.get("archivist", "PENDING"),
                    }
                    report["lifecycle"] = lifecycle
                    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
            except (OSError, ValueError, TypeError):
                pass
        return refreshed

    def _run_task_lifecycle(self) -> Dict[str, Any]:
        if not self._acquire_lifecycle_lock():
            return {"skipped": True, "reason": "lifecycle_locked"}
        try:
            return self._run_task_lifecycle_unlocked()
        finally:
            self._release_lifecycle_lock()

    def _run_task_lifecycle_unlocked(self) -> Dict[str, Any]:
        """
        运行一轮完整任务生命周期：
        事件监听 → Observer发现 → 依赖检查 → Researcher研究 → Validator验证 → Archivist归档 → Guardian判决 → 经验沉积 → 墓地清理
        """
        result = {
            "events_processed": 0,
            "new_tasks": 0,
            "fragment_scanned": 0,
            "fragment_new": 0,
            "fragment_tasks": 0,
            "mine_seed_commits": 0,
            "mine_seed_tasks": 0,
            "blocked_unblocked": 0,
            "stale_leases_reclaimed": 0,
            "researched": 0,
            "validated": 0,
            "inquiries": 0,
            "inquiry_resolved": 0,
            "inquiry_unresolved": 0,
            "archived": 0,
            "judged": 0,
            "experiences_deposited": 0,
            "experience_deposition_failures": 0,
            "learning_returns_materialized": 0,
            "policy_cards_projected": 0,
            "graveyarded": 0,
            "discovery": None,
            "discovery_tasks": 0,
            "model_pipeline": {},
            "daily_learning": None,
            "governed_external_mining": None,
            "production_policy": {},
        }
        production_policy = self._task_production_policy()
        result["production_policy"] = production_policy
        pending_before = production_policy["pending_tasks"]

        try:
            recovered = self.recover_task_pool()
            result["stale_leases_reclaimed"] = len(recovered)
        except Exception as e:
            self._log_error("task_pool_recovery", str(e))

        try:
            result["daily_learning"] = self.run_daily_learning()
        except Exception as e:
            self._log_error("daily_learning", str(e))

        # 外部矿源必须先完成只读抓取和 MinerPool 提炼，才能进入普通
        # TaskPool。这里不走旧 WebScout 的自有写入旁路，避免两套生命周期
        # 竞争同一条学习链。
        try:
            if self.governed_external_miner:
                result["governed_external_mining"] = self.governed_external_miner.run_once(max_tasks=1)
        except Exception as e:
            self._log_error("governed_external_mining", str(e))
            result["governed_external_mining"] = {"status": "ERROR", "error": str(e)}

        try:
            if self.mine_seed_scanner:
                ms_result = self.mine_seed_scanner.scan_and_create_tasks(
                    self.task_pool,
                    max_tasks=1,
                    allowed_priorities=(
                        None if production_policy["low_value_production"] else {"critical", "high"}
                    ),
                )
                result["mine_seed_commits"] = ms_result.get("new_commits", 0)
                result["mine_seed_tasks"] = ms_result.get("tasks_created", 0)
                if (
                    isinstance(ms_result, dict)
                    and ms_result.get("fetched") is True
                    and ms_result.get("error") is None
                ):
                    self.state["last_mine_seed_scan"] = datetime.now().isoformat()
                    self._save_state()
        except Exception as e:
            self._log_error("mine_seed_scanner", str(e))

        try:
            if self.file_scanner:
                scan_result = self.file_scanner.scan_and_create(
                    max_new=2,
                    allowed_priorities=None if production_policy["file_scanner"] else {"critical", "high"},
                    # Discovery is allowed to admit bounded read-only material
                    # tasks; Researcher/Validator/Guardian still gate learning.
                    allow_task_creation=True,
                )
                result["fragment_scanned"] = scan_result.get("scanned", 0)
                result["fragment_new"] = scan_result.get("new_files", 0)
                result["fragment_tasks"] = scan_result.get("tasks_created", 0)
        except Exception as e:
            self._log_error("file_scanner", str(e))

        # 主动演化入口：把运行态瓶颈、近期考古和兄弟仓库活动融合成
        # 一个有证据的 Observation；后续仍由既有 Converter/Validator/
        # Guardian 决定是否进入 TaskPool，避免第二套执行权限。
        try:
            if self.self_evolution:
                task_stats = self.task_pool.get_stats() if self.task_pool else {}
                result["self_evolution"] = self.self_evolution.run_cycle(
                    runtime_state={
                        "task_pool": task_stats,
                        "recent_error_count": len(self.state.get("errors", [])),
                    }
                )
                if self.closed_loop_background:
                    result["closed_loop_background"] = self.closed_loop_background.run_once(
                        result["self_evolution"],
                        dry_run=self._closed_loop_dry_run,
                    )
        except Exception as e:
            self._log_error("self_evolution", str(e))
            result["self_evolution"] = {"status": "ERROR", "error": str(e)}

        if self.event_listener:
            try:
                evt_result = self.event_listener.scan_and_process()
                result["events_processed"] = len(evt_result.get("processed", []))
            except Exception as e:
                self._log_error("event_listener", str(e))

        try:
            new_tasks = self.observer.observe_and_create(
                max_new=2,
                allowed_priorities=None if production_policy["observer"] else {"critical", "high"},
            )
            result["new_tasks"] = len(new_tasks)
        except Exception as e:
            self._log_error("observer", str(e))

        try:
            if self.discovery_mode and self.obs_to_task_converter:
                allowed_priorities = (
                    None if production_policy["discovery"] else {"critical", "high"}
                )
                result["model_work_discovery"] = self.model_work_discovery.discover_daily(
                    allowed_priorities=allowed_priorities,
                )
                result["discovery"] = result["model_work_discovery"].get(
                    "discovery",
                    {"status": "not_run", "reason": "already_discovered_today"},
                )
                conversion = self.obs_to_task_converter.convert(
                    allowed_priorities=allowed_priorities,
                )
                result["model_work_admission"] = (
                    self.model_work_discovery.record_admission(conversion)
                )
                result["discovery_tasks"] = conversion.get("tasks_created", 0)
        except Exception as e:
            self._log_error("discovery_mode", str(e))

        try:
            unblocked = self.task_pool.unblock_ready_dependencies(delivery_workspace=self.base_dir)
            result["blocked_unblocked"] = len(unblocked)
            result["delivery_recovered"] = sum(task.status == "review" for task in unblocked)
        except Exception as e:
            self._log_error("blocked_check", str(e))

        try:
            for _ in range(2):
                task = self.researcher.pick_up_task(priority="any")
                if not task:
                    break
                try:
                    # Before any research or worker call, so reused knowledge can
                    # reach the work itself rather than decorate it afterwards.
                    self._run_knowledge_reuse_stage(task, result)
                    if task.depends_on and not self.task_pool.check_depends_satisfied(task):
                        self.task_pool.block_task(
                            task.task_id,
                            reason=f"依赖未满足: {task.depends_on}",
                            actor="lifecycle",
                        )
                        continue
                    self.researcher.research_task(task)
                    result["researched"] += 1
                except Exception as e:
                    failed = self.task_pool.fail_task(
                        task.task_id,
                        str(e),
                        actor="researcher",
                        failure_type="retryable",
                        claim_id=task.claim_id,
                        fencing_token=task.fencing_token,
                    )
                    if failed is None:
                        result["stale_failure_refused"] = result.get("stale_failure_refused", 0) + 1
                    self._log_error("researcher_task", str(e), task.task_id)
        except Exception as e:
            self._log_error("researcher", str(e))
        self._run_declared_deliveries(result)
        try:
            review_tasks = self.task_pool.list_tasks(status="review", limit=3)
            for task in review_tasks:
                validation_result = self.validator.validate_task(task)
                result["validated"] += 1
                # Validator 已经把未通过任务退回 pending；在同一条任务上
                # 只做一次有界质询，避免模型互相追问形成无限循环。
                persisted = self.task_pool.load_task(task.task_id) or task
                if (
                    not validation_result.get("passed")
                    and validation_result.get("objections")
                    and not persisted.outputs.get("terminal_non_convergent")
                    and getattr(self, "inquiry_pipeline", None) is not None
                    and result["inquiries"] < 1
                ):
                    inquiry_result = self.inquiry_pipeline.run(persisted, validation_result)
                    persisted.outputs["inquiry_pipeline"] = {
                        **inquiry_result,
                        "production_integration": False,
                        "provider_write_authority": False,
                    }
                    self.task_pool.update_task(persisted)
                    result["inquiries"] += 1
                    if inquiry_result.get("final_verdict") == "passed":
                        result["inquiry_resolved"] += 1
                    else:
                        result["inquiry_unresolved"] += 1
        except Exception as e:
            self._log_error("validator", str(e))

        try:
            approved_tasks = self.task_pool.list_tasks(status="approved", limit=5)
            for task in approved_tasks:
                if not task.guardian_decision:
                    self.guardian.judge(task)
                    result["judged"] += 1
        except Exception as e:
            self._log_error("guardian", str(e))

        try:
            result["policy_cards_projected"] = self._project_verified_policy_cards(result)
        except Exception as e:
            self._log_error("policy_feedback_projection", str(e))

        try:
            approved_tasks = self.task_pool.list_tasks(status="approved", limit=5)
            for task in approved_tasks:
                if not self.archivist.archive_task(task):
                    continue
                result["archived"] += 1
                receipt = self.outcome_receipt_recorder.stage(task)
                if receipt.get("status") == "PENDING_EXTERNAL_VERIFICATION":
                    result["outcome_receipts_staged"] = result.get("outcome_receipts_staged", 0) + 1
                self.task_pool.update_task(task)
                self._deposit_archived_experience(task, result)
                if self.skill_generator:
                    try:
                        skill = self.skill_generator.generate_skill_from_task(task)
                        if skill:
                            if "skills_generated" not in result:
                                result["skills_generated"] = 0
                            result["skills_generated"] += 1
                    except Exception as e:
                        self._log_error("skill_generation", str(e))
        except Exception as e:
            self._log_error("archivist", str(e))

        try:
            result["governed_external_mining_receipts_refreshed"] = self._refresh_governed_external_mining_receipts()
        except Exception as e:
            self._log_error("governed_external_mining_receipts", str(e))

        try:
            result["daily_growth"] = self.daily_growth.build()
        except Exception as e:
            self._log_error("daily_growth", str(e))

        try:
            preflight = self.state.get("cycle_progress", {}).get("finance_preflight")
            if isinstance(preflight, dict):
                result["finance_work_window"] = preflight
            elif self.finance_work_windows:
                finance_heartbeat = self._start_stage_heartbeat("finance_work_window")
                try:
                    result["finance_work_window"] = self.finance_work_windows.build()
                finally:
                    self._stop_stage_heartbeat(finance_heartbeat)
                    self.heartbeat.status.pop("current_stage", None)
                    self.heartbeat.status.pop("stage_heartbeat_at", None)
                    self.heartbeat.beat(reason="stage:finance_work_window_complete")
        except Exception as e:
            self._log_error("finance_work_window", str(e))

        try:
            lock_owner = self._read_lock_owner(self.daemon_lock_file)
            lock_binding = (
                "matched"
                if (
                    lock_owner.get("pid") == os.getpid()
                    and lock_owner.get("run_id") == self.run_id
                    and lock_owner.get("token") == self.daemon_lock_token
                )
                else "unverified"
            )
            result["hourly_task_service"] = self.hourly_task_service.record(
                pending_before,
                result,
                executor_context={
                    "pid": os.getpid(),
                    "run_id": self.run_id,
                    "lock_binding": lock_binding,
                },
            )
        except Exception as e:
            self._log_error("hourly_task_service", str(e))

        try:
            # This only releases an already-observed, evidence-complete
            # lifecycle gap as sandbox research food.  It never executes the
            # Free Zone, creates TaskPool work, or alters production authority.
            result["reality_free_zone_relay"] = self.reality_gap_relay.scan_and_release()
            result["free_zone_loop_status"] = self.free_zone_loop_status.build(
                relay_result=result["reality_free_zone_relay"]
            )
            self.free_zone_loop_status.write(result["free_zone_loop_status"])
        except Exception as e:
            self._log_error("reality_free_zone_relay", str(e))

        try:
            result["daily_shift"] = self.daily_shift.build(
                daemon_state_path=str(self.state_file)
            )
        except Exception as e:
            self._log_error("daily_shift", str(e))

        try:
            buried = self.task_pool.check_graveyard()
            result["graveyarded"] = len(buried)
        except Exception as e:
            self._log_error("graveyard", str(e))

        try:
            all_tasks = self.task_pool.list_tasks(limit=100, sort_by="reference_count")
            for task in all_tasks[:20]:
                # check_heat_upgrade only persists when it actually upgrades a
                # priority. Calling update_task unconditionally made every
                # unmodified task pass through _save_task -> touch(), rewriting
                # the file and refreshing mtime/updated_at with no audit or
                # ledger row. That masked real modification times and cost
                # ~20 atomic writes per cycle. The return value was the
                # intended gate all along.
                if self.task_pool.check_heat_upgrade(task):
                    self._log_error("heat_upgrade", task.task_id)
        except Exception as e:
            self._log_error("heat_upgrade", str(e))

        try:
            if self.task_creator:
                creator_result = self.task_creator.scan_and_create(
                    max_new=2,
                    allowed_priorities=None if production_policy["task_creator"] else {"critical", "high"},
                )
                result["task_creator_tasks"] = len(creator_result.get("tasks_created", []))
                result["task_creator_summary"] = creator_result.get("scan_summary", "")
        except Exception as e:
            self._log_error("task_creator", str(e))

        try:
            result["model_pipeline"] = self._model_pipeline_metrics()
        except Exception as e:
            self._log_error("model_pipeline_metrics", str(e))
        try:
            result["free_zone_autonomy"] = self._run_free_zone_autonomy_if_due()
        except Exception as e:
            self._log_error("free_zone_autonomy", str(e))
        try:
            result["sandbox_society"] = self._run_sandbox_society_if_due()
        except Exception as e:
            self._log_error("sandbox_society", str(e))
        try:
            if self.free_zone_reflection_relay:
                result["free_zone_reflection"] = self.free_zone_reflection_relay.reflect_available()
        except Exception as e:
            self._log_error("free_zone_reflection", str(e))
        try:
            result["free_zone_model_shift"] = self._run_free_zone_model_shift_if_due()
        except Exception as e:
            self._log_error("free_zone_model_shift", str(e))
        try:
            result["free_zone_roundtable"] = self._run_free_zone_roundtable_if_due()
            result["free_zone_social_room"] = self._run_free_zone_social_room_if_due()
            result["free_zone_external_review"] = self._run_free_zone_external_review_if_due()
        except Exception as e:
            self._log_error("free_zone_roundtable", str(e))
        try:
            result["video_kingdom_dispatch"] = self._dispatch_video_kingdom()
        except Exception as e:
            self._log_error("video_kingdom_dispatch", str(e))
        return result

    def _dispatch_video_kingdom(self) -> Dict[str, Any]:
        """Turn each existing daemon observation cycle into one idempotent VK card.

        The ACE daemon remains the sole clock. The card is research-only and is
        consumed by a later Video Kingdom shift; no model/provider is called here.
        """
        configured = self.config.get("runtime", {}).get("video_kingdom_root")
        root = Path(configured) if configured else (self.base_dir.parent / "ace_video_kingdom_git")
        if not root.exists():
            return {"status": "VIDEO_KINGDOM_ROOT_UNAVAILABLE", "root": str(root)}
        patrol = {}
        try:
            import sys as _sys
            vk_tools = root / "tools"
            if str(vk_tools.parent) not in _sys.path:
                _sys.path.insert(0, str(vk_tools.parent))
            from tools.patrol_and_doctor import inspect as _inspect
            patrol = _inspect(root)
        except Exception as exc:
            patrol = {"warnings": [{"issue": "PATROL_UNAVAILABLE", "detail": str(exc)}]}
        # Consume at most one card that was already pending before this cycle.
        # The old order dispatched first and then immediately consumed the new
        # card, making a handoff look complete while no later Video Kingdom
        # shift could claim it.  Keep the existing single control surface, but
        # leave the freshly-created card pending for the next shift.
        consumed = VideoKingdomConsumer(root).consume_one(patrol=patrol)
        dispatched = VideoKingdomDispatch(root).observe_and_dispatch(trigger="ace_daemon_cycle", patrol=patrol)
        return {
            **dispatched,
            "consumed": consumed,
            "linkage": {
                "ace_to_video_kingdom": "CARD_QUEUED" if dispatched.get("status") == "DISPATCHED" else dispatched.get("status", "UNKNOWN"),
                "prior_card_consumption": consumed.get("status", "UNKNOWN"),
                "provider_calls_from_ace_cycle": 0,
                "production_integration": False,
                "next_owner": "video_kingdom_shift" if dispatched.get("status") == "DISPATCHED" else "none",
            },
        }

    def _run_free_zone_autonomy_if_due(self) -> Dict[str, Any]:
        """Use the existing daemon's dedicated evening turn for sandbox life.

        This is not a scheduler and never creates TaskPool work.  It gives the
        Free Zone one bounded, locally evidenced experiment each evening so a
        healthy production queue cannot starve curiosity indefinitely.
        """
        now = datetime.now()
        if (now.hour, now.minute) < (18, 30):
            return {"status": "WAITING_FOR_DEDICATED_SHIFT"}
        day = now.strftime("%Y-%m-%d")
        if self.state.get("free_zone_autonomy_date") == day:
            return {"status": "ALREADY_RUN_TODAY"}
        config = self.config.get("runtime", {})
        report = FreeZoneAutonomy(
            self.base_dir / "07_SANDBOX" / "free_research"
        ).run_turn(
            max_experiments=1,
            allow_external=bool(config.get("allow_external_learning", False)),
            execution_context={
                "trigger_kind": "EXISTING_DAEMON_DEDICATED_SHIFT",
                "runner": "ace_daemon.py",
                "pid": os.getpid(),
                "run_id": self.run_id,
                "shift_kind": "OFF_DUTY",
            },
        )
        self.state["free_zone_autonomy_date"] = day
        self.state["free_zone_autonomy_last"] = {
            "status": report.get("event", "UNKNOWN"),
            "at": now.isoformat(),
            "candidate_count": (report.get("discovery") or {}).get("candidate_count"),
            "production_integration": report.get("production_integration", False),
            "automatic_model_call": report.get("automatic_model_call", False),
        }
        self._save_state()
        return report

    def _run_sandbox_society_if_due(self) -> Dict[str, Any]:
        """Distill completed free-zone experiments on the same evening clock.

        This is not a second scheduler.  It reuses the existing 18:30 dedicated
        shift so curiosity can execute and then be preserved, without promoting
        sandbox material into production.
        """
        now = datetime.now()
        if (now.hour, now.minute) < (18, 30):
            return {"status": "WAITING_FOR_DEDICATED_SHIFT"}
        day = now.strftime("%Y-%m-%d")
        if self.state.get("sandbox_society_date") == day:
            return {"status": "ALREADY_RUN_TODAY"}
        report = SandboxSociety(
            self.base_dir / "07_SANDBOX" / "free_research"
        ).run_turn()
        curator = (report.get("roles") or {}).get("curator") or {}
        self.state["sandbox_society_date"] = day
        self.state["sandbox_society_last"] = {
            "status": report.get("mode", "UNKNOWN"),
            "at": now.isoformat(),
            "curator_action": curator.get("action"),
            "new_distillations": len(curator.get("new_distillations") or []),
            "new_proposal_ids": len(curator.get("new_proposal_ids") or []),
            "production_integration": report.get("production_integration", False),
            "automatic_promotion": report.get("automatic_promotion", False),
            "automatic_model_call": report.get("automatic_model_call", False),
        }
        self._save_state()
        return report

    def _deposit_archived_experience(self, task, result: Dict[str, Any]) -> None:
        """Deposit one archived task and make any retention failure observable."""
        if not self.experience_deposition:
            return
        try:
            exp = self.experience_deposition.deposit_from_task(
                task, lexicon=self.lexicon, lane=DEPOSITING_LANE
            )
            if exp:
                result["experiences_deposited"] += 1
                bridge = getattr(self, "learning_return_bridge", None)
                if bridge:
                    learning_return = bridge.materialize(task, exp)
                    task.outputs["learning_return"] = learning_return
                    if getattr(self, "task_pool", None):
                        self.task_pool.update_task(task)
                    if learning_return.get("status") == "MATERIALIZED":
                        result["learning_returns_materialized"] = result.get("learning_returns_materialized", 0) + 1
        except Exception as exc:
            result["experience_deposition_failures"] += 1
            self._log_error("experience_deposition", str(exc), task.task_id)

    def _run_free_zone_model_shift_if_due(self) -> Dict[str, Any]:
        # Due-cause telemetry via the shared gate vocabulary: a stage that
        # silently skips is indistinguishable from "not due" without it.
        # Read-only bookkeeping; the cycle persists state each round.
        from core.stage_gates import evaluate_gates, record_gate

        cfg = self.config.get("runtime", {}).get("free_zone_model_shift", {})
        now = datetime.now()
        day = now.strftime("%Y-%m-%d")
        enabled = bool(isinstance(cfg, dict) and cfg.get("enabled"))
        in_window = (now.hour, now.minute) >= (18, 30)
        pool_present = self.miner_pool is not None
        due = {
            "at": now.isoformat(),
            "enabled": enabled,
            "in_window": in_window,
            "miner_pool_present": pool_present,
            "state_date": self.state.get("free_zone_model_shift_date"),
            "today": day,
        }
        gates = {
            "config_enabled": (enabled, "free_zone_model_shift.enabled"),
            "dedicated_window": (in_window, "evening shift window from 18:30"),
            "miner_pool_ready": (pool_present, "existing miner pool instance"),
        }
        _, blocker = evaluate_gates(gates)
        if blocker != "GO":
            status = {
                "config_enabled": "DISABLED",
                "dedicated_window": "WAITING_FOR_DEDICATED_SHIFT",
                "miner_pool_ready": "NO_EXISTING_MINER_POOL",
            }[blocker]
            self.state["free_zone_model_shift_due"] = {**due, "status": status}
            record_gate(self.state, "free_zone_model_shift", gates, status)
            return {"status": status}
        shift = FreeZoneModelShift(
            self.base_dir / "07_SANDBOX" / "free_research", self.miner_pool
        )
        inbox_fingerprint = shift.inbox_fingerprint()
        previous = self.state.get("free_zone_model_shift_last", {})
        fingerprint_fresh = not (
            isinstance(previous, dict)
            and previous.get("inbox_fingerprint") == inbox_fingerprint
        )
        gates["new_invitation_set"] = (
            fingerprint_fresh or self.state.get("free_zone_model_shift_date") != day,
            "unconsumed invitation set for today",
        )
        due["fingerprint_match"] = not fingerprint_fresh
        if (
            self.state.get("free_zone_model_shift_date") == day
            and isinstance(previous, dict)
            and previous.get("inbox_fingerprint") == inbox_fingerprint
        ):
            self.state["free_zone_model_shift_due"] = {**due, "status": "ALREADY_OBSERVED_CURRENT_INVITATION_SET"}
            record_gate(self.state, "free_zone_model_shift", gates,
                        "ALREADY_OBSERVED_CURRENT_INVITATION_SET")
            return {"status": "ALREADY_OBSERVED_CURRENT_INVITATION_SET"}
        self.state["free_zone_model_shift_due"] = {**due, "status": "RUNNING_SHIFT"}
        record_gate(self.state, "free_zone_model_shift", gates, "RUNNING_SHIFT")
        result = shift.run_once(max_tokens=int(cfg.get("max_tokens", 1024)))
        self.state["free_zone_model_shift_date"] = day
        self.state["free_zone_model_shift_last"] = {
            "status": result.get("status"),
            "reason": result.get("reason"),
            "invitation": result.get("invitation"),
            "inbox_fingerprint": result.get("inbox_fingerprint", inbox_fingerprint),
            "at": now.isoformat(),
        }
        self._save_state()
        return result

    def _run_free_zone_roundtable_if_due(self) -> Dict[str, Any]:
        """Let the free twins talk to each other about an open question.

        Not a second scheduler: it reuses the existing evening free-zone window
        and the same 07_SANDBOX root as the shift and the society. It creates no
        TaskPool task, promotes nothing, and writes only inside the sandbox.
        Its own cooldown and daily call cap live in the roundtable state, so a
        quiet shift never turns into a silent skip.
        """
        from core.stage_gates import evaluate_gates, record_gate

        cfg = self.config.get("runtime", {}).get("free_zone_roundtable", {})
        now = datetime.now()
        enabled = bool(isinstance(cfg, dict) and cfg.get("enabled", True))
        in_window = (now.hour, now.minute) >= (18, 30)
        pool_present = self.miner_pool is not None
        gates = {
            "config_enabled": (enabled, "free_zone_roundtable.enabled (default on)"),
            "dedicated_window": (in_window, "evening free-zone window from 18:30"),
            "miner_pool_ready": (pool_present, "existing miner pool instance"),
        }
        _, blocker = evaluate_gates(gates)
        if blocker != "GO":
            status = {
                "config_enabled": "DISABLED",
                "dedicated_window": "WAITING_FOR_DEDICATED_SHIFT",
                "miner_pool_ready": "NO_EXISTING_MINER_POOL",
            }[blocker]
            record_gate(self.state, "free_zone_roundtable", gates, status)
            return {"status": status}
        roundtable = FreeZoneRoundtable(
            self.base_dir / "07_SANDBOX" / "free_research", self.miner_pool
        )
        result = roundtable.run_once(max_tokens=int(cfg.get("max_tokens", 512)))
        if result.get("status") == "ROUNDTABLE_RECORDED":
            gates["ran_this_cycle"] = (True, "session recorded in sandbox")
        record_gate(
            self.state,
            "free_zone_roundtable",
            gates,
            str(result.get("status")),
            {"session_id": result.get("session_id", ""), "at": now.isoformat()},
        )
        self.state["free_zone_roundtable_last"] = {
            "status": result.get("status"),
            "reason": result.get("reason"),
            "session_id": result.get("session_id"),
            "seats_spoken": result.get("seats_spoken", 0),
            "model_calls": result.get("model_calls", 0),
            "distillation_status": result.get("distillation_status"),
            "at": now.isoformat(),
            "production_integration": False,
        }
        self._save_state()
        return result

    def _run_free_zone_social_room_if_due(self) -> Dict[str, Any]:
        """Let the free models run their own conversation under a gate.

        The roundtable asks two structured rounds of every seat. This room does
        not: a gate seat decides who speaks next, a member may PASS, and a rolling
        room memory survives across sessions. Same sandbox, same window, same
        one-way production boundary as the roundtable and the shift - no second
        scheduler and no TaskPool producer.
        """
        from core.stage_gates import evaluate_gates, record_gate

        cfg = self.config.get("runtime", {}).get("free_zone_social_room", {})
        now = datetime.now()
        enabled = bool(isinstance(cfg, dict) and cfg.get("enabled", True))
        in_window = (now.hour, now.minute) >= (18, 30)
        pool_present = self.miner_pool is not None
        gates = {
            "config_enabled": (enabled, "free_zone_social_room.enabled (default on)"),
            "dedicated_window": (in_window, "evening free-zone window from 18:30"),
            "miner_pool_ready": (pool_present, "existing miner pool instance"),
        }
        _, blocker = evaluate_gates(gates)
        if blocker != "GO":
            status = {
                "config_enabled": "DISABLED",
                "dedicated_window": "WAITING_FOR_DEDICATED_SHIFT",
                "miner_pool_ready": "NO_EXISTING_MINER_POOL",
            }[blocker]
            record_gate(self.state, "free_zone_social_room", gates, status)
            return {"status": status}
        room = FreeZoneSocialRoom(
            self.base_dir / "07_SANDBOX" / "free_research", self.miner_pool
        )
        result = room.run_once(max_tokens=int(cfg.get("max_tokens", 512)))
        if result.get("status") == "SOCIAL_ROOM_RECORDED":
            gates["ran_this_cycle"] = (True, "session recorded in sandbox")
        record_gate(
            self.state,
            "free_zone_social_room",
            gates,
            str(result.get("status")),
            {"session_id": result.get("session_id", ""), "at": now.isoformat()},
        )
        self.state["free_zone_social_room_last"] = {
            "status": result.get("status"),
            "reason": result.get("reason"),
            "session_id": result.get("session_id"),
            "speeches": result.get("speeches", 0),
            "passes": result.get("passes", 0),
            "distinct_speakers": result.get("distinct_speakers", 0),
            "model_calls": result.get("model_calls", 0),
            "distillation_status": result.get("distillation_status"),
            "at": now.isoformat(),
            "production_integration": False,
        }
        self._save_state()
        return result

    def _run_free_zone_external_review_if_due(self) -> Dict[str, Any]:
        """Give the 67 tasks waiting on outside evidence an outside reader.

        Their own verdict is ``等待人工或外部新证据``. ACE's researcher cannot supply
        that: re-reading its own memory is what the cap was counting. An unrelated
        free model can read the task once, from outside, and name what a fresh
        verifier should check. That answer is free-zone material - it never
        reopens a task, never writes to TaskPool, and never becomes a fact here.
        The steward decides through the existing bridge, which is the only door.
        """
        from core.stage_gates import evaluate_gates, record_gate

        cfg = self.config.get("runtime", {}).get("free_zone_external_review", {})
        now = datetime.now()
        enabled = bool(isinstance(cfg, dict) and cfg.get("enabled", True))
        in_window = (now.hour, now.minute) >= (18, 30)
        pool_present = self.miner_pool is not None
        gates = {
            "config_enabled": (enabled, "free_zone_external_review.enabled (default on)"),
            "dedicated_window": (in_window, "evening free-zone window from 18:30"),
            "miner_pool_ready": (pool_present, "existing miner pool instance"),
        }
        _, blocker = evaluate_gates(gates)
        if blocker != "GO":
            status = {
                "config_enabled": "DISABLED",
                "dedicated_window": "WAITING_FOR_DEDICATED_SHIFT",
                "miner_pool_ready": "NO_EXISTING_MINER_POOL",
            }[blocker]
            record_gate(self.state, "free_zone_external_review", gates, status)
            return {"status": status}
        reviewer = FreeZoneExternalReviewer(
            self.base_dir,
            self.base_dir / "07_SANDBOX" / "free_research",
            self.miner_pool,
        )
        result = reviewer.run_once(
            limit=int(cfg.get("per_cycle", 2)),
            max_tokens=int(cfg.get("max_tokens", 512)),
        )
        record_gate(
            self.state,
            "free_zone_external_review",
            gates,
            str(result.get("status")),
            {"experiment_id": result.get("experiment_id", ""), "at": now.isoformat()},
        )
        self.state["free_zone_external_review_last"] = {
            "status": result.get("status"),
            "reason": result.get("reason"),
            "experiment_id": result.get("experiment_id"),
            "tasks_reviewed": result.get("tasks_reviewed", 0),
            "reviews_written": result.get("reviews_written", 0),
            "verdict_histogram": result.get("verdict_histogram"),
            "at": now.isoformat(),
            "production_integration": False,
        }
        self._save_state()
        return result

    def _run_autonomous_loop(self, max_depth: int = 20) -> Dict[str, Any]:
        lifecycle = self._run_task_lifecycle()
        if lifecycle.get("skipped"):
            return {
                "iterations": 0,
                "max_depth_reached": max_depth,
                "tasks_executed": 0,
                "tasks_blocked": 0,
                "tasks_failed": 0,
                "events_emitted": 0,
                "depth_distribution": {},
                "stop_reason": lifecycle["reason"],
                "delegated_to": "task_lifecycle",
            }
        return {
            "iterations": 1,
            "max_depth_reached": max_depth,
            "tasks_executed": lifecycle.get("researched", 0),
            "tasks_blocked": 0,
            "tasks_failed": 0,
            "events_emitted": 0,
            "depth_distribution": {"lifecycle_round": 1},
            "stop_reason": "delegated_to_task_lifecycle",
            "delegated_to": "task_lifecycle",
            "lifecycle": lifecycle,
        }

    def _run_local_only_work(self, limit: int = 2) -> Dict[str, Any]:
        """Consume evidence-only work while model continuation is closed.

        A degraded provider must not freeze the whole ecology.  This narrow
        lane handles only the feedback tasks created by the Free Zone relay:
        it verifies local hashes, records the result, and leaves the task in
        ``review`` for the normal validator/guardian path.  It never calls a
        provider and never promotes anything to production.
        """
        summary = {"claimed": 0, "reviewed": 0, "blocked": 0, "provider_calls": 0, "production_integration": False}
        if not self.task_pool:
            return summary
        for candidate in self.task_pool.list_tasks(status="pending", limit=10000, sort_by="created"):
            if summary["claimed"] >= limit:
                break
            admission = (candidate.outputs or {}).get("admission", {})
            source_ref = str(admission.get("source_ref", ""))
            if not source_ref.startswith("free_zone_observation:"):
                continue
            task = self.task_pool.claim_task(candidate.task_id, "ace-local-evidence", lease_seconds=300)
            if not task:
                continue
            summary["claimed"] += 1
            try:
                feedback = (task.outputs or {}).get("free_zone_feedback", {})
                source = feedback.get("source", {})
                source_path = self.base_dir / str(source.get("ref", ""))
                feedback_id = str(feedback.get("feedback_id", ""))
                feedback_path = self.base_dir / "08_GOVERNANCE" / "free_zone_bridge" / "feedback" / f"{feedback_id}.json"
                if not source_path.is_file() or not feedback_path.is_file():
                    raise ValueError("free_zone_feedback_evidence_missing")
                distillation = json.loads(source_path.read_text(encoding="utf-8"))
                receipt = json.loads(feedback_path.read_text(encoding="utf-8"))
                stored_distillation_hash = str(source.get("distillation_sha256", ""))
                unsigned_distillation = dict(distillation)
                unsigned_distillation.pop("distillation_hash", None)
                actual_distillation_hash = hashlib.sha256(json.dumps(unsigned_distillation, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
                unsigned_feedback = dict(receipt)
                stored_feedback_hash = unsigned_feedback.pop("feedback_hash", "")
                actual_feedback_hash = hashlib.sha256(json.dumps(unsigned_feedback, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
                if stored_distillation_hash != actual_distillation_hash or stored_feedback_hash != actual_feedback_hash:
                    raise ValueError("free_zone_feedback_hash_mismatch")
                task.add_evidence("本地验证通过：自由区 distillation 与 ACE feedback 回执哈希一致。", source=str(feedback_path.relative_to(self.base_dir).as_posix()))
                task.research_notes.append({"note": "本地证据核验完成，等待独立 Validator/Guardian；未调用模型。", "researcher": "ace-local-evidence", "at": datetime.now().isoformat()})
                task.result = {"outcome": "LOCAL_EVIDENCE_VERIFIED", "distillation_hash": actual_distillation_hash, "feedback_hash": actual_feedback_hash, "production_integration": False}
                task.status = "review"
                if self.task_pool.update_task(task):
                    summary["reviewed"] += 1
                else:
                    summary["blocked"] += 1
            except Exception as error:
                failed = self.task_pool.fail_task(
                    task.task_id, str(error), actor="ace-local-evidence", failure_type="external_condition",
                    claim_id=task.claim_id, fencing_token=task.fencing_token,
                )
                if failed is not None:
                    summary["blocked"] += 1
                else:
                    summary["stale_failure_refused"] = summary.get("stale_failure_refused", 0) + 1
        return summary

    def _execute_task_with_worker(self, task) -> Dict[str, Any]:
        return {
            "status": "blocked",
            "reason": "superseded_by_task_lifecycle",
            "task_id": task.task_id,
            "delegated_to": "task_lifecycle",
        }

    def _record_system_observations(self) -> int:
        """
        在主循环末尾收集当前系统状态，生成 Observation 记录。

        这是 RO（Runtime Observer）的核心职责：
        不是判断，而是客观记录当前系统状态。
        由后续的 Observation → Task 规则引擎决定是否生成 Task。
        """
        if not self.runtime_observer:
            return 0

        obs_count = 0
        task_pool_stats = self.task_pool.get_stats() if self.task_pool else {}
        by_status = task_pool_stats.get("by_status", {})

        review_count = by_status.get("review", 0)
        pending_count = by_status.get("pending", 0)
        active_count = by_status.get("active", 0)
        blocked_count = by_status.get("blocked", 0)
        total = task_pool_stats.get("total", 0)

        # === 瓶颈类 Observation ===
        if review_count >= 5 or (review_count > 0 and active_count == 0 and pending_count == 0):
            self.runtime_observer.record(
                description=f"Review 队列积压 {review_count} 个任务，Runtime 流水线在 Validator 阶段阻塞。"
                           f"当前 pending={pending_count}, active={active_count}。",
                system_state={
                    "review": review_count,
                    "pending": pending_count,
                    "active": active_count,
                    "blocked": blocked_count,
                    "total": total,
                },
                severity="critical" if review_count >= 10 else "high",
                source="daemon_loop",
                category="bottleneck",
            )
            obs_count += 1

        # === 词库缺口 Observation ===
        lex_stats = self.lexicon.get_stats()
        gap_categories = [
            cat for cat, cnt in lex_stats.get("categories", {}).items()
            if cnt < 5
        ]
        if len(gap_categories) >= 3:
            concepts = lex_stats.get("total_concepts", 0)
            # 统计待分类概念数
            uncategorized = 0
            try:
                lexicon_path = self.base_dir / "06_RUNTIME" / "ace" / "data" / "memory" / "lexicon.json"
                if lexicon_path.exists():
                    lex_data = json.load(open(lexicon_path, "r", encoding="utf-8"))
                    concepts_map = lex_data.get("concepts", {})
                    uncategorized = sum(
                        1 for c in concepts_map.values()
                        if isinstance(c, dict) and c.get("category") == "待分类"
                    )
            except Exception:
                pass

            self.runtime_observer.record(
                description=f"词库存在 {len(gap_categories)} 个稀缺分类（< 5 个概念），"
                           f"另有 {uncategorized} 个概念待分类。",
                system_state={
                    "gap_categories": gap_categories,
                    "total_concepts": concepts,
                    "uncategorized": uncategorized,
                    "all_categories": lex_stats.get("categories", {}),
                },
                severity="medium",
                source="daemon_loop",
                category="gap",
            )
            obs_count += 1

        # === 碎片积压 Observation ===
        if self.fragment_index:
            fi_stats = self.fragment_index.get_stats()
            fragment_statuses = fi_stats.get("by_status", {})
            pending_scan = fragment_statuses.get("pending_scan", 0)
            archaeologized = fragment_statuses.get("archaeologized", 0)
            if pending_scan > 500:
                self.runtime_observer.record(
                    description=f"碎片索引积压 {pending_scan} 个未考古文件，已考古 {archaeologized} 个。",
                    system_state={
                        "total": fi_stats.get("total", 0),
                        "pending_scan": pending_scan,
                        "archaeologized": archaeologized,
                    },
                    severity="medium",
                    source="daemon_loop",
                    category="gap",
                )
                obs_count += 1

        # === 跨智能体学习未激活 ===
        last_mine_seed = self.state.get("last_mine_seed_scan", "never")
        if last_mine_seed == "never":
            self.runtime_observer.record(
                description="mine-seed 扫描器从未执行，跨智能体学习通道关闭。",
                system_state={
                    "last_mine_seed_scan": last_mine_seed,
                    "mine_seed_path": str(self.mine_seed_path) if self.mine_seed_path else None,
                },
                severity="medium",
                source="daemon_loop",
                category="gap",
            )
            obs_count += 1

        # === 近期错误 Observation ===
        errors = self.state.get("errors", [])
        recent_errors = []
        now = datetime.now()
        for e in errors:
            try:
                t = datetime.fromisoformat(e.get("time", "").replace("Z", ""))
                if (now - t).total_seconds() < 86400:
                    recent_errors.append({
                        "module": e.get("module", "?"),
                        "error": e.get("error", "?")[:60],
                        "occurred_at": t.isoformat(),
                    })
            except Exception:
                pass

        if len(recent_errors) > 3:
            error_groups = sorted({
                f"{e['module']}: {e['error']}" for e in recent_errors
            })
            latest_error_at = max(e["occurred_at"] for e in recent_errors)
            self.runtime_observer.record(
                description=f"近24小时出现 {len(recent_errors)} 个系统错误。",
                system_state={
                    "recent_error_count": len(recent_errors),
                    "error_samples": error_groups[:5],
                    "latest_error_at": latest_error_at,
                },
                severity="high",
                source="daemon_loop",
                category="anomaly",
                dedup_key={
                    "error_groups": error_groups,
                    "latest_error_at": latest_error_at,
                },
            )
            obs_count += 1

        # === 磁盘空间 Observation ===
        import shutil
        try:
            usage = shutil.disk_usage(str(self.base_dir))
            free_pct = usage.free / usage.total * 100
            free_gb = usage.free / (1024 ** 3)
            if free_pct < 15:
                self.runtime_observer.record(
                    description=f"磁盘剩余空间不足：{free_pct:.1f}% ({free_gb:.1f}GB）。",
                    system_state={
                        "disk_free_pct": round(free_pct, 1),
                        "disk_free_gb": round(free_gb, 1),
                    },
                    severity="high",
                    source="daemon_loop",
                    category="health",
                )
                obs_count += 1
        except Exception:
            pass

        # === 计划任务未执行 Observation ===
        # 通过检查 checkup_history 来判断
        checkup_file = self.base_dir / "ops" / "logs" / "checkup_history.jsonl"
        if checkup_file.exists():
            try:
                lines = checkup_file.read_text(encoding="utf-8").strip().split("\n")
                if lines:
                    last_checkup = json.loads(lines[-1])
                    last_time = last_checkup.get("timestamp", "")
                    if last_time:
                        last_dt = datetime.fromisoformat(last_time)
                        hours_since = (now - last_dt).total_seconds() / 3600
                        if hours_since > 25:
                            self.runtime_observer.record(
                                description=f"计划任务超过 {hours_since:.0f} 小时未执行，自动巡检可能中断。",
                                system_state={
                                    "task_never_run": False,
                                    "last_checkup": last_time,
                                    "hours_since": round(hours_since, 1),
                                },
                                severity="medium",
                                source="daemon_loop",
                                category="improvement",
                            )
                            obs_count += 1
                    overall = last_checkup.get("overall")
                    if overall in {"error", "warning"}:
                        self.runtime_observer.record(
                            description=f"巡检结果为 {overall}，已捕获探针诊断。",
                            system_state={
                                "checkup_path": str(checkup_file),
                                "checkup_snapshot": last_checkup,
                            },
                            severity="high" if overall == "error" else "medium",
                            source="checkup_history",
                            category="health",
                            auto_generated=True,
                            dedup_key={
                                "timestamp": last_time,
                                "overall": overall,
                            },
                        )
                        obs_count += 1
            except Exception:
                pass

        # === 宿主会话感知（只读元数据，不建任务、不读对话正文） ===
        try:
            snapshot = observe_host_sessions(
                observer=self.runtime_observer,
                base_dir=self.base_dir,
                manifest_path=self.base_dir / "agent_team" / "active_work_manifest.json",
            )
            if snapshot.get("observation_id"):
                obs_count += 1
        except Exception:
            pass

        return obs_count

    def export_artifacts_and_sync(
        self,
        decision: Dict,
        action_results: List[Dict],
        total_concepts_added: int,
        total_indexed: int,
    ) -> Dict[str, Any]:
        """导出考古产物并同步到 mine-seed 仓库"""
        result = {"exported": False, "synced": False, "details": {}}

        if not self.exporter or not self.syncer:
            result["error"] = "exporter_or_syncer_not_initialized"
            return result

        try:
            lex_data = self.lexicon.to_dict() if hasattr(self.lexicon, 'to_dict') else {
                "concepts": {c["name"]: c for c in self.lexicon.list_concepts(limit=10000)},
                "categories": {cat: self.lexicon._categories.get(cat, []) for cat in self.lexicon.list_categories()},
                "version": "auto_export",
                "exported_at": datetime.now().isoformat(),
            }
        except Exception as e:
            self._log_error("export_lexicon", str(e))
            lex_data = {"error": str(e)}

        try:
            mem_entries = self.memory_gateway.search(limit=5000)
            mem_data = {
                "total": len(mem_entries),
                "entries": mem_entries,
                "exported_at": datetime.now().isoformat(),
            }
        except Exception as e:
            self._log_error("export_memory", str(e))
            mem_data = {"error": str(e)}

        eco_stats = None
        if self.eco_parser:
            try:
                eco_stats = self.eco_parser.get_layer_stats()
            except Exception:
                eco_stats = None

        slice_results = {}
        if self.slice_clusterer:
            try:
                slice_results["overview"] = self.slice_clusterer.get_overview()
            except Exception:
                pass

        today = datetime.now().strftime("%Y-%m-%d")
        actions_list = [a.get("type") for a in decision.get("actions", [])]
        summary_text = (
            f"- 行动: {', '.join(actions_list)}\n"
            f"- 新增概念: {total_concepts_added}\n"
            f"- 新增索引: {total_indexed}\n"
            f"- 词库总量: {len(self.lexicon.list_concepts(limit=10000))}\n"
            f"- 记忆索引总量: {self.memory_gateway.get_stats().get('total', 0)}\n"
        )

        try:
            export_result = self.exporter.export_all(
                lexicon_data=lex_data,
                memory_index_data=mem_data,
                daemon_state=self.state,
                daily_summary=summary_text,
                eco_stats=eco_stats,
                slice_results=slice_results,
            )
            result["exported"] = True
            result["details"]["export"] = export_result
        except Exception as e:
            self._log_error("export_all", str(e))
            result["details"]["export_error"] = str(e)
            return result

        # 注意：不再直接调用 syncer.sync() — 所有同步决策统一由 Repository Curator 做出
        # Curator 在主循环末尾被唤醒，对所有产物进行评分、去重、分类后再同步
        result["synced"] = False  # Curator 将在后续独立处理
        result["details"]["sync"] = {"note": "deferred_to_curator"}

        return result

    def write_daily_summary(
        self,
        decision: Dict,
        action_results: List[Dict],
        total_concepts_added: int,
        total_indexed: int,
    ) -> str:
        today = datetime.now().strftime("%Y-%m-%d")

        actions_summary = []
        for i, action in enumerate(decision.get("actions", [])):
            atype = action.get("type", "unknown")
            reason = action.get("reason", "")
            result = action_results[i] if i < len(action_results) else {}

            if atype == "eco_mining":
                layer_name = action.get("layer_name", "")
                mined = result.get("mined", 0)
                patterns = result.get("patterns_found", 0)
                concepts = result.get("concept_candidates", [])
                indexed = result.get("indexed", 0)
                actions_summary.append(
                    f"eco挖矿[{layer_name}]: 挖了 {mined} 条，发现 {patterns} 种模式，索引 {indexed} 条，新概念候选 {len(concepts)} 个"
                )
            elif atype == "slice_mining":
                mode_name = action.get("mode_name", "")
                actions_summary.append(f"切片考古[{mode_name}]: 完成分析")
            elif atype == "disk_scan":
                targets = action.get("targets", [])
                actions_summary.append(
                    f"磁盘扫描: 扫了 {len(targets)} 个路径，新索引 {result.get('new_indexed', 0)} 个文件"
                )
            elif atype == "lexicon_gap":
                cats = action.get("categories", [])
                actions_summary.append(
                    f"词库缺口: {len(cats)} 个分类待补充，本轮新增 {total_concepts_added} 个概念"
                )
            elif atype == "no_new_discovery":
                actions_summary.append("今日无新增发现，但现有证据未改变结论")
            else:
                actions_summary.append(f"{atype}: {reason}")

        lex_stats = self.lexicon.get_stats()
        mem_stats = self.memory_gateway.get_stats()

        mining_progress = self.state.get("mining_progress", {})
        eco_prog = mining_progress.get("eco_layer", {})
        eco_summary_lines = []
        for layer, prog in eco_prog.items():
            offset = prog.get("offset", 0)
            eco_summary_lines.append(f"  - {layer}: 已挖 {offset} 条")

        summary_content = (
            f"日期: {today}\n"
            f"运行时间: {datetime.now().strftime('%H:%M:%S')}\n\n"
            f"【今日行动】\n"
            + "\n".join("- " + a for a in actions_summary)
            + f"\n\n【词库状态】\n"
            f"- 概念总数: {lex_stats.get('total_concepts', 0)}\n"
            f"- 分类总数: {lex_stats.get('total_categories', 0)}\n"
            f"- 本轮新增概念: {total_concepts_added}\n\n"
            f"【记忆索引状态】\n"
            f"- 总条目数: {mem_stats.get('total', 0)}\n"
            f"- 类型分布: {json.dumps(mem_stats.get('by_type', {}), ensure_ascii=False)}\n"
            f"- 本轮新增索引: {total_indexed}\n\n"
        )

        if eco_summary_lines:
            summary_content += "【eco_layer 挖矿进度】\n" + "\n".join(eco_summary_lines) + "\n\n"

        errors = self.state.get("errors", [])
        if errors:
            today_errors = [e for e in errors if e.get("time", "").startswith(today)]
            if today_errors:
                summary_content += f"【今日错误记录】\n- 错误数: {len(today_errors)}\n"
                for e in today_errors[:5]:
                    summary_content += f"  - {e['module']}: {e['error'][:50]}\n"
                summary_content += "\n"

        if hasattr(self, 'heartbeat'):
            hb_status = self.heartbeat.get_status()
            summary_content += "【系统存活状态】\n"
            summary_content += f"- 心跳状态: {hb_status.get('status', 'unknown')}\n"
            summary_content += f"- 累计心跳: {hb_status.get('beat_count', 0)} 次\n"
            summary_content += f"- 死亡次数: {hb_status.get('death_count', 0)} 次\n"
            summary_content += f"- 当前存活: {hb_status.get('current_uptime_seconds', 0)}s\n"
            summary_content += "\n"

        if hasattr(self, 'self_healing'):
            healing_stats = self.self_healing.get_healing_stats()
            if healing_stats.get('total_healing_events', 0) > 0:
                summary_content += "【自我修复记录】\n"
                summary_content += f"- 修复事件: {healing_stats.get('total_healing_events', 0)} 次\n"
                summary_content += f"- 成功率: {healing_stats.get('success_rate', 0)*100:.1f}%\n"
                by_type = healing_stats.get('by_issue_type', {})
                if by_type:
                    top_types = sorted(by_type.items(), key=lambda x: -x[1])[:3]
                    summary_content += f"- 主要类型: {', '.join(f'{k}({v})' for k, v in top_types)}\n"
                summary_content += "\n"

        summary_id = self.memory_gateway.add(
            title=f"运行周期摘要 - {today}",
            content=summary_content,
            memory_type="cycle_summary",
            category="系统运行记录",
            source="ace_daemon",
            tags=["daemon", "cycle", today],
        )

        daily_record = {
            "date": today,
            "summary_id": summary_id,
            "summary_kind": "cycle_summary",
            "actions": [a.get("type") for a in decision.get("actions", [])],
            "concepts_added": total_concepts_added,
            "files_indexed": total_indexed,
            "ran_at": datetime.now().isoformat(),
        }

        if "daily_summaries" not in self.state:
            self.state["daily_summaries"] = []
        self.state["daily_summaries"].insert(0, daily_record)
        self.state["daily_summaries"] = self.state["daily_summaries"][:90]

        self.state["last_run"] = datetime.now().isoformat()
        self.state["last_lexicon_count"] = lex_stats.get("total_concepts", 0)
        self.state["last_memory_count"] = mem_stats.get("total", 0)

        return summary_id

    def run_daemon(self, interval_seconds: int = 300, max_iterations: int = 0,
                   force: bool = False, dry_run: bool = False) -> Dict[str, Any]:
        """
        守护模式：持续运行，不只是跑一次。

        为什么叫守护模式？
        - 系统自己醒着，不用别人叫
        - 周期性跳心跳，证明自己活着
        - 发现问题自己修
        - 没事干的时候也不死，只是休息

        参数：
        - interval_seconds: 每轮之间的间隔（默认5分钟）
        - max_iterations: 最大轮数（0=无限）
        - force: 每轮都强制运行
        - dry_run: 只看决策不执行
        """
        self.run_id = uuid.uuid4().hex
        if not self._acquire_workspace_write_lock():
            return {
                "iterations": 0,
                "total_tasks_executed": 0,
                "uptime": 0,
                "stop_reason": "workspace_write_locked",
                "workspace_lock_conflict": self.workspace_lock_conflict,
                "healing_stats": self.self_healing.get_healing_stats(),
                "final_health": self.self_healing.diagnose(self.base_dir)["health_score"],
            }
        if not self._acquire_daemon_lock():
            self._release_workspace_write_lock()
            return {
                "iterations": 0,
                "total_tasks_executed": 0,
                "uptime": 0,
                "stop_reason": "daemon_locked",
                "healing_stats": self.self_healing.get_healing_stats(),
                "final_health": self.self_healing.diagnose(self.base_dir)["health_score"],
            }

        print("=" * 60)
        print(f"ACE 守护模式启动 — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"间隔: {interval_seconds}秒 | 最大轮数: {'无限' if max_iterations == 0 else max_iterations}")
        print("=" * 60)
        print()

        iteration = 0
        total_tasks_executed = 0
        stop_reason = ""
        self._recover_stale_cycle()
        handlers = self._install_shutdown_handlers()

        try:
            self.heartbeat.mark_starting(pid=os.getpid(), run_id=self.run_id)
            self._checkpoint_startup()
            self.heartbeat.beat(reason="startup")
            self._record_continuity("daemon_startup")
            print(f"心跳已启动。当前存活: {self.heartbeat.get_uptime_string()}")
            print()

            while True:
                if self.shutdown_event.is_set():
                    stop_reason = self.shutdown_reason or "shutdown_requested"
                    break

                iteration += 1
                if max_iterations > 0 and iteration > max_iterations:
                    stop_reason = "reached_max_iterations"
                    break

                print("-" * 60)
                print(f"第 {iteration} 轮 — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                print("-" * 60)

                # The continuation boundary is the first executable check of
                # every cycle.  Heartbeat, diagnostics, provider health and
                # task work must not run when the previous context lacks a
                # trustworthy continuation proof.
                boundary = self._check_continue_gate()
                think = self._check_cognitive_think(str(boundary.get("status") or ""))
                if boundary.get("status") != "CONTINUE":
                    # Provider degradation closes model-backed continuation,
                    # but must not terminate the daily daemon.  Keep the
                    # process alive, service the local evidence lane, and
                    # retry the governed gate on the next scheduled cycle.
                    local_work = self._run_local_only_work(limit=2)
                    self.state["local_only_work_last"] = {
                        **local_work,
                        "at": datetime.now().isoformat(),
                    }
                    self._save_state()
                    self.heartbeat.beat(reason="continue_gate_closed")
                    print(f"继续闸门关闭；本地证据车道已处理 {local_work.get('reviewed', 0)} 个任务，等待下一轮")
                    if max_iterations > 0 and iteration >= max_iterations:
                        stop_reason = "reached_max_iterations"
                        break
                    self.shutdown_event.wait(max(1, interval_seconds))
                    continue
                if think.get("status") == "LOOP_BLOCKED":
                    local_work = self._run_local_only_work(limit=2)
                    self.state["local_only_work_last"] = {
                        **local_work,
                        "at": datetime.now().isoformat(),
                    }
                    self._save_state()
                    print("COGNITIVE_THINK_LOOP_BLOCKED: skip model discovery, keep local evidence lane")
                    continue

                self._begin_cycle_progress()
                stage_started = self._start_cycle_stage("heartbeat")
                self.heartbeat.beat(reason="regular")
                self._complete_cycle_stage("heartbeat", stage_started)

                # Capture the finance observation before provider health and
                # general task work so the dynamic window is not delayed by
                # unrelated lifecycle stages.
                if not dry_run:
                    try:
                        if self.finance_work_windows:
                            finance_heartbeat = self._start_stage_heartbeat("finance_preflight")
                            try:
                                self.state.setdefault("cycle_progress", {})["finance_preflight"] = (
                                    self.finance_work_windows.build()
                                )
                            finally:
                                self._stop_stage_heartbeat(finance_heartbeat)
                                self.heartbeat.status.pop("current_stage", None)
                                self.heartbeat.status.pop("stage_heartbeat_at", None)
                                self.heartbeat.beat(reason="stage:finance_preflight_complete")
                    except Exception as e:
                        self._log_error("finance_preflight", str(e))

                diagnosis = self.self_healing.diagnose(self.base_dir)
                health = diagnosis["health_score"]
                print(f"健康度: {health}/100 | 问题: {diagnosis['issue_count']}个")

                if diagnosis["issue_count"] > 0 and health < 80:
                    print(f"检测到问题，尝试自我修复...")
                    heal_result = self.self_healing.heal(self.base_dir)
                    print(f"  修复: {heal_result['fixed']}个成功, {heal_result['failed']}个失败")
                    if heal_result["fixed"] > 0:
                        self.heartbeat.beat(reason="recovery")

                if self.shutdown_event.is_set():
                    stop_reason = self.shutdown_reason or "shutdown_requested"
                    break

                print()
                stage_started = self._start_cycle_stage("model_health")
                if dry_run and isinstance(self.miner_pool, MinerPool):
                    # A dry-run is a decision preview.  Provider health calls
                    # are external work and must not be triggered merely to
                    # inspect what the next cycle would do.
                    print("神隐每日健康调用: DRY-RUN 模式，不执行")
                else:
                    try:
                        health_result = self._run_shenwen_daily_health()
                        if health_result.get("executed"):
                            summary = self._sync_continue_gate_from_daily_health(health_result)
                            print("神隐每日健康调用: %s/%s 成功" % (summary["successful"], summary["total"]))
                    except Exception as e:
                        self._log_error("shenwen_daily_health", str(e))
                self._complete_cycle_stage("model_health", stage_started)

                # A failed provider health probe is a protocol failure, not a
                # reason to carry on into model-backed work. Re-evaluate the
                # boundary immediately after the probe and hand off.
                if self.state.get("continue_gate_provider_degraded") is True:
                    boundary = self._check_continue_gate()
                    think = self._check_cognitive_think(str(boundary.get("status") or ""))
                    if boundary.get("status") != "CONTINUE":
                        self.heartbeat.beat(reason="provider_degraded_retry")
                        print("provider 健康探针降级；保留 daemon 常驻并等待下一轮")
                        self.shutdown_event.wait(max(1, interval_seconds))
                        continue
                    if think.get("status") == "LOOP_BLOCKED":
                        print("COGNITIVE_THINK_LOOP_BLOCKED: skip model-backed run_once")
                        continue

                try:
                    result = self.run_once(
                        force=force,
                        dry_run=dry_run,
                        _preserve_cycle_progress=True,
                    )
                    self._refresh_shenwen_daily_cost()
                    if self.provider_usage_reconciliation_enabled:
                        billing_result = self._refresh_provider_usage_billing()
                        if billing_result.get("status") == "REFRESHED":
                            print("神隐账单对账: 已刷新（只读、脱敏、仅聚合范围）")
                        elif billing_result.get("status") == "MALFORMED_SOURCE":
                            print("神隐账单对账: 导出文件不兼容，已隔离，不影响运行")
                    self._save_state()
                    tasks_done = result.get("auto_result", {}).get("tasks_executed", 0)
                    total_tasks_executed += tasks_done
                    if tasks_done == 0:
                        # No second scheduler or writer; run after the existing
                        # work cycle, only with an explicitly opted-in gate.
                        cold_compile = self._refresh_knowledge_index_if_idle(dry_run=dry_run)
                        self.state.setdefault("cycle_progress", {})["knowledge_idle_compile"] = cold_compile
                        if cold_compile.get("status") in {"COMPILED", "COMPILED_WITH_UNRESOLVED_FANOUT", "COLD_COMPILE_FAILED"}:
                            self._save_state()
                    print(f"本轮执行任务: {tasks_done} | 累计: {total_tasks_executed}")
                    if self._backup_due():
                        stage_started = self._start_cycle_stage("backup")
                        backup_result = self.run_periodic_backup()
                        print(f"运行时备份完成: {backup_result['path']}")
                        self._complete_cycle_stage("backup", stage_started)
                except Exception as e:
                    print(f"本轮执行出错: {e}")
                    traceback.print_exc()
                    self._log_error(f"daemon_iteration_{iteration}", str(e))
                    stop_reason = f"fatal_error: {e}"
                    break

                print()
                print(f"存活时长: {self.heartbeat.get_uptime_string()}")
                print(f"下一轮: {interval_seconds}秒后")
                print()

                if self.shutdown_event.wait(interval_seconds):
                    stop_reason = self.shutdown_reason or "shutdown_requested"
                    break

        except KeyboardInterrupt:
            self.request_shutdown("keyboard_interrupt")
            stop_reason = self.shutdown_reason

        except Exception as e:
            print(f"守护模式异常退出: {e}")
            traceback.print_exc()
            stop_reason = f"fatal_error: {e}"

        finally:
            stop_reason = stop_reason or self.shutdown_reason or "shutdown_requested"
            try:
                self._checkpoint_shutdown(stop_reason)
                self._record_continuity("daemon_shutdown")
            finally:
                self._release_lifecycle_lock()
                self._release_daemon_lock()
                self._release_workspace_write_lock()
                self._restore_shutdown_handlers(handlers)

        final_status = self.heartbeat.get_status()
        healing_stats = self.self_healing.get_healing_stats()
        try:
            final_health = self.self_healing.diagnose(self.base_dir)["health_score"]
        except Exception:
            final_health = None

        print()
        print("=" * 60)
        print("守护模式结束")
        print("=" * 60)
        print(f"  运行轮数: {iteration - 1}")
        print(f"  执行任务: {total_tasks_executed}")
        print(f"  存活时长: {self.heartbeat.get_uptime_string()}")
        print(f"  修复事件: {healing_stats['total_healing_events']}次")
        print(f"  修复成功率: {healing_stats['success_rate']*100:.1f}%")
        print(f"  结束原因: {stop_reason}")
        print()

        return {
            "iterations": iteration - 1,
            "total_tasks_executed": total_tasks_executed,
            "uptime": final_status.get("current_uptime_seconds", 0),
            "stop_reason": stop_reason,
            "healing_stats": healing_stats,
            "final_health": final_health,
        }

    def _delivery_instruction_dir(self):
        """The reduced instruction directory, or None when it is not usable.

        The delivery stage runs with the repository root as its working
        directory, which is exactly where the PRIVATE runtime manual sits. The
        reduced artifact lives outside that tree, so the call cannot simply keep
        pointing at the production workspace and expect compliant instructions:
        the gate is right to refuse, and refusing is what it does.

        Returning None means "do not run the delivery worker at all". A missing
        or unreadable reduction must not degrade into calling the model with the
        private manual still in scope.
        """
        candidate = Path(self.base_dir) / "model_instructions"
        artifact = candidate / "AGENTS.md"
        if not artifact.is_file():
            self._log_error("delivery_instruction_missing", str(artifact))
            return None
        try:
            import shutil
            import tempfile

            from core.instruction_boundary import evaluate_instruction_set
            from core.opencode_worker import OpenCodeWorker

            # Probe exactly what the model will see. The reduced file cannot be
            # judged where it lives: model_instructions/ sits inside the
            # repository, so OpenCode would also load the private manual from
            # the ancestor chain and the gate would refuse for a reason that
            # has nothing to do with the reduction. The staging directory is
            # outside the repository, so the probe copies it there first.
            probe_dir = Path(tempfile.mkdtemp(prefix="ace_instruction_probe_"))
            try:
                shutil.copy2(artifact, probe_dir / "AGENTS.md")
                sources, _complete = OpenCodeWorker._instruction_sources(
                    probe_dir.resolve(),
                )
                verdict = evaluate_instruction_set(
                    sources, root=str(self.base_dir),
                )
            finally:
                shutil.rmtree(probe_dir, ignore_errors=True)
        except Exception as exc:
            self._log_error("delivery_instruction_probe", str(exc))
            return None
        if verdict["instruction_gate"] != "ALLOWED" or not verdict.get("instruction_gate_allowed"):
            self._log_error(
                "delivery_instruction_blocked",
                ";".join(verdict.get("instruction_gate_blocked", [])) or "unknown",
            )
            return None
        return candidate

    def _delivery_worker_runner(self):
        """Build a bounded delivery worker, or None when none can run.

        Fail closed on purpose. OpenCodeWorker resolves the CLI by absolute
        default (C:\\Users\\Administrator\\.local\\bin\\opencode.exe, verified
        opencode v2.0.6) and only then falls back to OPENCODE_EXECUTABLE -- so
        absence from PATH is not absence of a worker. When the worker genuinely
        cannot be built or found, the executor reports NO_WORKER_AVAILABLE and
        the task stays honestly undelivered instead of receiving a fabricated
        receipt.

        The CLI is invoked in a staging workspace carrying the reduced
        instruction file, not in the repository root. OpenCode reads AGENTS.md
        from its working directory upwards, so keeping the repository root here
        would load the private runtime manual and the egress gate would refuse
        the call. The staging directory is created per attempt and the produced
        artifact is copied back to the declared path in the repository, because
        that path is what delivery verification and the task receipt refer to.
        """
        cached = getattr(self, "_delivery_runner_cache", None)
        if cached is not None:
            return cached if cached != "unavailable" else None
        runner = None
        try:
            from core.opencode_worker import OpenCodeWorker

            worker = OpenCodeWorker()
            self._ensure_worker_router(worker)
            instruction_dir = self._delivery_instruction_dir()
            if Path(worker.executable).exists() and instruction_dir is not None:
                def runner(**kwargs):  # noqa: F811 - closed over worker on purpose
                    return self._deliver_with_reduced_instructions(
                        worker, instruction_dir, **kwargs
                    )
        except Exception as exc:
            self._log_error("delivery_worker_init", str(exc))
            runner = None
        self._delivery_runner_cache = runner if runner is not None else "unavailable"
        return runner

    def _deliver_with_reduced_instructions(self, worker, instruction_dir, **kwargs):
        """Run one delivery in a staging workspace, then place the artifact.

        The model must not run with the repository root as its working
        directory, because that is where the private runtime manual lives and the
        egress gate would refuse the call. So each attempt gets a fresh staging
        directory containing only the reduced instruction file, the model writes
        there, and the declared path is copied back into the repository for
        verification.

        Copy-back is deliberately narrow: only the declared ``required_path``,
        resolved against the repository root and refused if it escapes. The
        staging directory is removed afterwards either way, so a model that
        writes elsewhere leaves nothing behind and cannot influence the next
        attempt.
        """
        import posixpath
        import shutil
        import tempfile

        from pathlib import PureWindowsPath

        from core.delivery_execution import resolve_delivery_path, worker_verdict

        repo = Path(self.base_dir)
        required_path = str(kwargs.get("required_path", "") or "").replace("\\", "/")
        target = resolve_delivery_path(repo, required_path) if required_path else None
        relative = posixpath.normpath(required_path)
        reserved = {"agents.md", "opencode.json"}

        def refused(reason, report=None, **placement):
            # The record belongs to the real placement caller, not to the
            # model. Refusals must never be turned into deliveries by the
            # presence of a staged file.
            return {**(report or {}), "success": False, "error": reason,
                    "delivery_staging": {"artifact_placed": False,
                        "required_path": required_path, "reason": reason, **placement}}

        if target is None or Path(required_path).is_absolute() or PureWindowsPath(required_path).drive:
            return refused("delivery_path_escapes_workspace")
        if relative.casefold() in reserved or target.relative_to(repo.resolve()).as_posix().casefold() in reserved:
            return refused("delivery_target_reserved_for_staging")
        # Reject aliases to another existing target, rather than granting a
        # worker a larger scope via a symlink inside the repository.
        if target != repo.resolve() / relative:
            return refused("delivery_artifact_scope_denied")

        staging = Path(tempfile.mkdtemp(prefix="ace_delivery_stage_"))
        try:
            shutil.copy2(
                instruction_dir / "AGENTS.md", staging / "AGENTS.md",
            )
            # The model is being asked to document this repository, so it has to
            # be able to read the repository. Staging the instructions in a
            # scratch directory took that away: a probe that ran without them
            # spent its whole budget globbing an empty room and never wrote a
            # line. The permission is scoped to this one path -- read allowed,
            # edit denied -- because the model writes into the staging directory
            # and nowhere else.
            repo_pattern = str(repo).replace("\\", "/").rstrip("/") + "/*"
            (staging / "opencode.json").write_text(
                json.dumps({
                    "$schema": "https://opencode.ai/config.json",
                    "permissions": [
                        {"action": "external_directory",
                         "resource": repo_pattern, "effect": "allow"},
                        {"action": "read",
                         "resource": repo_pattern, "effect": "allow"},
                        {"action": "edit",
                         "resource": repo_pattern, "effect": "deny"},
                    ],
                }, indent=2),
                encoding="utf-8",
            )
            receipt = self.worker_router.run(
                "structured_readonly", worker,
                verify=lambda item: item.get("success") is True and bool(item.get("raw_output")),
                task=(
                    f"Produce the deliverable at {required_path}. "
                    f"Task: {kwargs.get('title', '')}. "
                    f"Hypothesis: {kwargs.get('hypothesis', '')}. "
                    f"The code you are documenting is readable at {repo}; "
                    f"read it before writing. Write the deliverable into "
                    f"your own working directory."
                    + self._reuse_hint_for(kwargs.get("task_id", ""), str(staging))
                ),
                workspace=str(staging),
                expected_result=required_path,
                verification_method="file_exists_nonempty",
            )
            # A refused/failed attempt may still have left a file (or merely
            # encountered a host-created input). It has no copy-back authority.
            if not worker_verdict(receipt)["ok"]:
                return refused(receipt.get("error") or "delivery_worker_not_accepted", receipt,
                               staged_workspace=str(staging))
            produced = resolve_delivery_path(staging, required_path)
            if produced is None or produced != staging.resolve() / relative:
                return refused("delivery_artifact_scope_denied", receipt, staged_workspace=str(staging))
            if not produced.is_file():
                return refused("delivery_staged_artifact_missing", receipt, staged_workspace=str(staging))
            # A long-running worker cannot enlarge the destination scope by
            # changing a path during the call. This is a boundary recheck,
            # not a claim of OS-level isolation or a full concurrency lock.
            if resolve_delivery_path(repo, required_path) != target:
                return refused("delivery_target_changed_during_execution", receipt, staged_workspace=str(staging))
            target.parent.mkdir(parents=True, exist_ok=True)
            if resolve_delivery_path(repo, required_path) != target:
                return refused("delivery_target_changed_during_execution", receipt, staged_workspace=str(staging))
            shutil.copy2(produced, target)
            receipt["delivery_staging"] = {
                "staged_workspace": str(staging),
                "artifact_placed": True,
                "placed_path": str(target),
                "required_path": required_path,
                "instruction_source": str(instruction_dir / "AGENTS.md"),
                "instruction_sha256": receipt.get("instruction_context_sha256", ""),
            }
            return receipt
        finally:
            shutil.rmtree(staging, ignore_errors=True)

    def _ensure_worker_router(self, worker) -> None:
        """Register the CLI's models as capability workers, once.

        _delivery_worker_runner calls self.worker_router, but nothing ever
        assigned that attribute: every CLI delivery raised AttributeError and
        delivery_execution honestly recorded WORKER_FAILED. The registry is
        built from the worker's own model table, so a model added upstream
        becomes routable without editing this file.
        """
        existing = getattr(self, "worker_router", None)
        if existing is not None:
            return
        try:
            from core.worker_router import WorkerCapability, WorkerRouter

            router = WorkerRouter()
            for rank, (name, model) in enumerate(worker.models().items()):
                router.register(WorkerCapability(
                    worker_id=f"opencode_cli:{name}",
                    runtime="opencode-cli",
                    capabilities=frozenset({"structured_readonly", "document"}),
                    metadata={"model": model, "fallback_rank": str(rank)},
                ))
            self.worker_router = router
        except Exception as exc:
            self._log_error("worker_router_init", str(exc))
            self.worker_router = None

    def _reuse_hint_for(self, task_id: str, workspace: str) -> str:
        """Carry already-attached archived knowledge into the work itself.

        Evidence that never reaches the prompt is decoration: the artifact would
        be produced exactly as before and the reference count would rise for
        nothing. Only ``knowledge_join:`` items travel, only when the artifact
        they name really exists inside the workspace, and the worker is told to
        write the source id it used into the deliverable - which is what later
        lets a report trace the artifact back to the archived task instead of
        asserting it.
        """
        task = self.task_pool.load_task(task_id) if (self.task_pool and task_id) else None
        if task is None:
            return ""
        root = Path(workspace) if workspace else None
        items: list[str] = []
        for entry in (task.evidence or []):
            if not isinstance(entry, dict):
                continue
            source = str(entry.get("source") or "")
            if not source.startswith("knowledge_join:"):
                continue
            artifact = str(entry.get("artifact") or "").strip()
            if not artifact or root is None:
                continue
            if not (root / artifact).is_file():
                continue
            items.append(
                f"- {source} (archived task {entry.get('archived_task')}, "
                f"artifact {artifact}, matched by {entry.get('identity_key')})"
            )
        if not items:
            return ""
        return (
            " Prior archived knowledge you must actually use:\n"
            + "\n".join(items)
            + "\nUse what applies and write the matching knowledge_join source id"
              " into the deliverable so its origin can be traced. If none of it"
              " applies, say so explicitly instead of citing it."
        )
    def _begin_knowledge_reuse_day(self, day: Optional[str] = None) -> str:
        """Reset per-day KnowledgeReuse state before planning or budget checks."""
        day = day or datetime.now().strftime("%Y-%m-%d")
        if self._knowledge_reuse_day != day:
            self._knowledge_reuse_day = day
            self._knowledge_reuse_entries = []
            self._knowledge_reuse_attached = 0
            self._knowledge_reuse_contributions = []
        return day

    def _record_reuse_contributions(self, task: Task, verification: Dict[str, Any]) -> None:
        """Ask the delivered file whether it really used the reused knowledge.

        Attaching is a claim; the artifact citing the ``knowledge_join:`` id is
        the receipt. Only ids the task actually carries can be credited, so a
        report can never book an influence that nobody can point at.
        """
        gate = getattr(self, "knowledge_reuse", None)
        if gate is None or not gate.enabled:
            return
        self._begin_knowledge_reuse_day()
        required_path = str(verification.get("required_path") or "")
        try:
            contributions = artifact_contributions(task, required_path, self.base_dir)
        except Exception as exc:
            self._log_error("knowledge_reuse_contribution", str(exc),
                            getattr(task, "task_id", ""))
            return
        for item in contributions:
            if item not in self._knowledge_reuse_contributions:
                self._knowledge_reuse_contributions.append(item)
    def _refresh_knowledge_index_if_idle(self, *, dry_run: bool) -> Dict[str, Any]:
        """Optional cold work within the existing daemon cycle and write lock."""
        gate = getattr(self, "knowledge_reuse", None)
        if dry_run or gate is None or not gate.enabled or gate.settings.get("idle_compile_enabled") is not True:
            return {"status": "DISABLED"}
        lock = self.workspace_write_lock
        if not lock.token or lock._read_owner().get("token") != lock.token:
            return {"status": "WRITE_LOCK_REQUIRED"}
        if self.shutdown_event.is_set() or self.task_pool is None:
            return {"status": "NOT_IDLE"}
        expected = (self.base_dir / "09_KNOWLEDGE" / "join_index.v1.json").resolve()
        if gate.index_path().resolve() != expected:
            return {"status": "CUSTOM_INDEX_REQUIRES_OPERATOR"}
        from core.knowledge_reuse import knowledge_source_revision
        revision = knowledge_source_revision(expected.parent / "index.json")
        if revision is None:
            return {"status": "SOURCE_INDEX_MISSING"}
        now = time.monotonic()
        previous = getattr(self, "_knowledge_compile_attempt", None)
        # One attempt per changed source may occur early, but only in the
        # existing idle stage. Same-revision failures respect the cooldown;
        # no new task, timer, or polling loop is introduced.
        changed = revision != getattr(self, "_knowledge_compile_source_revision", None)
        if previous is not None and now - previous < 1800 and not changed:
            return {"status": "COOLDOWN"}
        stats = self.task_pool.get_stats()
        if any(type(stats.get(key)) is not int or stats[key] != 0
               for key in ("executable", "in_flight")):
            return {"status": "NOT_IDLE"}
        self._knowledge_compile_attempt = now
        self._knowledge_compile_source_revision = revision
        try:
            from ops.build_knowledge_join_index import rebuild_workspace
            payload = rebuild_workspace(self.base_dir)
            _, status = gate.load_index()  # warm the changed signature outside task work
            from core.knowledge_reuse import HOT_CANDIDATE_LIMIT
            overflow = sum(len(ids) > HOT_CANDIDATE_LIMIT for ids in payload["identity_postings"].values())
            compiled_status = "COMPILED_WITH_UNRESOLVED_FANOUT" if overflow else "COMPILED"
            return {"status": compiled_status if status == "OK" else status,
                    "postings": len(payload["identity_postings"]),
                    "source_revision_changed": changed,
                    "overflow_buckets": overflow,
                    "compacted_memberships": sum(payload["identity_compacted_counts"].values())}
        except (OSError, ValueError, TypeError) as exc:
            self._log_error("knowledge_idle_compile", str(exc))
            return {"status": "COLD_COMPILE_FAILED", "reason": type(exc).__name__}

    def _run_knowledge_reuse_stage(self, task: Task, result: Dict[str, Any]) -> Dict[str, Any]:
        """Tell an in-flight task what the archive already knows — or find out
        that we cannot, without touching the task.

        Dry-run is the default and the only mode that is allowed to be reached
        first: it computes a plan, records it, and writes nothing to the pool.
        Attaching evidence requires the switch on, the mode above dry-run, and
        a matching canary task, so a forgotten config cannot leak history into
        real work.
        """
        gate = getattr(self, "knowledge_reuse", None)
        task_id = getattr(task, "task_id", "")
        self._begin_knowledge_reuse_day()
        if gate is None:
            return {"status": "GATE_UNAVAILABLE", "task": task_id}
        try:
            plan = gate.plan(task)
        except Exception as e:
            self._log_error("knowledge_reuse_plan", str(e), task_id)
            return {"status": "PLAN_FAILED", "task": task_id, "error": str(e)}

        from core.knowledge_reuse import incomplete_archive_coverage
        attach: Dict[str, Any] = {"attached": 0, "reason": "DRY_RUN"}
        budget = int(gate.settings.get("budget_evidence_per_day") or 20)
        remaining = max(0, budget - self._knowledge_reuse_attached)
        effective_plan = plan
        if len(plan.get("selected", [])) > remaining:
            effective_plan = {**plan, "selected": plan["selected"][:remaining],
                              "reason": "DAILY_EVIDENCE_BUDGET"}
        coverage = incomplete_archive_coverage(effective_plan)
        if (effective_plan.get("selected") or coverage) and gate.may_write(task_id):
            try:
                attach = gate.attach(task, effective_plan)
                if effective_plan is not plan and not effective_plan["selected"] and not attach.get("reason"):
                    attach["reason"] = "DAILY_BUDGET_EXHAUSTED"
            except Exception as e:
                self._log_error("knowledge_reuse_attach", str(e), task_id)
                attach = {"attached": 0, "reason": f"ATTACH_FAILED:{type(e).__name__}"}
        self._knowledge_reuse_attached += int(attach.get("attached") or 0)

        entry = {
            "task": task_id,
            "status": "PLANNED",
            "mode": plan.get("mode"),
            "enabled": plan.get("enabled"),
            "reason": plan.get("reason"),
            "index_status": plan.get("index_status"),
            "selection_mode": plan.get("selection_mode"),
            "indexed_candidates": plan.get("indexed_candidates"),
            "cold_compacted_memberships": plan.get("cold_compacted_memberships"),
            "pointer_bytes": plan.get("pointer_bytes"),
            "pointer_budget_bytes": plan.get("pointer_budget_bytes"),
            "fusion_groups": plan.get("fusion_groups", []),
            "archive_coverage": coverage,
            "archive_coverage_persisted": bool(attach.get("archive_coverage")),
            "elapsed_s": plan.get("elapsed_s"),
            "identity_keys": plan.get("identity_keys", {}),
            "selected": plan.get("selected", []),
            "expected_writes": plan.get("expected_writes", {}),
            "attached": int(attach.get("attached") or 0),
            "attach_reason": attach.get("reason"),
            "skipped": plan.get("skipped", []),
        }
        self._knowledge_reuse_entries.append(entry)
        result.setdefault("knowledge_reuse", []).append(entry)
        return entry
    def _write_knowledge_reuse_report(self, lifecycle_result: Dict[str, Any]) -> Optional[Path]:
        """One file per day, rewritten in place, so a rerun is byte-identical.

        The report keeps 'cited' and 'changed' apart on purpose: a rising
        reference count is not evidence that old knowledge improved anything.
        """
        gate = getattr(self, "knowledge_reuse", None)
        if gate is None:
            return None
        day = self._begin_knowledge_reuse_day()
        skip_reason = None if gate.enabled else "DISABLED"
        try:
            report = build_daily_report(day, gate.mode,
                                        self._knowledge_reuse_entries, skip_reason,
                                        contributions=self._knowledge_reuse_contributions)
            path = write_report(self.base_dir, report,
                                gate.settings.get("report_dir"))
        except Exception as e:
            self._log_error("knowledge_reuse_report", str(e))
            return None
        if self._knowledge_reuse_entries:
            canary_entry = next((
                entry for entry in self._knowledge_reuse_entries
                if entry.get("task") == gate.settings.get("canary_task")
            ), None)
            if canary_entry is not None:
                gate.record_canary_success(canary_entry["task"], report, _trusted=True)
        self.state.setdefault("cycle_progress", {})["knowledge_reuse"] = {
            "mode": gate.mode,
            "enabled": gate.enabled,
            "verdict": report["verdict"],
            "entries": len(self._knowledge_reuse_entries),
            "evidence_selected": report["cited"]["evidence_selected"],
            "evidence_attached": report["cited"]["evidence_attached"],
            "duplicates_avoided": report["changed"]["duplicates_avoided"],
            "artifact_contributions": len(report["changed"]["artifact_contributions"]),
            "report": str(path),
        }
        return path
    def _run_declared_deliveries(self, result: Dict[str, Any]) -> None:
        """Execute and verify the physical deliverables that tasks promised.

        Before this stage existed a task could promise a file, spend five
        rounds in research/rework, and be blocked with an evidence-duplication
        reason while the artifact was never created and never checked. The
        declared success_metric is now decided once, against the filesystem,
        and the receipt is stored on the task.
        """
        summary = {"review_seen": 0, "checked": 0, "delivered": 0, "not_produced": 0, "external_receipt": 0,
                   "deferred": 0}
        result["delivery_execution"] = summary
        if not self.task_pool:
            return
        try:
            from core.delivery_execution import DeliveryExecutor, declares_delivery, verify_delivery

            executor = DeliveryExecutor(self.base_dir, worker_runner=self._delivery_worker_runner())
            # Only a worker-invoking check costs model time. Without a worker the
            # stage is a pure disk read, so there is nothing worth deferring.
            budget = 1
            worker_attempts = 0
            for task in self.task_pool.list_tasks(status="review", limit=5):
                summary["review_seen"] += 1
                if not declares_delivery(task):
                    continue
                last_transition = next((row for row in reversed(task.audit_log)
                                        if isinstance(row, dict) and row.get("event") == "transition"), {})
                recovering = (last_transition.get("actor") == "delivery_recovery"
                              and last_transition.get("to") == "review")
                if recovering:
                    # This has no worker cost and must not be deferred because
                    # an ordinary delivery already used the worker budget.
                    try:
                        verification = verify_delivery(task, self.base_dir, max_bytes=256 * 1024)
                    except (OSError, RuntimeError, ValueError):
                        verification = {"satisfied": False, "reason": "delivery_recheck_unavailable"}
                    outcome = {"status": "ALREADY_DELIVERED" if verification.get("satisfied") is True
                               else "NO_WORKER_AVAILABLE", "verification": verification}
                else:
                    # Even after spending the one actual worker attempt, a
                    # read-only verification can finish or refuse a task. Only
                    # missing artifacts needing a worker are deferred.
                    remaining = max(0, budget - worker_attempts) if executor.has_worker else 1
                    outcome = executor.execute(task, max_attempts=remaining)
                    if outcome["status"] == "ATTEMPT_BUDGET_EXHAUSTED":
                        summary["deferred"] += 1
                        continue
                    worker_attempts += len(outcome.get("attempts", []))
                    verification = outcome.get("verification") or {}
                delivery = dict(task.outputs.get("delivery") or {})
                delivery["execution"] = outcome
                delivery["verification"] = verification
                task.outputs["delivery"] = delivery
                # Everything below must happen BEFORE the persist: the validator
                # re-reads the task from disk, so evidence or notes recorded
                # after update_task would never enter the evidence signature.
                if verification.get("satisfied") is True:
                    self._record_delivery_evidence(task, verification)
                    self._record_reuse_contributions(task, verification)
                # Best effort only. The receipt is the evidence; a note is
                # decoration, and a raising annotation must never be allowed to
                # abort update_task and lose a verified delivery off the record.
                try:
                    task.add_research_note(
                        (f"交付已验证: {verification.get('required_path')} ({verification.get('size_bytes')} bytes)"
                         if verification.get("satisfied") is True
                         else f"交付未验证: {verification.get('reason')}; {outcome.get('status')}"),
                        researcher="delivery_executor",
                    )
                except Exception as exc:
                    self._log_error("delivery_note_skipped", str(exc))
                self.task_pool.update_task(task)
                summary["checked"] += 1
                if verification.get("satisfied") is True:
                    summary["delivered"] += 1
                    continue
                if verification.get("satisfied") is None:
                    summary["external_receipt"] += 1
                    continue
                # The promised artifact is still absent. Stop the self-debate
                # loop and name the real reason instead of repeating evidence
                # objections until the duplicate-evidence ceiling fires.
                summary["not_produced"] += 1
                required_path = verification.get("required_path") or delivery.get("required_path")
                self.task_pool.block_task(
                    task.task_id,
                    reason=f"delivery_not_produced:{required_path}",
                    actor="delivery_executor",
                    block_type="external_condition_blocked",
                )
        except Exception as e:
            self._log_error("delivery_execution", str(e))
            result["delivery_execution"] = {**summary, "status": "ERROR", "error": str(e)}
    def _record_delivery_evidence(self, task, verification: Dict[str, Any]) -> None:
        """Fold a verified artifact into the task evidence set.

        Keyed on the content hash so the entry is idempotent: re-verifying an
        unchanged file adds nothing, while a real edit produces a new signature
        and lets the validator converge instead of looping.
        """
        content = "verified_artifact:{path}:{sha}".format(
            path=verification.get("required_path") or "",
            sha=verification.get("content_sha256") or "",
        )
        entry = {"source": "delivery_verification", "content": content}
        if entry in (task.evidence or []):
            return
        task.evidence = list(task.evidence or []) + [entry]
    def _run_intent_pool_if_due(
        self,
        queue_path: Optional[Path] = None,
        state_path: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """Let the external intent pool choose one will for today, on the
        existing evening shift.

        This is not a second scheduler. It reuses the same 18:30 dedicated shift
        as the free-zone turns and fires at most once a day, guarded by a date
        key in daemon_state. The grain barn still decides: when nothing is worth
        executing, or external work is already at capacity, this returns
        HEALTHY_IDLE / NO_VALID_INTENT and injects nothing.
        """
        now = datetime.now()
        if (now.hour, now.minute) < (18, 30):
            return {"status": "WAITING_FOR_DEDICATED_SHIFT"}
        day = now.strftime("%Y-%m-%d")
        if self.state.get("intent_pool_date") == day:
            return {"status": "ALREADY_RUN_TODAY"}
        if not self.task_pool:
            return {"status": "TASK_POOL_UNAVAILABLE"}
        try:
            from ops import daily_intent_scheduler as intent_pool

            capacity = int(self.config.get("runtime", {}).get("intent_pool_capacity", 3))
            queue = intent_pool.load_queue(queue_path)
            state = intent_pool.load_state(state_path)
            if not queue:
                return {"status": "NO_VALID_INTENT", "reason": "intent_queue_empty"}
            report = intent_pool.assess(self.task_pool, queue, capacity, state)
            decision = intent_pool.decide(report)
            summary: Dict[str, Any] = {
                "status": decision["outcome"],
                "reason": decision["reason"],
                "external_in_flight": report["in_flight"],
                "capacity": capacity,
                "evaluated_at": report["evaluated_at"],
            }
            # Record what was observed BEFORE injecting. assess() read the pool
            # before the injection existed, so persisting these afterwards wrote
            # a "candidate" entry on top of the "injected" one and made the
            # recorded state trail the truth.
            intent_pool.record_observations(state, report)
            if decision["outcome"] == "INJECT":
                chosen = next(
                    item["intent"]
                    for item in report["eligible"]
                    if str(item["intent"]["intent_id"]) == decision["intent_id"]
                )
                injection = intent_pool.inject_selected(chosen, self.task_pool, state)
                summary["intent_id"] = decision["intent_id"]
                summary["injection"] = injection
                # Report what actually happened, not what was decided. INJECT is
                # the intent to act; INJECTED / REFUSED_ALREADY_INJECTED is the
                # outcome, and only the latter means a task exists.
                summary["status"] = injection["outcome"]
            # Always persist, even on a no-op turn, so the pool's own history
            # keeps up with the live TaskPool.
            intent_pool.save_state(state, state_path)
            self.state["intent_pool_date"] = day
            self.state["intent_pool_last"] = summary
            self._save_state()
            return summary
        except Exception as e:
            self._log_error("intent_pool", str(e))
            return {"status": "ERROR", "error": str(e)}
    def run_once(
        self,
        force: bool = False,
        dry_run: bool = False,
        _preserve_cycle_progress: bool = False,
    ) -> Dict[str, Any]:
        self._closed_loop_dry_run = dry_run
        boundary = self._check_continue_gate()
        think = self._check_cognitive_think(str(boundary.get("status") or ""))
        if boundary.get("status") != "CONTINUE":
            return {
                "executed": False,
                "stop_reason": "CONTINUE_GATE_CLOSED",
                "continue_gate": boundary,
                "cognitive_think": think,
            }
        if think.get("status") == "LOOP_BLOCKED":
            local_work = self._run_local_only_work(limit=2)
            return {
                "executed": False,
                "stop_reason": "COGNITIVE_THINK_LOOP_BLOCKED",
                "continue_gate": boundary,
                "cognitive_think": think,
                "local_only_work": local_work,
            }
        if not _preserve_cycle_progress:
            self._begin_cycle_progress()
        production_policy = self._task_production_policy()
        allowed_priorities = (
            None if production_policy["low_value_production"] else {"critical", "high"}
        )
        print("=" * 60)
        print(f"ACE 自动考古主循环 v2 — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        print()

        status = self.get_status()
        print("【当前状态】")
        print(f"  词库概念: {status['lexicon']['concepts']} 个")
        print(f"  词库分类: {status['lexicon']['categories']} 个")
        print(f"  记忆索引: {status['memory_index']['total']} 条")
        print(f"  上次运行: {status['last_run'] or '首次运行'}")
        if status.get("eco_parser"):
            eco = status["eco_parser"]
            print(f"  eco_layer: 已加载")
            for layer, stats in eco.get("layers", {}).items():
                print(f"    - {stats['name']}: {stats['count']} 条")
        if status.get("slice_clusterer"):
            sc = status["slice_clusterer"]
            print(f"  Ω切片: {sc['total_slices']} 个")
        if status.get("export_sync"):
            es = status["export_sync"]
            print(f"  mine-seed: 已连接 → {es['target_dir']}")
        if status.get("task_pool"):
            tp = status["task_pool"]
            print(f"  任务池: {tp.get('total', 0)} 个任务")
            bs = tp.get("by_status", {})
            if bs:
                print(f"    pending={bs.get('pending',0)} active={bs.get('active',0)} blocked={bs.get('blocked',0)} review={bs.get('review',0)} approved={bs.get('approved',0)} archived={bs.get('archived',0)}")
        if status.get("knowledge"):
            kp = status["knowledge"]
            print(f"  经验库: {kp.get('total', 0)} 条")
            kb = kp.get("by_type", {})
            if kb:
                ax = kb.get("axiom", 0)
                cn = kb.get("constraint", 0)
                pt = kb.get("pattern", 0)
                ls = kb.get("lesson", 0)
                print(f"    axiom={ax} constraint={cn} pattern={pt} lesson={ls}")
        if status.get("fragment_index"):
            fi = status["fragment_index"]
            print(f"  碎片索引: {fi.get('total', 0)} 个文件")
            bs = fi.get("by_status", {})
            if bs:
                parts = [f"{k}={v}" for k, v in sorted(bs.items())]
                print(f"    {' '.join(parts)}")
        if status.get("local_archaeologist"):
            la = status["local_archaeologist"]
            print(f"  本地考古: 已吸收{la.get('absorbed_files_count', 0)}文件, 已知结构{la.get('known_structures_count', 0)}个")
        if status.get("web_scout"):
            ws = status["web_scout"]
            print(f"  外网学习: 今日{ws.get('today_sources_count', 0)}源, 累计发现{ws.get('total_findings', 0)}个")
        if status.get("skills"):
            sk = status["skills"]
            print(f"  技能库: {sk.get('total_skills', 0)}个技能, 类型分布: {json.dumps(sk.get('by_type', {}), ensure_ascii=False)}")
        print()

        # === 第零步：技能注册（每日扫描技能目录，更新清单） ===
        stage_started = self._start_cycle_stage("skill_registration")
        if self.skill_generator and not dry_run:
            print("【技能注册中...】")
            try:
                archived_tasks = (
                    self.task_pool.list_tasks(status="archived", limit=100)
                    if self.task_pool
                    else []
                )
                skill_result = self.skill_generator.analyze_archived_tasks(archived_tasks)
                print(f"  分析归档任务: {skill_result['tasks_analyzed']}个")
                print(f"  发现模式: {skill_result['patterns_found']}种")
                print(f"  新生成技能: {len(skill_result['new_skills'])}个")
                if skill_result['new_skills']:
                    print(f"  新技能: {', '.join(skill_result['new_skills'])}")
            except Exception as e:
                self._log_error("skill_registration", str(e))
                print(f"  [错误] {e}")
            print()
        self._complete_cycle_stage("skill_registration", stage_started)

        # === 第一步：本地考古（优先，检查家里抽屉） ===
        stage_started = self._start_cycle_stage("local_archaeology")
        local_arch_result = None
        if self.local_archaeologist and not dry_run:
            print("【本地考古中...】")
            try:
                local_arch_result = self.local_archaeologist.scan(
                    allowed_priorities=allowed_priorities,
                )
                status_l = local_arch_result.get("status", "unknown")
                if status_l == "found_new_structures":
                    print(f"  扫描文件: {local_arch_result['files_scanned']} 个")
                    print(f"  发现新结构: {local_arch_result['new_structures_count']} 个")
                    if local_arch_result.get("new_structures"):
                        print(f"  前5个: {', '.join(local_arch_result['new_structures'][:5])}")
                    print(f"  创建任务: {local_arch_result['tasks_created']} 个")
                elif status_l == "all_absorbed":
                    print(f"  全部已吸收，无新增")
                elif status_l == "no_new_structures":
                    print(f"  扫描了 {local_arch_result['files_scanned']} 个文件，未发现未吸收结构")
                else:
                    print(f"  状态: {status_l}")
            except Exception as e:
                self._log_error("local_archaeologist", str(e))
                print(f"  [错误] {e}")
            print()
        elif dry_run:
            print("【本地考古: DRY-RUN 模式，不执行】")
            print()

        # === 第二步：外网学习（补充，不是默认行为） ===
        web_scout_result = None
        if self.web_scout and not dry_run:
            # 只有本地考古没有重要发现时才做外网学习
            has_local_findings = (
                local_arch_result and
                local_arch_result.get("status") == "found_new_structures" and
                local_arch_result.get("new_structures_count", 0) > 5
            )

            if not has_local_findings:
                print("【外网学习中...】")
                try:
                    web_scout_result = self.web_scout.scout(
                        allowed_priorities=allowed_priorities,
                    )
                    ws_status = web_scout_result["status"]
                    if ws_status == "success":
                        print(f"  来源: {web_scout_result['source']}")
                        print(f"  新发现: {web_scout_result['new_count']} 个")
                        print(f"  入库概念: {len(web_scout_result['concepts_added'])} 个")
                        print(f"  创建任务: {web_scout_result['tasks_created']} 个")
                    elif ws_status == "no_new_findings":
                        print(f"  今日外网无新增")
                    elif ws_status == "budget_exhausted":
                        print(f"  今日外网预算已用完")
                    elif ws_status == "error":
                        print(f"  错误: {web_scout_result.get('error', '')}")
                    else:
                        print(f"  状态: {ws_status}")
                except Exception as e:
                    self._log_error("web_scout", str(e))
                    print(f"  [错误] {e}")
                print()
            else:
                print("【外网学习: 跳过（本地已有足够新发现）】")
                print()
        elif dry_run:
            print("【外网学习: DRY-RUN 模式，不执行】")
            print()

        self._complete_cycle_stage("local_archaeology", stage_started)

        stage_started = self._start_cycle_stage("decision")
        print("【决策中...】")
        decision = self.decide_today_task()
        print(f"  决策日期: {decision['date']}")
        print(f"  可扫描路径: {decision['scan_targets_count']} 个")
        print(f"  计划行动: {len(decision['actions'])} 项")
        for action in decision["actions"]:
            print(f"    - {action['type']}: {action.get('reason', '')}")
        print()
        self._complete_cycle_stage("decision", stage_started)

        if dry_run:
            print("【DRY-RUN 模式，不执行】")
            return {"decision": decision, "executed": False}

        stage_started = self._start_cycle_stage("actions")
        action_results = []
        total_concepts_added = 0
        total_indexed = 0

        for action in decision["actions"]:
            atype = action["type"]
            result = {}

            try:
                if atype == "eco_mining":
                    layer_name = action.get("layer_name", "")
                    print(f"【执行: eco挖矿 - {layer_name}】")
                    result = self.execute_eco_mining(action)
                    print(f"  挖掘条目: {result.get('mined', 0)}")
                    print(f"  发现模式: {result.get('patterns_found', 0)}")
                    print(f"  索引条目: {result.get('indexed', 0)}")
                    candidates = result.get("concept_candidates", [])
                    if candidates:
                        print(f"  概念候选: {len(candidates)} 个")
                        for c in candidates[:5]:
                            print(f"    - {c['name'] if isinstance(c, dict) else c}")
                    total_indexed += result.get("indexed", 0)

                    if result.get("mined", 0) > 0:
                        print("  (从eco内容中提炼新概念...)")
                        eco_added = self._mine_concepts_from_eco(result, action)
                        total_concepts_added += eco_added
                        print(f"  eco新概念入词库: {eco_added} 个")

                elif atype == "slice_mining":
                    mode_name = action.get("mode_name", "")
                    print(f"【执行: 切片考古 - {mode_name}】")
                    result = self.execute_slice_mining(action)
                    if "error" in result:
                        print(f"  错误: {result['error']}")
                    else:
                        print("  分析完成")

                elif atype == "disk_scan":
                    print("【执行: 磁盘扫描】")
                    targets = action.get("targets", [])
                    result = self.execute_disk_scan(targets)
                    print(f"  扫描了 {result['scanned']} 个路径")
                    print(f"  新发现: {result.get('new_files', 0)} 个有趣文件")
                    print(f"  新索引: {result.get('new_indexed', 0)} 个文件")
                    total_indexed += result.get("new_indexed", 0)

                elif atype == "lexicon_gap":
                    print("【执行: 词库缺口补全】")
                    cats = action.get("categories", [])
                    print(f"  待补充分类: {', '.join(cats)}")
                    print("  (提取新概念中...)")
                    added = self.extract_new_concepts()
                    total_concepts_added += added
                    result = {"added": added}
                    self.state["lexicon_gap_attempt"] = {
                        "date": decision.get("date"),
                        "signature": sorted(str(cat) for cat in cats),
                        "concepts_added": added,
                        "attempted_at": datetime.now().isoformat(),
                    }
                    print(f"  新增概念: {added} 个")

                elif atype == "no_new_discovery":
                    if force:
                        print("【执行: 无新发现，但强制运行】")
                        added = self.extract_new_concepts()
                        total_concepts_added += added
                        result = {"forced": True, "added": added}
                    else:
                        print("【执行: 今日无新增发现】")
                        result = {"forced": False}
                    print("  今日无新增发现，但现有证据未改变结论。")

                else:
                    print(f"【执行: {atype}】")
                    result = {"type": atype, "status": "unknown_action"}

            except Exception as e:
                self._log_error(f"action:{atype}", str(e), traceback.format_exc()[-500:])
                print(f"  [错误] {e}")
                result = {"error": str(e)}

            action_results.append(result)
            print()

        if total_indexed > 0 and total_concepts_added == 0:
            print("【自动概念提取】")
            added = self.extract_new_concepts()
            total_concepts_added += added
            print(f"  从新索引内容中提取新概念: {added} 个")
            print()

        self._complete_cycle_stage("actions", stage_started)

        stage_started = self._start_cycle_stage("task_lifecycle")
        print("【任务生命周期运转】")
        lifecycle_result = {}
        if self.task_pool and self.observer:
            lifecycle_result = self._run_task_lifecycle()
            print(f"  事件处理: {lifecycle_result.get('events_processed', 0)} 个")
            ms_commits = lifecycle_result.get('mine_seed_commits', 0)
            ms_tasks = lifecycle_result.get('mine_seed_tasks', 0)
            if ms_commits > 0:
                print(f"  矿场扫描: 发现{ms_commits}个新commit，建任务{ms_tasks}个")
            frag_scanned = lifecycle_result.get('fragment_scanned', 0)
            frag_new = lifecycle_result.get('fragment_new', 0)
            frag_tasks = lifecycle_result.get('fragment_tasks', 0)
            if frag_scanned > 0:
                print(f"  碎片扫描: 扫描{frag_scanned}个文件，新发现{frag_new}个，建任务{frag_tasks}个")
            print(f"  TaskCreator发现: {lifecycle_result.get('task_creator_tasks', 0)} 个新任务")
            if lifecycle_result.get('task_creator_summary'):
                print(f"  {lifecycle_result['task_creator_summary']}")
            print(f"  Observer发现: {lifecycle_result.get('new_tasks', 0)} 个新任务")
            print(f"  阻塞解除: {lifecycle_result.get('blocked_unblocked', 0)} 个")
            print(f"  Researcher完成: {lifecycle_result.get('researched', 0)} 个任务")
            print(f"  Validator验证: {lifecycle_result.get('validated', 0)} 个任务")
            print(f"  Archivist归档: {lifecycle_result.get('archived', 0)} 个任务")
            print(f"  经验沉积: {lifecycle_result.get('experiences_deposited', 0)} 条")
            print(f"  Guardian判决: {lifecycle_result.get('judged', 0)} 个任务")
            print(f"  墓地清理: {lifecycle_result.get('graveyarded', 0)} 个任务")
            pool_stats = self.task_pool.get_stats()
            print(
                "  任务池: "
                f"待领取 {pool_stats['executable']} | "
                f"处理中 {pool_stats['in_flight']} | "
                f"阻塞 {pool_stats['blocked']} | "
                f"历史记录 {pool_stats['historical']} | "
                f"总记录 {pool_stats['total']}"
            )
        else:
            print("  (任务生命周期系统未初始化)")
        # Evening sandbox clock is independent of TaskPool.  If lifecycle
        # already ran it, the date gate returns ALREADY_RUN_TODAY.
        try:
            lifecycle_result["free_zone_autonomy"] = self._run_free_zone_autonomy_if_due()
        except Exception as e:
            self._log_error("free_zone_autonomy", str(e))
        try:
            lifecycle_result["sandbox_society"] = self._run_sandbox_society_if_due()
        except Exception as e:
            self._log_error("sandbox_society", str(e))
        self.state.setdefault("cycle_progress", {})["model_pipeline"] = lifecycle_result.get(
            "model_pipeline", {}
        )
        try:
            lifecycle_result["intent_pool"] = self._run_intent_pool_if_due()
        except Exception as e:
            self._log_error("intent_pool", str(e))
        self.state.setdefault("cycle_progress", {})["delivery_execution"] = lifecycle_result.get(
            "delivery_execution", {}
        )
        self.state.setdefault("cycle_progress", {})["intent_pool"] = lifecycle_result.get(
            "intent_pool", {}
        )
        self._write_knowledge_reuse_report(lifecycle_result)
        if self.task_pool:
            work_allocation = AutonomousWorkAllocation(self.task_pool).report(lifecycle_result)
        else:
            work_allocation = {
                "outcome": "NO_VALID_AUTONOMOUS_WORK",
                "total_existing_work": 0,
                "reason": "task_pool_unavailable",
                "allocator_created_task_count": 0,
                "no_synthetic_work_by_allocator": True,
            }
        lifecycle_result["work_allocation"] = work_allocation
        self.state.setdefault("cycle_progress", {})["work_allocation"] = work_allocation
        self._save_state()
        print()
        self._complete_cycle_stage("task_lifecycle", stage_started)

        auto_result = {
            "delegated_to": "task_lifecycle",
            "tasks_executed": lifecycle_result.get("researched", 0),
            "stop_reason": "run_once_uses_task_lifecycle",
        }

        stage_started = self._start_cycle_stage("archive_analysis")
        print("【自动归档分析】")
        archived = self.auto_archive_files()
        print(f"  分析了 {len(archived)} 条记忆的归档位置")
        if archived:
            cat_counts = defaultdict(int)
            for a in archived:
                cat_counts[a["archive_category"]] += 1
            for cat, count in sorted(cat_counts.items(), key=lambda x: -x[1]):
                print(f"    {cat}: {count} 条")
        print()
        self._complete_cycle_stage("archive_analysis", stage_started)
        governance_result = self._run_memory_governance_probe(dry_run=dry_run)
        print(f"  Entropy: {governance_result.get('entropy_score')} | 报告: {governance_result.get('entropy_report_status')}")
        print(f"  孟婆候选: {governance_result.get('mengpo_candidates')} | 冷却执行: {governance_result.get('cooldown_executed')}")
        print()
        stage_started = self._start_cycle_stage("daily_summary")
        print("【写入今日考古摘要】")
        summary_id = self.write_daily_summary(decision, action_results, total_concepts_added, total_indexed)
        print(f"  摘要ID: {summary_id}")
        print()
        self._complete_cycle_stage("daily_summary", stage_started)

        # === RO：记录系统 Observation → 自动生成 Task ===
        stage_started = self._start_cycle_stage("runtime_observations")
        print("【RO 观察记录与自动转换】")
        obs_recorded = 0
        obs_converted = 0
        try:
            obs_recorded = self._record_system_observations()
            print(f"  记录 Observations: {obs_recorded} 条")
        except Exception as e:
            self._log_error("runtime_observer", str(e))
            print(f"  [错误] {e}")

        observation_policy = self._task_production_policy()
        observation_priorities = (
            None if observation_policy["observer"] else {"critical", "high"}
        )
        # The queue, not this process's own pen, decides whether there is anything
        # to convert. `obs_recorded` only counted what this cycle recorded here, so
        # a finding written by an independent process - which is what the structural
        # watches are, since a daemon cannot be trusted to report its own death -
        # waited for an unrelated event before anything looked at it. Measured
        # 2026-10-17: a SYSTEM watch's escalation sat unconverted for 16 minutes and
        # at least three cycles, with task_generated still None on the record.
        # get_unprocessed() adopts what other processes appended, so it answers the
        # question that matters: is there unconsumed work? It is bounded - conversion
        # marks what it handles consumed, so the queue drains and the gate closes.
        has_unconsumed = False
        if self.runtime_observer is not None:
            has_unconsumed = bool(self.runtime_observer.get_unprocessed(limit=1))
        if (obs_recorded > 0 or has_unconsumed) and self.obs_to_task_converter:
            try:
                convert_result = self.obs_to_task_converter.convert(
                    allowed_priorities=observation_priorities,
                )
                obs_converted = convert_result.get("tasks_created", 0)
                obs_checked = convert_result.get("observations_checked", 0)
                obs_matched = convert_result.get("rules_matched", 0)
                obs_skipped = convert_result.get("skipped", 0)
                print(f"  检查 Observations: {obs_checked} 条")
                print(f"  规则匹配: {obs_matched} 条")
                print(f"  生成 Tasks: {obs_converted} 条")
                print(f"  跳过（已处理）: {obs_skipped} 条")
                if convert_result.get("details"):
                    for d in convert_result["details"]:
                        if "task_id" in d:
                            print(f"    → {d['task_id']} ({d['task_priority']}) {d['task_title'][:50]}")
            except Exception as e:
                self._log_error("obs_to_task_converter", str(e))
                print(f"  [错误] {e}")
        elif self.obs_to_task_converter:
            try:
                convert_result = self.obs_to_task_converter.convert(
                    allowed_priorities=observation_priorities,
                )
                obs_converted = convert_result.get("tasks_created", 0)
                print(f"  无新增 Observation，转换跳过")
                print(f"  历史 Observations 检查: {convert_result.get('observations_checked', 0)} 条，生成 Tasks: {obs_converted} 条")
            except Exception as e:
                self._log_error("obs_to_task_converter", str(e))
        print()
        self._complete_cycle_stage("runtime_observations", stage_started)

        self._save_state()

        curator_stage_started = self._start_cycle_stage("curator")
        # 馆长是持续存在的生态观察位，不是本轮产物处理节点。
        if self.repository_curator:
            try:
                curator_observation = self.repository_curator.observe_ecosystem(trigger="daemon_cycle")
                self.state["last_curator_observation"] = curator_observation
                print("【Repository Curator：生态观察位】")
                print("  馆长保持观察；仓库决策仅通过显式 curator 入口触发")
            except Exception as e:
                self._log_error("repository_curator_observation", str(e))
        self._save_state()
        self._complete_cycle_stage("curator", curator_stage_started)

        surprise_stage_started = self._start_cycle_stage("surprise")
        try:
            self._run_surprise_check()
        except Exception as e:
            self._log_error("surprise_check", str(e))
        try:
            self._run_drought_check()
        except Exception as e:
            self._log_error("drought_check", str(e))
        try:
            self._run_needs_check()
        except Exception as e:
            self._log_error("needs_check", str(e))
        self._save_state()
        self._complete_cycle_stage("surprise", surprise_stage_started)

        if self.repository_sync_enabled and self.core_syncer:
            try:
                cs_result = self.core_syncer.sync()
                if cs_result.get("skipped"):
                    pass
                elif cs_result.get("pushed"):
                    print(f"  ace-core推送: 成功 ({cs_result.get('commit_hash', '')}) — {cs_result.get('changed_files', [])[:3]}")
                elif cs_result.get("error") == "no_changes":
                    pass
                elif cs_result.get("error"):
                    print(f"  ace-core: {cs_result['error']}")
            except Exception as e:
                self._log_error("core_syncer", str(e))

        stage_started = self._start_cycle_stage("repository_sync")
        print("【遗留链路：导出考古产物到 mine-seed】")
        sync_result = {"status": self._repository_sync_status()}
        if self.repository_sync_enabled and self.exporter and self.syncer:
            try:
                sync_result.update(self.export_artifacts_and_sync(
                    decision, action_results, total_concepts_added, total_indexed
                ))
                if sync_result.get("exported"):
                    export_detail = sync_result.get("details", {}).get("export", {})
                    print(f"  导出文件: {export_detail.get('total_files', 0)} 个")
                sync_detail = sync_result.get("details", {}).get("sync", {})
                if sync_detail.get("pushed"):
                    print(f"  Git推送: 成功 ({sync_detail.get('commit_hash', '')})")
                elif sync_detail.get("committed"):
                    print(f"  Git提交: 成功 (推送失败)")
                elif sync_detail.get("error") == "no_changes":
                    print("  Git状态: 无变更，跳过提交")
                else:
                    err = sync_detail.get("error", "unknown")
                    print(f"  Git状态: {err}")
            except Exception as e:
                self._log_error("export_sync_main", str(e))
                print(f"  [错误] {e}")
        else:
            if sync_result["status"] == "sync_disabled_but_mine_seed_found":
                print("  (mine-seed 已发现；遗留导出未启用，跳过写入；这不是 ACE 文明仓库同步)")
            elif sync_result["status"] == "mine_seed_not_found":
                print("  (未找到 mine-seed 仓库，跳过导出同步)")
            else:
                print("  (mine-seed 已发现，但导出同步初始化失败，跳过写入)")
        self.state.setdefault("cycle_progress", {})["repository_sync"] = sync_result
        self._save_state()
        print()
        self._complete_cycle_stage("repository_sync", stage_started)

        self._finalize_cycle("completed", "cycle_complete")

        print("=" * 60)
        print("主循环结束")
        print("=" * 60)

        return {
            "decision": decision,
            "action_results": action_results,
            "auto_result": auto_result,
            "lifecycle": lifecycle_result,
            "concepts_added": total_concepts_added,
            "summary_id": summary_id,
            "archived": len(archived),
            "total_indexed": total_indexed,
            "sync": sync_result,
        }


    def _check_continue_gate(self) -> Dict[str, Any]:
        """Evaluate the fail-closed continuation boundary before any work."""
        boundary = evaluate_daemon_boundary(self.base_dir, self.state, self.config, self.run_id)
        self.state["last_continue_gate"] = boundary
        if boundary.get("status") != "CONTINUE":
            self.state["run_status"] = "handoff_required"
            self.state["continuation_context_fresh"] = False
            self._save_state()
            self.shutdown_reason = "CONTINUE_GATE_CLOSED"
            self.shutdown_event.set()
        return boundary

    def _run_surprise_check(self) -> Dict[str, Any]:
        """Ask whether the world still matches expectations, and say so.

        This is the curiosity half of the loop: see the field, feel that
        something is off, and state it as a checkable question. A surprise
        is recorded as an ``anomaly`` observation with a stable dedup
        identity, and the existing observation-to-task converter decides
        whether it is worth working on. The same incident never files
        twice; a new incident always files once. Nothing here writes tasks,
        touches the TaskPool lifecycle, or calls a model.
        """
        from core.surprise import check_surprises

        stats = self.task_pool.get_stats() if self.task_pool else {}
        by_status = stats.get("by_status", {}) if isinstance(stats, dict) else {}
        heartbeat = {}
        try:
            heartbeat_path = (
                self.base_dir / "06_RUNTIME" / "ace" / "data" / "memory" / "heartbeat.json"
            )
            if heartbeat_path.is_file():
                import json

                heartbeat = json.loads(heartbeat_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            heartbeat = {}
        try:
            probes = sum(
                1 for _ in (self.base_dir / "08_GOVERNANCE" / "civilization" / "graveyard").glob(
                    "research_probe_cycle-probe-*.json"
                )
            )
        except OSError:
            probes = None
        current = {
            "last_beat": heartbeat.get("last_beat"),
            "pid": self.state.get("pid"),
            "run_id": self.state.get("run_id"),
            "pending": by_status.get("pending"),
            "blocked": by_status.get("blocked"),
            "archived": by_status.get("archived"),
            "probes": probes,
        }
        previous = self.state.get("last_surprise_snapshot") or {}
        surprises = check_surprises(current, previous if isinstance(previous, dict) else {})
        recorded = 0
        observer = getattr(self, "runtime_observer", None)
        if observer is not None:
            for surprise in surprises:
                try:
                    observer.record(
                        description=surprise["question"],
                        system_state={
                            "surprise_key": surprise["key"],
                            "evidence": surprise.get("evidence", {}),
                            "snapshot": current,
                        },
                        severity=surprise.get("severity", "medium"),
                        source="surprise_check",
                        category="anomaly",
                        auto_generated=True,
                        dedup_key=("surprise", surprise["key"]),
                    )
                    recorded += 1
                except Exception as e:
                    self._log_error("surprise_record", str(e))
        self.state["last_surprise_snapshot"] = current
        tensions_stage = self._run_tension_check()
        self.state["last_surprise_check"] = {
            "at": __import__("datetime").datetime.now().isoformat(),
            "surprises": len(surprises),
            "recorded": recorded,
            "tensions": tensions_stage.get("tensions", 0),
            "tensions_recorded": tensions_stage.get("recorded", 0),
        }
        return {
            "surprises": len(surprises),
            "recorded": recorded,
            "tensions": tensions_stage.get("tensions", 0),
            "tensions_recorded": tensions_stage.get("recorded", 0),
        }

    def _run_drought_check(self) -> Dict[str, Any]:
        """Page when thinking itself stops while routable work waits.

        A quiet pool with nothing to think about is healthy idle. Only the
        combination of zero calls plus waiting routable tasks, sustained
        across cycles, asks. Same recording contract as tensions: anomaly
        observation, stable dedup identity, converter decides worth.
        """
        from core.surprise import DROUGHT_STILL_CYCLES, check_drought

        calls_total: Optional[int] = None
        try:
            import json as _json

            ledger = self.base_dir / "06_RUNTIME" / "ace" / "data" / "miner_pool" / "provider_watchdog" / "watchdog_state.json"
            if ledger.is_file():
                providers = (_json.loads(ledger.read_text(encoding="utf-8")).get("providers") or {})
                calls_total = sum(
                    int(info.get("total_calls", 0) or 0)
                    for info in providers.values()
                    if isinstance(info, dict)
                )
        except (OSError, ValueError):
            calls_total = None
        routable = 0
        try:
            for status in ("pending", "review", "active"):
                seen = 0
                for path in (self.base_dir / "task_pool" / status).glob("*.json"):
                    if seen >= 200:
                        break
                    seen += 1
                    try:
                        import json as _json

                        payload = _json.loads(path.read_text(encoding="utf-8"))
                    except (OSError, ValueError):
                        continue
                    tags = {str(tag).lower() for tag in payload.get("tags") or [] if isinstance(tag, str)}
                    discovery = payload.get("outputs", {}).get("discovery", {})
                    task_type = discovery.get("task_type", "") if isinstance(discovery, dict) else ""
                    if task_type or any(tag.startswith("task_type:") for tag in tags):
                        routable += 1
        except OSError:
            pass
        previous = self.state.get("last_drought_snapshot") or {}
        prev_total = previous.get("calls_total")
        if calls_total is None or prev_total is None:
            still = 0
            delta = 0
        elif calls_total > int(prev_total):
            still = 0
            delta = calls_total - int(prev_total)
        elif calls_total == int(prev_total):
            still = int(previous.get("still_cycles") or 0) + 1
            delta = 0
        else:
            # Ledger totals never decrease; a drop means the ledger was
            # reset or replaced, so the streak restarts instead of accusing.
            still = 0
            delta = 0
        droughts = check_drought(delta, routable, still) if calls_total is not None else []
        recorded = 0
        observer = getattr(self, "runtime_observer", None)
        if observer is not None:
            for drought in droughts:
                try:
                    plan = list(drought.get("verification_plan") or [])
                    observer.record(
                        description=drought["question"] + (" Verify by: " + "; ".join(plan) if plan else ""),
                        system_state={"tension_key": drought["key"], "evidence": drought.get("evidence", {})},
                        severity=drought.get("severity", "medium"),
                        source="drought_check",
                        category="anomaly",
                        auto_generated=True,
                        dedup_key=("tension", drought["key"]),
                    )
                    recorded += 1
                except Exception as e:
                    self._log_error("drought_record", str(e))
        self.state["last_drought_snapshot"] = {"calls_total": calls_total, "still_cycles": still}
        return {"droughts": len(droughts), "recorded": recorded, "still_cycles": still}

    def _run_needs_check(self) -> Dict[str, Any]:
        """Say what gated work is missing, so silence becomes a named need.

        Same recording contract as tensions and droughts: anomaly-category
        observations with stable dedup keys, converter decides worth. Today
        no conversion rule matches category "need", so these stay visible
        without manufacturing tasks. Recovery resolves the signature.
        Only proven needs are emitted; a new need type is a design decision.
        """
        from core.semantic_seed import normalize_semantic_seed

        recorded = 0
        observer = getattr(self, "runtime_observer", None)
        if observer is None:
            return {"recorded": 0}
        try:
            cfg = self.config.get("runtime", {}).get("free_zone_model_shift", {})
            enabled = bool(isinstance(cfg, dict) and cfg.get("enabled"))
            consumed: set = set()
            try:
                import json as _json

                shift_state_path = (
                    self.base_dir / "07_SANDBOX" / "free_research" / "model_shift_state.json"
                )
                if shift_state_path.is_file():
                    consumed = set(
                        _json.loads(shift_state_path.read_text(encoding="utf-8")).get(
                            "completed_seed_hashes", []
                        )
                    )
            except (OSError, ValueError):
                consumed = set()
            valid_unconsumed = 0
            try:
                inbox = self.base_dir / "07_SANDBOX" / "free_research" / "inbox"
                if inbox.is_dir():
                    import json as _json

                    for path in sorted(inbox.glob("*.json")):
                        try:
                            seed = normalize_semantic_seed(
                                _json.loads(path.read_text(encoding="utf-8"))
                            )
                        except Exception:
                            continue
                        if seed.get("seed_hash") not in consumed:
                            valid_unconsumed += 1
            except OSError:
                pass
            if enabled and valid_unconsumed == 0:
                try:
                    observer.record(
                        description=(
                            "Free-zone model shift is enabled but has no unconsumed "
                            "semantic seed: the evening turn will report NO_SEED. "
                            "Planting a seed is the unblock."
                        ),
                        system_state={"need": "free_zone_seed_supply",
                                      "evidence": {"valid_unconsumed": 0}},
                        severity="medium",
                        source="needs_check",
                        category="need",
                        auto_generated=True,
                        dedup_key=("need", "free_zone_seed_supply"),
                    )
                    recorded += 1
                except Exception as e:
                    self._log_error("needs_record", str(e))
            else:
                try:
                    observer.resolve_signature(
                        observer._dedup_signature(
                            ("need", "free_zone_seed_supply"), "needs_check", "need"
                        )
                    )
                except Exception:
                    pass
        except Exception as e:
            self._log_error("needs_check", str(e))
        return {"recorded": recorded}

    def _run_tension_check(self) -> Dict[str, Any]:
        """Ask from structure the system already owns.

        Same contract as surprises: tensions become anomaly observations
        with stable dedup identities, and the existing converter decides
        worth. No new entity types, no statistics, no external calls.
        """
        from core.surprise import LEARN_WITHOUT_USE_DAYS, check_tensions

        field: Dict[str, Any] = {}
        curator_observation = self.state.get("last_curator_observation") or {}
        if isinstance(curator_observation, dict) and curator_observation:
            field["curator_observing"] = True
            try:
                field["curator_runs"] = int(curator_observation.get("run_count", 0))
            except (TypeError, ValueError):
                pass
        try:
            import time as _time

            cutoff = _time.time() - LEARN_WITHOUT_USE_DAYS * 86400
            recent = total = unreferenced = 0
            knowledge_root = self.base_dir / "09_KNOWLEDGE"
            if knowledge_root.is_dir():
                for tier in ("pattern", "constraint", "lesson", "axiom", "observation"):
                    tier_dir = knowledge_root / tier
                    if not tier_dir.is_dir():
                        continue
                    for record in tier_dir.glob("EXP-*.json"):
                        try:
                            if record.stat().st_mtime < cutoff:
                                continue
                        except OSError:
                            continue
                        total += 1
                        try:
                            import json as _json

                            payload = _json.loads(record.read_text(encoding="utf-8"))
                        except (OSError, ValueError):
                            continue
                        recent += 1
                        if int(payload.get("reference_count") or 0) <= 0:
                            unreferenced += 1
            if total:
                field["recent_exp_total"] = recent
                field["recent_exp_unreferenced"] = unreferenced
        except OSError:
            pass
        tensions = check_tensions(field)
        recorded = 0
        observer = getattr(self, "runtime_observer", None)
        if observer is not None:
            for tension in tensions:
                try:
                    plan = list(tension.get("verification_plan") or [])
                    observer.record(
                        description=tension["question"]
                        + (" Verify by: " + "; ".join(plan) if plan else ""),
                        system_state={
                            "tension_key": tension["key"],
                            "evidence": tension.get("evidence", {}),
                        },
                        severity=tension.get("severity", "medium"),
                        source="tension_check",
                        category="anomaly",
                        auto_generated=True,
                        dedup_key=("tension", tension["key"]),
                    )
                    recorded += 1
                except Exception as e:
                    self._log_error("tension_record", str(e))
        return {"tensions": len(tensions), "recorded": recorded}

    def _run_memory_governance_probe(self, *, dry_run: bool = False) -> Dict[str, Any]:
        from core.governance.entropy_monitor import EntropyMonitor
        report_root = self.base_dir / "08_GOVERNANCE" / "entropy"
        monitor = EntropyMonitor(report_path=str(report_root))
        report = monitor.generate_report(lexicon_path=str(self.base_dir / "06_RUNTIME" / "ace" / "data" / "memory" / "lexicon.json"), experiences_path=str(self.base_dir / "09_KNOWLEDGE" / "experiences.json"), evolution_path=str(self.base_dir / "09_KNOWLEDGE" / "evolution.json"))
        report_path = monitor.save_report(report)
        result = {"entropy_report_status": "INPUT_ERROR" if report.has_input_errors() else "GENERATED", "entropy_score": report.entropy_score, "entropy_report": str(report_path), "entropy_input_status": report.input_status, "entropy_read_errors": report.read_errors, "mengpo_candidates": 0, "cooldown_executed": 0, "production_integration": False, "probe_only": True}
        if dry_run:
            return result
        from core.governance.mengpo import ForgettingCandidate, MengpoMemoryDecay
        # The probe verifies that the archive path still works; it is a
        # liveness receipt, not a per-cycle artifact. A timestamped id made
        # Mengpo write a brand new graveyard file every cycle (~250/day,
        # 1070 files in five days), which buried the governance signals that
        # directory exists to hold. A stable id rewrites one file instead, so
        # the probe keeps running, keeps its receipt, and stops accumulating.
        # No history is deleted: the existing probe files stay as evidence.
        probe = ForgettingCandidate(id="cycle-probe", artifact="ACE_CYCLE_GOVERNANCE_PROBE", artifact_type="research_probe", reason="isolated non-production archive verification", pollution_score=MengpoMemoryDecay.POLLUTION_THRESHOLD, age_days=0, references=0, alternatives_exist=True, is_core=False)
        mengpo = MengpoMemoryDecay(graveyard_path=str(self.base_dir / "08_GOVERNANCE" / "civilization" / "graveyard"), lines_path=str(self.base_dir / "08_GOVERNANCE" / "civilization" / "memory_lines.jsonl"), records_path=str(self.base_dir / "08_GOVERNANCE" / "decisions" / "mengpo_records.jsonl"))
        result["mengpo_candidates"] = 1
        if mengpo.forget(probe, reason=probe.reason):
            result["cooldown_executed"] = 1
        return result

    def _check_cognitive_think(self, continue_status: str):
        """Record think/judgment/execute split. Never shuts down the daemon."""
        decision = evaluate_daemon_cognitive_think(
            self.base_dir,
            self.state,
            self.config,
            self.run_id,
            continue_status=continue_status,
        )
        self.state["last_cognitive_think"] = decision
        return decision


def main():
    base_dir = Path(__file__).parent
    config = load_config(base_dir)

    dry_run = "--dry-run" in sys.argv
    force = "--force" in sys.argv

    daemon = AceDaemon(base_dir, config)
    result = daemon.run_once(force=force, dry_run=dry_run)

    if not dry_run:
        has_action = any(
            a.get("type") != "no_new_discovery"
            for a in result.get("decision", {}).get("actions", [])
        )
        if not has_action and not force:
            print()
            print("今日无新增发现，但现有证据未改变结论。")
            print()


if __name__ == "__main__":
    main()
