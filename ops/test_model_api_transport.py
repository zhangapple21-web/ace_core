"""Exercise the real MinerPool routing entry without external model calls."""
import pytest

from core.miner_pool.miner_pool import MinerPool
from core.miner_pool.model_router import ModelSpec
from core.miner_pool.providers.openai_compatible import OpenAICompatibleProvider
from core.miner_pool.providers.opencode_cli import OpenCodeCliProvider


class ApiDouble(OpenAICompatibleProvider):
    def __init__(self, url, *, fails=False):
        super().__init__("fixture", url)
        self.calls = 0
        self.fails = fails

    def chat(self, **kwargs):
        self.calls += 1
        if self.fails:
            return {"success": False, "error": "timeout"}
        return {"success": True, "content": "ok", "model": kwargs["model"],
                "reported_model": kwargs["model"], "tool_call_present": False}


class AgentDouble(OpenCodeCliProvider):
    def __init__(self):
        super().__init__(base_url="http://localhost:3001/v1")
        self.calls = 0

    def chat(self, **kwargs):
        self.calls += 1
        return {"success": True, "content": "agent ran"}


def pool_of(**providers):
    pool = MinerPool()
    pool._providers = providers
    pool._router.set_available_providers(list(providers))
    pool._initialized = True
    return pool


def chat(pool, pins, **extra):
    return pool.chat("synthesis", [{"role": "user", "content": "Synthetic question"}],
                     data_boundary={"data_class": "PUBLIC"},
                     model_api_route_pins=pins, **extra)


def test_api_only_skips_agent_and_agent_relay_even_if_named_in_pins():
    agent = AgentDouble()
    relay = ApiDouble("http://localhost:3000/v1")
    direct = ApiDouble("https://example.invalid/v1")
    pool = pool_of(oneapi_free=relay, opencode_cli=agent, glm=direct)
    result = chat(pool, {"oneapi_free:muse-spark-1.3-contributor-free": relay.base_url,
                         "opencode_cli:muse-spark-1.3-contributor-free": agent.base_url,
                         "glm:glm-4-flash": direct.base_url})
    assert result["success"] and result["provider"] == "glm"
    assert agent.calls == relay.calls == 0
    assert direct.calls == 1
    assert result["routing"]["transport_policy"] == "PINNED_MODEL_API"
    assert result["attempts"][0]["transport_kind"] == "MODEL_API_ADAPTER"


def test_retry_never_escapes_preapproved_models(monkeypatch):
    monkeypatch.setattr("core.miner_pool.miner_pool.time.sleep", lambda _: None)
    agent = AgentDouble()
    direct = ApiDouble("https://example.invalid/v1", fails=True)
    backup = ApiDouble("https://backup.invalid/v1")
    pool = pool_of(opencode_cli=agent, glm=direct, nim=backup)
    result = chat(pool, {"glm:glm-4-flash": direct.base_url}, max_retries=4)
    assert not result["success"]
    assert direct.calls == 2 and agent.calls == backup.calls == 0


@pytest.mark.parametrize("pins", [{}, {"glm:glm-4-flash": "https://else.invalid/v1"},
                                  {"glm:glm-4-flash": "https://a:b@example.invalid/v1"},
                                  {"glm:glm-4-flash": None}, []])
def test_invalid_or_stale_pins_fail_without_call(pins):
    direct = ApiDouble("https://example.invalid/v1")
    result = chat(pool_of(glm=direct), pins)
    assert not result["success"]
    assert direct.calls == 0


def test_explicit_agent_pin_cannot_bypass_boundary():
    agent = AgentDouble()
    pool = pool_of(opencode_cli=agent)
    model = "opencode_cli:muse-spark-1.3-contributor-free"
    result = chat(pool, {model: agent.base_url}, selected_spec=ModelSpec.from_id(model))
    assert not result["success"] and agent.calls == 0


def test_legacy_route_remains_but_agent_is_visible():
    agent = AgentDouble()
    result = chat(pool_of(opencode_cli=agent), None)
    assert result["success"] and agent.calls == 1
    assert result["attempts"][0]["transport_kind"] == "AGENT_EXECUTOR"


@pytest.mark.parametrize("reported,tool_calls,expected", [
    ("glm-4-flash", [], True),
    ("another-model", [], False),
    (None, [], False),
    ("glm-4-flash", [{"id": "fixture-tool"}], False),
])
def test_real_adapter_disallows_silent_substitution_and_tool_returns(monkeypatch, reported, tool_calls, expected):
    import io
    import json

    calls = []
    def urlopen(request, timeout):
        calls.append(json.loads(request.data))
        response = {"choices": [{"message": {"content": "test", "tool_calls": tool_calls}}]}
        if reported is not None:
            response["model"] = reported
        return io.BytesIO(json.dumps(response).encode())

    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    provider = OpenAICompatibleProvider("fixture", "https://model.invalid/v1")
    result = chat(pool_of(glm=provider), {"glm:glm-4-flash": provider.base_url}, max_retries=1)
    assert len(calls) == 1 and calls[0]["model"] == "glm-4-flash"
    assert result["success"] is expected
    if not expected:
        assert not result["content"]


def test_two_approved_models_can_fallback(monkeypatch):
    monkeypatch.setattr("core.miner_pool.miner_pool.time.sleep", lambda _: None)
    first = ApiDouble("https://example.invalid/v1", fails=True)
    second = ApiDouble("https://backup.invalid/v1")
    pool = pool_of(glm=first, nim=second)
    result = chat(pool, {"glm:glm-4-flash": first.base_url,
                         "nim:nvidia/nemotron-3-ultra-550b-a55b": second.base_url}, max_retries=4)
    assert result["success"] and result["provider"] == "nim"
    assert first.calls == 2 and second.calls == 1
    assert len(result["routing"]["fallback_chain"]) == 2


def test_personal_data_is_still_blocked():
    direct = ApiDouble("https://example.invalid/v1")
    result = pool_of(glm=direct).chat("synthesis", [{"role": "user", "content": "private fixture"}],
                                    data_boundary={"data_class": "PRIVATE"},
                                    model_api_route_pins={"glm:glm-4-flash": direct.base_url})
    assert not result["success"] and direct.calls == 0


def test_pin_cannot_relabel_agent_adapter_as_direct():
    agent = AgentDouble()
    result = chat(pool_of(glm=agent), {"glm:glm-4-flash": agent.base_url})
    assert not result["success"] and agent.calls == 0


def test_pin_does_not_admit_unknown_model_through_selected_spec():
    direct = ApiDouble("https://example.invalid/v1")
    model = "glm:unregistered-model"
    result = chat(pool_of(glm=direct), {model: direct.base_url},
                  selected_spec=ModelSpec.from_id(model))
    assert not result["success"] and direct.calls == 0


def test_changed_endpoint_during_retry_stops_before_second_call(monkeypatch):
    direct = ApiDouble("https://example.invalid/v1", fails=True)
    monkeypatch.setattr("core.miner_pool.miner_pool.time.sleep",
                        lambda _: setattr(direct, "base_url", "https://changed.invalid/v1"))
    result = chat(pool_of(glm=direct), {"glm:glm-4-flash": direct.base_url}, max_retries=3)
    assert not result["success"] and direct.calls == 1
    assert result["routing"]["selected_route_state"] == "TRANSPORT_POLICY_BLOCKED"
