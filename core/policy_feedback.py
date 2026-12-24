import hashlib
import json
import re
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from core.outcome_receipt import OutcomeReceiptRecorder


class PolicyCardStore:
    SCHEMA_VERSION = 2
    REUSE_CLASSES = frozenset({"PUBLIC", "CAPABILITY", "STRUCTURE"})
    MAX_SOURCE_CHECKS = 8

    def __init__(self, data_dir: Any):
        self.data_dir = Path(data_dir)
        self.cards_path = self.data_dir / "policy_cards.json"

    @staticmethod
    def _text(value: Any) -> str:
        return str(value or "").strip()

    @staticmethod
    def _tokens(*values: Any) -> List[str]:
        tokens: List[str] = []
        for value in values:
            text = str(value or "").lower()
            for token in re.findall(r"[a-z0-9_]+", text):
                if len(token) > 2 and token not in tokens:
                    tokens.append(token)
            for sequence in re.findall(r"[\u4e00-\u9fff]+", text):
                for size in range(2, min(4, len(sequence)) + 1):
                    for start in range(len(sequence) - size + 1):
                        token = sequence[start:start + size]
                        if token not in tokens:
                            tokens.append(token)
        return tokens

    @classmethod
    def _card_id(cls, task_id: str, receipt: Dict[str, Any]) -> str:
        canonical = json.dumps(
            {
                "schema_version": cls.SCHEMA_VERSION,
                "task_id": task_id,
                "receipt": receipt,
            },
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )
        return "POL-" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]

    def _load(self, *, strict: bool = False) -> List[Dict[str, Any]]:
        try:
            value = json.loads(self.cards_path.read_text(encoding="utf-8"))
            if (not isinstance(value, dict) or value.get("schema_version") not in (1, self.SCHEMA_VERSION)
                    or not isinstance(value.get("cards"), list) or not all(isinstance(card, dict) for card in value["cards"])):
                raise ValueError("invalid_policy_card_history")
        except FileNotFoundError:
            return []
        except (OSError, ValueError, UnicodeError):
            if strict:
                raise
            return []
        return value["cards"]

    def _save(self, cards: List[Dict[str, Any]]) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        temporary = self.cards_path.with_suffix(".tmp")
        temporary.write_text(
            json.dumps(
                {"schema_version": self.SCHEMA_VERSION, "cards": cards},
                ensure_ascii=False,
                indent=2,
            ) + "\n",
            encoding="utf-8",
        )
        temporary.replace(self.cards_path)

    @classmethod
    def _eligible_receipt(cls, receipt: Any) -> Optional[Dict[str, Any]]:
        if not isinstance(receipt, dict) or receipt.get("status") != "VERIFIED":
            return None
        raw_refs = receipt.get("evidence_refs")
        if not isinstance(raw_refs, list):
            return None
        refs = list(dict.fromkeys(ref.strip() for ref in raw_refs if isinstance(ref, str) and ref.strip()))
        try:
            groups = int(receipt.get("independent_evidence_groups", 0))
        except (TypeError, ValueError, OverflowError):
            groups = 0
        if len(refs) < 2 or groups < 2:
            return None
        if not all(cls._text(receipt.get(key)) for key in ("result_ref", "verification_ref", "verified_at", "verifier")):
            return None
        return {**receipt, "evidence_refs": refs, "independent_evidence_groups": groups}

    def _build_card(self, task: Any) -> Optional[Dict[str, Any]]:
        """Derive a local research hint from current, result-bound evidence."""
        if getattr(task, "data_class", None) not in self.REUSE_CLASSES:
            return None
        if getattr(task, "status", None) in {"blocked", "rejected", "graveyard"}:
            return None
        outputs = getattr(task, "outputs", None)
        receipt = self._eligible_receipt(
            outputs.get("verified_outcome_receipt") if isinstance(outputs, dict) else None
        )
        if receipt is None:
            return None
        task_id = self._text(getattr(task, "task_id", ""))
        if not task_id:
            return None
        if self._text(receipt.get("task_id")) != task_id:
            return None
        if not re.fullmatch(r"RQ-[A-Za-z0-9_-]{1,120}", task_id):
            return None
        if getattr(task, "result", None) is None or receipt.get("result_sha256") != OutcomeReceiptRecorder._hash(task.result):
            return None
        if outputs.get("terminal_non_convergent"):
            return None
        title = self._text(getattr(task, "title", ""))
        hypothesis = self._text(getattr(task, "hypothesis", ""))
        tags = [self._text(tag) for tag in getattr(task, "tags", []) if self._text(tag)]
        card_id = self._card_id(task_id, receipt)
        card = {
            "schema_version": self.SCHEMA_VERSION,
            "card_id": card_id,
            "status": "active",
            "source_receipt": task_id,
            "source_task_id": task_id,
            "source_result_sha256": receipt["result_sha256"],
            "source_context_sha256": OutcomeReceiptRecorder._hash([title, hypothesis, tags, task.data_class]),
            "data_class": task.data_class,
            "context_signature": " ".join(self._tokens(title, hypothesis, tags)),
            "action": f"research:{title.lower()}",
            "outcome": self._text(getattr(task, "result", "")),
            "evidence_refs": receipt["evidence_refs"],
            "independent_evidence_groups": receipt["independent_evidence_groups"],
            "applicability": tags,
            "failure_conditions": ["requires matching task context", "requires future independent verification"],
            "source_result_ref": receipt["result_ref"],
            "source_verification_ref": receipt["verification_ref"],
            "verified_at": self._text(receipt.get("verified_at")),
        }
        return card

    def project(self, task: Any) -> Optional[Dict[str, Any]]:
        card = self._build_card(task)
        if card is None:
            return None
        card_id = card["card_id"]
        cards = self._load(strict=True)
        for existing in cards:
            if isinstance(existing, dict) and existing.get("card_id") == card_id:
                return existing
        cards.append(card)
        self._save(cards)
        return card

    def list_cards(self) -> List[Dict[str, Any]]:
        """List stored records for projection dedup, not current reuse eligibility."""
        return [dict(card) for card in self._load() if isinstance(card, dict) and card.get("status") == "active"]

    def rank_candidates(self, task: Any, candidates: List[Dict[str, Any]], *,
                        source_task_loader: Optional[Callable[[str], Any]] = None) -> List[Dict[str, Any]]:
        """A policy card is a revocable suggestion, never evidence of a new claim.

        Read the current source task once per relevant source, not the whole task
        archive. Legacy unbound cards remain historical but cannot rank work.
        """
        context = set(self._tokens(getattr(task, "title", ""), getattr(task, "hypothesis", ""),
                                   getattr(task, "tags", [])))
        candidate_tokens = [
            set(self._tokens(candidate.get("hypothesis", ""), candidate.get("keywords", [])))
            for candidate in candidates
        ]
        relevant = []
        target_class = getattr(task, "data_class", None)
        if source_task_loader is not None and target_class in self.REUSE_CLASSES:
            for card in self.list_cards():
                task_id = card.get("source_task_id")
                if (card.get("schema_version") != self.SCHEMA_VERSION
                        or card.get("data_class") != target_class
                        or not isinstance(task_id, str) or not re.fullmatch(r"RQ-[A-Za-z0-9_-]{1,120}", task_id)
                        or task_id == getattr(task, "task_id", None)):
                    continue
                tokens = set(self._tokens(card.get("context_signature", ""), card.get("applicability", [])))
                if context & tokens and any(tokens & values for values in candidate_tokens):
                    relevant.append((card, tokens))

        # Do not silently pick a partially validated subset on excess fanout.
        ids = list(dict.fromkeys(card["source_task_id"] for card, _ in relevant))
        current = {}
        if len(ids) <= self.MAX_SOURCE_CHECKS:
            for task_id in ids:
                try:
                    current[task_id] = self._build_card(source_task_loader(task_id))
                except (OSError, ValueError, TypeError, KeyError, OverflowError):
                    current[task_id] = None

        ranked = []
        for index, candidate in enumerate(candidates):
            value = dict(candidate)
            value.pop("policy_feedback", None)
            matches = []
            seen = set()
            for card, tokens in relevant:
                if (current.get(card["source_task_id"]) == card
                        and candidate_tokens[index] & tokens and card["card_id"] not in seen):
                    seen.add(card["card_id"])
                    matches.append({
                        "card_id": card["card_id"],
                        "source_receipt": card["source_receipt"],
                        "evidence_refs": list(card["evidence_refs"]),
                        "applicability": "REVIEW_IN_CURRENT_CONTEXT",
                    })
            if matches:
                value["policy_feedback"] = matches
            ranked.append((value, index))
        ranked.sort(key=lambda item: (
            0 if item[0].get("policy_feedback") else 1,
            -float(item[0].get("confidence", 0.0)),
            item[1],
        ))
        return [candidate for candidate, _ in ranked]
