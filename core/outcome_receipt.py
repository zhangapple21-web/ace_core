"""Outcome receipts: keep executed work separate from verified results.

The recorder is intentionally unable to infer success from a model response or
an archive transition.  It can stage a task for later verification and accepts
a VERIFIED receipt only when an independent verifier supplies concrete refs.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from typing import Any, Dict, List, Optional


class OutcomeReceiptRecorder:
    PENDING = "PENDING_EXTERNAL_VERIFICATION"
    VERIFIED = "VERIFIED"

    @staticmethod
    def _text(value: Any) -> str:
        return str(value or "").strip()

    @staticmethod
    def _hash(value: Any) -> str:
        return hashlib.sha256(
            json.dumps(value, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
        ).hexdigest()

    @classmethod
    def _evidence_refs(cls, task: Any) -> List[str]:
        refs: List[str] = []
        for item in getattr(task, "evidence", []) or []:
            if not isinstance(item, dict):
                continue
            ref = cls._text(item.get("source_ref") or item.get("source"))
            if ref and ref not in refs:
                refs.append(ref)
        return refs

    @staticmethod
    def _valid_proof_fields(receipt: Any) -> bool:
        """Validate evidence shape, not the real-world independence of sources."""
        if not isinstance(receipt, dict):
            return False
        refs = receipt.get("evidence_refs")
        groups = receipt.get("independent_evidence_groups")
        if not isinstance(refs, list) or not all(isinstance(ref, str) and ref.strip() for ref in refs):
            return False
        distinct = {ref.strip() for ref in refs}
        return (
            type(groups) is int and 2 <= groups <= len(distinct)
            and all(isinstance(receipt.get(key), str) and receipt[key].strip()
                    for key in ("verifier", "verified_at", "result_ref", "verification_ref"))
        )

    @classmethod
    def current_verified_receipt(cls, task: Any) -> Optional[Dict[str, Any]]:
        """Only current, result-bound proof may count as new learning.

        Historical receipts remain intact. This checks structural binding,
        never establishes that a caller is an authenticated verifier.
        """
        outputs = getattr(task, "outputs", None)
        receipt = outputs.get("verified_outcome_receipt") if isinstance(outputs, dict) else None
        result = getattr(task, "result", None)
        if (
            not cls._valid_proof_fields(receipt)
            or receipt.get("status") != cls.VERIFIED
            or receipt.get("task_id") != getattr(task, "task_id", None)
            or result is None
            or receipt.get("result_sha256") != cls._hash(result)
        ):
            return None
        return receipt

    def stage(self, task: Any) -> Dict[str, Any]:
        """Create a pending, non-promotional receipt after archival work."""
        outputs = task.outputs if isinstance(getattr(task, "outputs", None), dict) else {}
        existing = self.current_verified_receipt(task)
        if existing is not None:
            return existing
        admission = outputs.get("admission", {})
        if not isinstance(admission, dict):
            admission = {}
        receipt = {
            "schema_version": 1,
            "status": self.PENDING,
            "task_id": task.task_id,
            "staged_at": datetime.now().isoformat(),
            "research_question": self._text(task.hypothesis or task.title),
            "expected_result": self._text(admission.get("expected_result")),
            "verification_method": self._text(admission.get("verification_method")),
            "source_evidence_refs": self._evidence_refs(task),
            "result_present": getattr(task, "result", None) is not None,
            "result_sha256": self._hash(getattr(task, "result", None)),
            "missing": [
                "independent verification evidence",
                "result_ref",
                "verification_ref",
            ],
            "production_integration": False,
        }
        outputs["outcome_receipt"] = receipt
        task.outputs = outputs
        return receipt

    def verify(
        self,
        task: Any,
        *,
        result_ref: str,
        verification_ref: str,
        evidence_refs: List[str],
        independent_evidence_groups: int,
        verifier: str,
        verified_at: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Attach a verified receipt; caller supplies all non-inferable proof."""
        stamp = verified_at or datetime.now().isoformat()
        if not self._valid_proof_fields({
            "result_ref": result_ref, "verification_ref": verification_ref,
            "verifier": verifier, "verified_at": stamp, "evidence_refs": evidence_refs,
            "independent_evidence_groups": independent_evidence_groups,
        }):
            raise ValueError("independent_evidence_required")
        clean_refs = list(dict.fromkeys(ref.strip() for ref in evidence_refs))
        receipt = {
            "schema_version": 1,
            "status": self.VERIFIED,
            "task_id": task.task_id,
            "verified_at": stamp,
            "verifier": self._text(verifier),
            "result_ref": self._text(result_ref),
            "verification_ref": self._text(verification_ref),
            # Bind the verified receipt to the current result snapshot. This
            # is integrity evidence, not proof that the verifier was correct.
            "result_sha256": self._hash(getattr(task, "result", None)),
            "evidence_refs": clean_refs,
            "independent_evidence_groups": int(independent_evidence_groups),
            "production_integration": False,
        }
        outputs = task.outputs if isinstance(getattr(task, "outputs", None), dict) else {}
        outputs["verified_outcome_receipt"] = receipt
        task.outputs = outputs
        return receipt
