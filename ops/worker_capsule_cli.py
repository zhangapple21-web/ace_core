"""JSON command-line port for the weak-worker capsule (ACE-QWEN-FIELD-01).

A weak model must not have to write Python or read a protocol document to use
ACE.  This adapter exposes exactly the existing lifecycle calls -- ``ace_start``,
``render_task_capsule``, ``renew_lease``, ``submit_task_capsule_result``,
``fail_task``, plus a read-only ``list-pending`` -- as one-shot commands that
print a single JSON line and set a shell-testable exit code.

It owns no state and no loop: it opens the pool named by ``--pool`` for one
command and exits.  ``--payload-file`` exists because quoting a JSON object
through a shell is the first thing a weak worker gets wrong.

Two gates live here because no other layer has them: ``--pool`` must name this
runtime's production pool or a scratch pool under the machine temp root (a
worker pointing elsewhere would silently create a second TaskPool), and ``fail``
must use one of the four existing failure types with live claim credentials
(``TaskPool.fail_task`` validates neither).

``recover`` closes the hole those gates cannot: a weak worker that wakes with an
empty context has lost its ``claim_id`` and ``fencing_token``, so every
credential-carrying verb refuses it and it is locked out of a task it still owns
until the lease expires.  One read-only command names the task and hands the
credentials back.  ``reclaim`` then re-opens ONE task whose own lease has already
died -- deliberately not ``TaskPool.reclaim_stale_leases``, which sweeps the whole
pool and is a scheduler's authority, not a worker's.

One command per line, written so a worker can paste it into Windows cmd; a backslash
is not a cmd line continuation and ``<...>`` would be read as redirection, so holes
the caller must fill are shown as 【...】, never as angle brackets.  Which interpreter
this face names is machine state, and it is ruled in one place only: the queue
PROTOCOL's C-12 clause 10 (② names the single declaration point, ⑤-⑥ state that only
the Windows shape is promised today and that POSIX is closed by a real run, not by a
sentence).  This file points at that clause and does not restate it -- a second copy
of the same claim would be a second source of truth.

    py -3.11 -m ops.worker_capsule_cli --pool 【池目录】 list-pending
    py -3.11 -m ops.worker_capsule_cli --pool 【池目录】 start --task-id RQ-... --owner w1
    py -3.11 -m ops.worker_capsule_cli --pool 【池目录】 render --task-id RQ-... --claim 【id】 --token 1
    py -3.11 -m ops.worker_capsule_cli --pool 【池目录】 submit --task-id RQ-... --claim 【id】 --token 1 --actor w1 --payload-file p.json
    py -3.11 -m ops.worker_capsule_cli --pool 【池目录】 fail --task-id RQ-... --claim 【id】 --token 1 --actor w1 --reason 机制上不可行 --type permanent
    py -3.11 -m ops.worker_capsule_cli --pool 【池目录】 recover --owner w1
    py -3.11 -m ops.worker_capsule_cli --pool 【池目录】 reclaim --task-id RQ-... --actor w1
    py -3.11 -m ops.worker_capsule_cli --pool 【池目录】 show --task-id RQ-...

``show`` is the read half of verification: after a hand-back the task has left
the bucket ``list-pending`` walks, so a worker would otherwise be judging its own
work by its own receipt.  It prints the stored record -- status,
evidence rows, ledger buckets, checkpoint tail -- and never the claim or token.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from pathlib import Path
from typing import Any, Dict

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from core.ace_start import ace_start  # noqa: E402
from core.task import TaskPool  # noqa: E402
from core.worker_capsule import (  # noqa: E402
    check_capsule_authority,
    describe_task_for_worker,
    port_prefix,
    reclaim_own_expired_lease,
    recover_worker_leases,
    render_task_capsule,
    submit_task_capsule_result,
)

# 结构化日志：stdout 只输出 JSON 结果，stderr 输出结构化日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
    stream=sys.stderr,
)
log = logging.getLogger("worker_capsule_cli")

EXIT_OK = 0
# The capsule port has one refusal contract: a command was understood, but
# ACE refused to perform it.  Keep the named aliases for source compatibility;
# shell workers must only branch on success (0) versus refusal (3).
EXIT_REFUSED = 3
EXIT_TASK_NOT_FOUND = EXIT_REFUSED
EXIT_CLAIM_MISMATCH = EXIT_REFUSED
EXIT_LEASE_EXPIRED = EXIT_REFUSED
EXIT_USAGE = 5
EXIT_INTERNAL_ERROR = 6

# ``TaskPool.fail_task`` (core/task.py:860) has no vocabulary check: any string
# falls through to the *retryable* branch.  Measured on a scratch pool at
# 2026-09-28T17:42:38 -- declared "permnnent", "typos_are_silent" and "" all
# stored status=pending with a retry_after set, and the bogus word still went
# into the evidence ledger as ``failure:permnnent``.  A weak worker is exactly
# the writer that typos a type, so this port refuses before it saves.  Widening
# the pool's own gate is A's call, not a worker's (queue card F01/F03).
FAILURE_TYPES = ("retryable", "permanent", "manual_gate", "external_condition")

# The only two pool faces a shell worker may point this port at: the production
# pool of this runtime, and a scratch pool under the machine's temp root.  Any
# other directory would silently *become* a second TaskPool on first write --
# which this task forbids (「创建第二个 TaskPool」).
PRODUCTION_POOL_FACE = REPO_ROOT / "task_pool"


def _scratch_roots():
    return {Path(value).resolve() for value in (os.environ.get("TEMP"), os.environ.get("TMP"), os.environ.get("TMPDIR")) if value}


def _pool_face_refusal(pool_arg: str) -> Dict[str, Any] | None:
    """One enforcement point for which pool face this port may touch."""

    resolved = Path(pool_arg).expanduser().resolve()
    if resolved == PRODUCTION_POOL_FACE.resolve():
        return None
    if any(root in resolved.parents for root in _scratch_roots()):
        return None
    return {
        "status": "REFUSED",
        "reason": "capsule_pool_face_unknown",
        "pool_dir": str(resolved),
        "allowed_faces": {
            "production": str(PRODUCTION_POOL_FACE),
            "scratch": "any directory under " + ", ".join(sorted(str(root) for root in _scratch_roots())) + " (or %TEMP%)",
        },
        "recovery_hint": (
            "本端口只准打开这一个 TaskPool：生产池用上面 production 那一行；演练/测试请把 --pool 指到 %TEMP% 下的目录。"
            "换到别处 = 新建第二套 TaskPool，属硬禁止；要动别的池请由结构治理窗裁定后改实现，不要在命令行绕。"
        ),
        "runtime_mutation": False,
    }

# Capsule text is Chinese; a worker whose shell is on the ANSI codepage would
# otherwise receive mojibake and act on a garbled brief.
try:  # pragma: no cover - depends on the host stdio
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass


def _emit(payload: Dict[str, Any]) -> int:
    print(json.dumps(payload, ensure_ascii=False, sort_keys=True))
    status = str(payload.get("status", ""))
    if status in {"CAPSULE_READY", "SUBMITTED", "STARTED", "RENEWED", "FAILED_RECORDED", "LISTED", "LEASES_FOUND", "NO_LIVE_LEASE", "LEASE_RECLAIMED", "TASK_SEEN"}:
        log.info("command_ok status=%s task_id=%s", status, payload.get("task_id", ""))
        return EXIT_OK
    if status in {"REFUSED", "REJECTED"}:
        reason = str(payload.get("reason", ""))
        task_id = payload.get("task_id", "")
        log.warning("command_refused status=%s reason=%s task_id=%s", status, reason, task_id)
        # 根据 reason 返回细粒度退出码
        if "task_not_found" in reason:
            return EXIT_TASK_NOT_FOUND
        if "claim_mismatch" in reason or "capsule_claim_mismatch" in reason:
            return EXIT_CLAIM_MISMATCH
        if "lease_expired" in reason or "capsule_lease_expired" in reason:
            return EXIT_LEASE_EXPIRED
        return EXIT_REFUSED
    return EXIT_USAGE


def _pool(args: argparse.Namespace) -> TaskPool:
    return TaskPool(str(Path(args.pool).expanduser().resolve()))


def _credentials(args: argparse.Namespace) -> Dict[str, Any]:
    return {"claim_id": args.claim, "fencing_token": args.token}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pool", required=True, help="TaskPool directory (production or scratch)")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list-pending", help="read-only: claimable tasks, least fields needed to pick one")

    shown = sub.add_parser(
        "show",
        help="read-only: what the pool actually stores for ONE task (no credentials printed)",
    )
    shown.add_argument("--task-id", required=True)

    recovered = sub.add_parser(
        "recover",
        help="read-only: after a cold restart, which task do I still own (returns its claim + token)",
    )
    recovered.add_argument("--owner", required=True)
    recovered.add_argument("--task-id", dest="task_id", help="optional: narrow the search to one task id")

    reclaimed = sub.add_parser(
        "reclaim",
        help="re-open ONE task whose own lease has expired (not a pool-wide sweep)",
    )
    reclaimed.add_argument("--task-id", required=True)
    reclaimed.add_argument("--actor", required=True)

    for name in ("start", "render", "renew", "submit", "fail"):
        command = sub.add_parser(name)
        command.add_argument("--task-id", required=True)
        if name in {"render", "renew", "submit", "fail"}:
            command.add_argument("--claim", required=True)
            command.add_argument("--token", required=True, type=int)
        if name == "start":
            command.add_argument("--owner", required=True)
            command.add_argument("--lease", type=int, default=300)
        if name == "renew":
            command.add_argument("--owner", required=True)
            command.add_argument("--lease", type=int, default=300)
        if name == "submit":
            command.add_argument("--actor", required=True)
            command.add_argument("--payload-file", help="path to a JSON object")
            command.add_argument("--payload", help="inline JSON object (prefer --payload-file)")
            command.add_argument("--capsule-hash", default="")
        if name == "fail":
            command.add_argument("--actor", required=True)
            command.add_argument("--reason", required=True)
            command.add_argument("--type", default="retryable", dest="failure_type")

    args = parser.parse_args(argv)

    face_refusal = _pool_face_refusal(args.pool)
    if face_refusal is not None:
        return _emit(face_refusal)

    if args.command == "list-pending":
        pool = _pool(args)
        rows = [
            {
                "task_id": task.task_id,
                "title": task.title,
                "priority": task.priority,
                "complexity": (task.outputs.get("execution_discipline") or {}).get("complexity"),
                "retry_count": task.retry_count,
            }
            for task in pool.list_tasks(status="pending", limit=20)
        ]
        return _emit(
            {
                "status": "LISTED",
                "count": len(rows),
                "pending": rows,
                "next_step": (
                    port_prefix(pool)
                    + " start --task-id 【从上面挑一个 task_id】 --owner 【你的 worker 名】"
                    if rows
                    else "池里没有可领任务：向结构治理窗报告无活可领，不要自建任务面，也不要重建已在池里的同类任务"
                ),
            }
        )

    if args.command == "show":
        return _emit(describe_task_for_worker(_pool(args), args.task_id))

    if args.command == "recover":
        pool = _pool(args)
        return _emit(recover_worker_leases(pool, owner=args.owner, task_id=args.task_id))

    if args.command == "reclaim":
        pool = _pool(args)
        return _emit(reclaim_own_expired_lease(pool, args.task_id, actor=args.actor))

    if args.command == "start":
        pool = _pool(args)
        # Pass the repo root so the lane layer can record what this start does
        # NOT claim. Without it, `ace_start` cannot build a registry and a start
        # holding no file region stays invisible, which is exactly the silence
        # the lane convention exists to remove. The owner still starts: an
        # undeclared region is recorded, never refused.
        receipt = ace_start(pool, args.task_id, args.owner, lease_seconds=args.lease,
                            base_dir=str(REPO_ROOT))
        # A weak worker that has just been handed credentials still has to guess
        # how to spend them.  The receipt says the one next line instead, so the
        # claim -> render chain never depends on the worker remembering a format.
        if receipt.get("status") == "STARTED" and receipt.get("claim_id") and receipt.get("fencing_token") is not None:
            receipt = dict(
                receipt,
                next_step=port_prefix(pool)
                + f" render --task-id {args.task_id} --claim {receipt['claim_id']} --token {receipt['fencing_token']}",
            )
        return _emit(receipt)

    if args.command == "render":
        pool = _pool(args)
        return _emit(render_task_capsule(pool, args.task_id, **_credentials(args)))

    if args.command == "renew":
        pool = _pool(args)
        task = pool.load_task(args.task_id)
        if task is None:
            return _emit({"status": "REFUSED", "reason": "task_not_found", "task_id": args.task_id, "runtime_mutation": False})
        renewed = pool.renew_lease(args.task_id, args.owner, args.claim, lease_seconds=args.lease, fencing_token=args.token)
        if renewed is None:
            return _emit(
                {
                    "status": "REFUSED",
                    "reason": "renew_rejected_owner_claim_or_expired",
                    "task_id": args.task_id,
                    "runtime_mutation": False,
                }
            )
        return _emit(
            {
                "status": "RENEWED",
                "task_id": args.task_id,
                "claim_id": renewed.claim_id,
                "fencing_token": renewed.fencing_token,
                "lease_expires_at": renewed.lease_expires_at,
                "runtime_mutation": True,
            }
        )

    if args.command == "submit":
        pool = _pool(args)
        if bool(args.payload_file) == bool(args.payload):
            return _emit(
                {
                    "status": "REFUSED",
                    "reason": "submit_requires_exactly_one_of_payload_file_or_payload",
                    "task_id": args.task_id,
                    "runtime_mutation": False,
                }
            )
        try:
            raw = (
                Path(args.payload_file).expanduser().read_text(encoding="utf-8")
                if args.payload_file
                else args.payload
            )
            payload = json.loads(raw)
        except (OSError, ValueError) as error:
            # A weak worker cannot debug a parser exception.  Point at the exact
            # character position and name the file so one edit fixes it.
            detail = {"error_type": type(error).__name__, "message": str(error)[:300]}
            line = getattr(error, "lineno", None)
            column = getattr(error, "colno", None)
            position = getattr(error, "pos", None)
            if line is not None:
                detail.update({"line": line, "column": column, "character_offset": position})
                try:
                    offending = raw.splitlines()[line - 1]
                    detail["offending_line"] = offending[:200]
                    detail["caret"] = (" " * max(0, int(column or 1) - 1)) + "^"
                except (NameError, IndexError, TypeError, ValueError):
                    pass
            detail["fix_hint"] = (
                "payload 必须是单个 JSON object；用 --payload-file 指向一个 UTF-8 文件最稳，"
                "注意字符串结尾的引号与逗号"
            )
            return _emit(
                {
                    "status": "REFUSED",
                    "reason": f"payload_unreadable:{type(error).__name__}",
                    "task_id": args.task_id,
                    "detail": detail,
                    "runtime_mutation": False,
                }
            )
        if not isinstance(payload, dict):
            return _emit(
                {
                    "status": "REFUSED",
                    "reason": f"payload_must_be_json_object_not_{type(payload).__name__}",
                    "task_id": args.task_id,
                    "runtime_mutation": False,
                }
            )
        return _emit(
            submit_task_capsule_result(
                pool,
                args.task_id,
                actor=args.actor,
                payload=payload,
                seen_capsule_hash=args.capsule_hash,
                **_credentials(args),
            )
        )

    # fail
    pool = _pool(args)
    if args.failure_type not in FAILURE_TYPES:
        return _emit(
            {
                "status": "REFUSED",
                "reason": f"capsule_failure_type_unknown:{args.failure_type!r}",
                "task_id": args.task_id,
                "allowed_failure_types": list(FAILURE_TYPES),
                "recovery_hint": (
                    "选一个既有类型：retryable=会重试 / permanent=进 graveyard / "
                    "manual_gate 或 external_condition=进 blocked。"
                    "未知类型若放行会被池当成 retryable 重新排队，等于把「这条做不动了」写成「等会儿再来」"
                ),
                "runtime_mutation": False,
            }
        )
    # ``fail_task`` is a write port the pool does not fence: an old claim could
    # move a task another worker is holding.  Run the same authority ruler the
    # read side uses before saving, so one rule keeps one enforcement point.
    gate = check_capsule_authority(pool, args.task_id, **_credentials(args))
    if gate.get("status") != "AUTHORIZED":
        return _emit({**gate, "runtime_mutation": False})
    task = pool.load_task(args.task_id)
    if task is None:
        return _emit({"status": "REFUSED", "reason": "task_not_found", "task_id": args.task_id, "runtime_mutation": False})
    moved = pool.fail_task(args.task_id, args.reason, actor=args.actor, failure_type=args.failure_type)
    if moved is None:
        return _emit(
            {
                "status": "REFUSED",
                "reason": "fail_task_rejected",
                "task_id": args.task_id,
                "runtime_mutation": False,
            }
        )
    return _emit(
        {
            "status": "FAILED_RECORDED",
            "task_id": args.task_id,
            "failure_type": args.failure_type,
            "stored_status": moved.status,
            "retry_count": moved.retry_count,
            "retry_after": moved.retry_after,
            "runtime_mutation": True,
        }
    )


if __name__ == "__main__":
    raise SystemExit(main())
