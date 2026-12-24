"""Old does not mean obsolete: only explicitly time-bounded memory expires."""
from core.memory_gateway import MemoryGateway
from core.ruin_smelter import memory_envelope_compat, should_retrieve
from ops.test_memory_index_recovery import _index


def test_legacy_long_term_retrievable_without_inventing_a_ttl(tmp_path):
    idx = _index(tmp_path)
    gateway = MemoryGateway(idx)
    keep = gateway.add(title="standing preference", content="durable", source="user")
    expire = gateway.add(title="temporary test", content="transient", source="system")
    audit = gateway.add(title="failure lesson", content="audit", source="validator")
    for e in idx._index:
        e["created_at"] = "2020-01-01T00:00:00+00:00"
        if e["id"] == expire:
            e["retention_days"] = 7
        if e["id"] == audit:
            e["retention_days"] = 7
            e["audit_preserve"] = True
    idx._save()
    before = idx.index_file.read_bytes()
    assert {row["id"] for row in gateway.search()} == {keep, audit}
    assert idx.index_file.read_bytes() == before
    assert len(idx._index) == 3


def test_compat_never_creates_ttl_or_cancels_explicit_audit():
    old = {"created_at":"2020-01-01T00:00:00+00:00", "audit_preserve": True}
    adapted = memory_envelope_compat(old)
    assert adapted["audit_preserve"] is True
    assert adapted.get("retention_days") is None
    assert should_retrieve(adapted, "2026-12-23T00:00:00+00:00")
    assert should_retrieve({"created_at": old["created_at"]}, "2026-12-23T00:00:00+00:00")
