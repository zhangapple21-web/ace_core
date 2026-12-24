"""Offline synthetic warm vs cold timing; never writes to production or calls a model.

Run from checkout: python -m ops.benchmark_knowledge_hot_index
"""
from __future__ import annotations

import json
import platform
import statistics
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

from core.experience_deposition import ExperienceDeposition
from core.knowledge_reuse import HOT_CANDIDATE_LIMIT, KnowledgeReuseGate, identity_keys, lookup_identity_postings
from core.outcome_receipt import OutcomeReceiptRecorder
from core.task import Task, TaskPool
from ops import build_knowledge_join_index as builder


def measure(fn, repetitions=100):
    values = []
    for _ in range(repetitions):
        start = time.perf_counter_ns()
        fn()
        values.append((time.perf_counter_ns() - start) / 1e6)
    values.sort()
    return {"p50_ms": round(statistics.median(values), 4),
            "p95_ms": round(values[int(.95 * (len(values)-1))], 4)}


def run(size, matching=1, *, compare_scan=False):
    with tempfile.TemporaryDirectory(prefix="ace-hot-bench-") as name:
        root = Path(name)
        pool = TaskPool(str(root / "task_pool"))
        admission = {"source_type":"system_observation","source_ref":"fixture://bench",
            "why_now":"verify sample output","evidence":[{"source":"fixture://input","content":"sample"}],
            "expected_result":"sample","verification_method":"check","risk":"scratch",
            "estimated_scope":"one"}
        knowledge=root/"09_KNOWLEDGE"
        for i in range(matching):
            prior = pool.create_task(f"old probe {i}", hypothesis=f"check {i}", creator="fixture",
                                     admission=admission, tags=["intent:bench"], data_class="CAPABILITY")
            for status in ("active","review","approved","archived"):
                assert pool.move_task(prior.task_id,status,actor="fixture")
            prior=pool.load_task(prior.task_id)
            prior.guardian_decision="constraint"
            prior.result={"summary":f"Check the actual output condition {i}."}
            OutcomeReceiptRecorder().verify(prior, result_ref="fixture://result", verification_ref="fixture://review",
                evidence_refs=["fixture://a","fixture://b"], independent_evidence_groups=2, verifier="fixture")
            assert pool.update_task(prior)
            ExperienceDeposition(str(knowledge)).deposit_from_task(prior)
        # Synthetic unrelated records need only their archived metadata for
        # the cold scanner: no fake verification, no source text or live writes.
        directory=root/"task_pool"/"archived"
        for i in range(size-matching):
            tid=f"RQ-BENCH-{i:06d}"
            row = Task(task_id=tid, title="Unrelated synthetic task", status="archived",
                       data_class="CAPABILITY", tags=[f"intent:unrelated-{i}"])
            (directory/f"{tid}.json").write_text(json.dumps(row.to_dict()),encoding="utf-8")
        builder.ROOT=root
        builder.KNOWLEDGE=knowledge
        builder.KNOWLEDGE_INDEX=knowledge/"index.json"
        builder.INDEX_PATH=knowledge/"join_index.v1.json"
        builder.POOL=None
        start=time.perf_counter_ns()
        payload=builder.build()
        builder.INDEX_PATH.write_text(json.dumps(payload),encoding="utf-8")
        cold=(time.perf_counter_ns()-start)/1e6
        gate=KnowledgeReuseGate(root,pool,{"enabled":True,"mode":"dry-run"})
        start=time.perf_counter_ns()
        index,status=gate.load_index()
        prime=(time.perf_counter_ns()-start)/1e6
        assert status=="OK"
        target=SimpleNamespace(task_id="RQ-SUBJECT",status="active",data_class="CAPABILITY",
                               tags=["intent:bench"],outputs={},references=[],evidence=[])
        keys=identity_keys(target)
        comparison = {}
        if compare_scan:
            # Remove only the derived accelerator. Keep the same archive,
            # evidence, query, budgets and current verification logic.
            # Explicit dry-run fallback is an existing diagnostic entry, not
            # a production feature flag or an old-version emulation.
            legacy_payload = {key: value for key, value in payload.items()
                              if not key.startswith("identity_")}
            legacy_path = knowledge / "join_index.ablation.json"
            legacy_path.write_text(json.dumps(legacy_payload), encoding="utf-8")
            legacy = KnowledgeReuseGate(root, pool, {"enabled": True, "mode": "dry-run",
                "index_path": "09_KNOWLEDGE/join_index.ablation.json",
                "allow_legacy_archive_scan": True})
            original_read = pool._read_task
            reads = [0]
            def counted(path):
                reads[0] += 1
                return original_read(path)
            pool._read_task = counted
            def signature(result):
                return sorted((entry["source"], entry["archived_task"], entry["artifact"])
                              for entry in result["selected"])
            hot = gate.plan(target)
            hot_reads = reads[0]
            reads[0] = 0
            scanned = legacy.plan(target)
            scan_reads = reads[0]
            assert scanned["selection_mode"] == "LEGACY_OFFLINE_SCAN"
            assert hot["selection_mode"] == "COMPILED_POSTINGS"
            assert signature(hot) == signature(scanned)
            assert hot["archive_coverage"] == scanned["archive_coverage"]
            assert hot_reads == matching and scan_reads == size
            pool._read_task = original_read
            def scan():
                result = legacy.plan(target)
                assert signature(result) == signature(hot)
                assert result["archive_coverage"] == hot["archive_coverage"]
            comparison = {
                "same_selected_evidence": True,
                "hot_task_file_reads": hot_reads,
                "scan_task_file_reads": scan_reads,
                "offline_scan_plan": measure(scan, 15),
            }
            # Removing postings must not silently activate an archive scan
            # in a write-capable mode or opt-in-free reader.
            for mode in ("dry-run", "canary"):
                blocked = KnowledgeReuseGate(root, pool, {"enabled": True, "mode": mode,
                    "index_path": "09_KNOWLEDGE/join_index.ablation.json",
                    "allow_legacy_archive_scan": mode == "canary",
                    "canary_task": target.task_id})
                result = blocked.plan(target)
                assert result["reason"] == "COMPILED_INDEX_REQUIRED"
                assert not result["selected"] and not result["would_write"]
            comparison["missing_postings_blocked"] = True
        pool.list_tasks=lambda *a,**k: (_ for _ in ()).throw(AssertionError("archive scan in hot benchmark"))
        def plan():
            result=gate.plan(target)
            if matching > HOT_CANDIDATE_LIMIT:
                assert result["reason"]=="COLD_FUSION_REQUIRED" and not result["selected"]
            else:
                assert result["indexed_candidates"]==matching and len(result["selected"])==min(matching,3)
        plan()
        return {"archived_metadata_rows":size,"matched_candidates":matching,"postings":len(payload["identity_postings"]),
                "cold_build_ms":round(cold,3),"cold_load_ms":round(prime,3),
                "warm_lookup":measure(lambda: lookup_identity_postings(index,keys),1000),
                "warm_plan_with_real_task_and_artifact_recheck":measure(plan,100),
                "index_bytes":builder.INDEX_PATH.stat().st_size, **comparison}


if __name__=="__main__":
    print(json.dumps({"python":platform.python_version(),"machine":platform.machine(),
                      "synthetic":True,"model_calls":0,
                      "cases":[run(n,3,compare_scan=True) for n in (100,1000,10000)] + [run(10000,8),run(10000,16)]},indent=2))
