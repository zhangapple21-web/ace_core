"""
OpenAI 兼容提供商适配器

所有 OpenAI 兼容的 API（NIM、GitHub Models、API易、OneAPI、SambaNova 等）
都可以用这个适配器。

只在必要时创建特化适配器。
"""

import json
import time
import urllib.request
import urllib.error
import uuid
from typing import Dict, List, Any, Optional

from core.oneapi_model_catalog import OneAPIModelCatalog
from core.execution_contract import govern_model_messages
from core.mirror_constitution import validate_data_boundary

from . import BaseProvider


class OpenAICompatibleProvider(BaseProvider):
    """
    OpenAI 兼容提供商

    只要是 OpenAI Chat Completions 格式的 API 都能用。
    用 urllib 实现，不依赖第三方库。
    """

    provider_name = "openai_compatible"

    def __init__(self, api_key: str, base_url: str, provider_name: str = "", **kwargs):
        super().__init__(api_key, base_url, **kwargs)
        if provider_name:
            self.provider_name = provider_name

    def chat(
        self,
        messages: List[Dict[str, str]],
        model: str = "",
        temperature: float = 0.7,
        max_tokens: int = 1024,
        timeout: int = 60,
        extra_headers: Dict = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """发送聊天请求"""
        start_time = time.time()
        result = {
            "success": False,
            "content": "",
            "model": model,
            "usage": {},
            "error": "",
            "latency_ms": 0,
            "provider": self.provider_name,
        }

        if not model:
            result["error"] = "model is required"
            return result

        boundary = validate_data_boundary(
            kwargs.pop("data_boundary", None),
            target="MODEL_CONTEXT",
            payload={"messages": messages},
        )
        if not boundary["valid"]:
            result["error"] = "DATA_BOUNDARY_BLOCKED:" + ",".join(boundary["errors"])
            result["governance"] = {
                "selected_route_state": "DATA_BOUNDARY_BLOCKED",
                "data_class": boundary.get("data_class"),
                "target": boundary.get("target"),
            }
            return result

        try:
            messages = govern_model_messages(
                messages,
                task_type=str(kwargs.pop("governance_task_type", "model_call")),
                task_id=str(kwargs.pop("governance_task_id", "")),
                role="openai_compatible_provider",
            )
        except RuntimeError as error:
            if str(error).startswith("ACE_CONSTITUTION_HIERARCHY_INVALID:"):
                result["error"] = "constitution hierarchy invalid; model call blocked"
                result["governance"] = {"selected_route_state": "CONSTITUTION_HIERARCHY_BLOCKED"}
                return result
            result["error"] = "constitution precedence unresolved; model call blocked"
            result["governance"] = {"selected_route_state": "CONSTITUTION_PRECEDENCE_BLOCKED"}
            return result

        try:
            payload = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            # 传递额外参数
            for k in ["top_p", "frequency_penalty", "presence_penalty", "stream", "thinking", "reasoning_effort"]:
                if k in kwargs:
                    payload[k] = kwargs[k]

            data = json.dumps(payload).encode("utf-8")

            req = urllib.request.Request(
                self._chat_completions_url(),
                data=data,
                headers=self._build_headers(extra_headers),
                method="POST",
            )

            with urllib.request.urlopen(req, timeout=timeout) as resp:
                resp_body = resp.read().decode("utf-8")
                resp_data = json.loads(resp_body)

                if resp_data.get("error"):
                    result["error"] = str(resp_data["error"])
                else:
                    choices = resp_data.get("choices", [])
                    if choices:
                        msg = choices[0].get("message", {})
                        result["content"] = self._message_text(msg)
                        result["model"] = resp_data.get("model", model)
                        # Preserve the provider's actual claim separately from
                        # the compatibility fallback above. An absent model
                        # label must not become route identity evidence.
                        result["reported_model"] = resp_data.get("model")
                        result["tool_call_present"] = bool(
                            msg.get("tool_calls") or msg.get("function_call")
                            or choices[0].get("finish_reason") in {"tool_calls", "function_call"}
                        ) if isinstance(msg, dict) else True
                        result["usage"] = resp_data.get("usage", {})
                        if result["content"].strip():
                            result["success"] = True
                        else:
                            result["error"] = "empty content in response"
                    else:
                        result["error"] = "no choices in response"

        except urllib.error.HTTPError as e:
            try:
                err_body = e.read().decode("utf-8", errors="replace")
                err_data = json.loads(err_body)
                result["error"] = err_data.get("error", {}).get("message", str(e))
            except Exception:
                result["error"] = f"HTTP {e.code}: {e.reason}"
        except urllib.error.URLError as e:
            result["error"] = f"URL Error: {e.reason}"
        except json.JSONDecodeError as e:
            result["error"] = f"JSON decode error: {e}"
        except Exception as e:
            result["error"] = str(e)

        result["latency_ms"] = int((time.time() - start_time) * 1000)
        return result

    def list_models(self) -> List[str]:
        """列出可用模型（可选实现）"""
        models_url = f"{self.base_url}/models"
        try:
            req = urllib.request.Request(
                models_url,
                headers=self._build_headers(),
                method="GET",
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return [m.get("id", "") for m in data.get("data", [])]
        except Exception:
            return []

    @staticmethod
    def _message_text(msg: Dict[str, Any]) -> str:
        content = msg.get("content", "") if isinstance(msg, dict) else ""
        return content if isinstance(content, str) else ""


class ShenwenProvider(OpenAICompatibleProvider):
    provider_name = "shenwen"

    def __init__(self, api_key: str, base_url: str = "https://api.shenwenai.com/v1", **kwargs):
        super().__init__(api_key, base_url, provider_name="shenwen", **kwargs)


class ShenwenGrokProvider(OpenAICompatibleProvider):
    """Shenwen Grok Heavy channel (separate key/entitlement)."""
    provider_name = "shenwen_grok"

    def __init__(self, api_key: str, base_url: str = "https://api.shenwenai.com/v1", **kwargs):
        super().__init__(api_key, base_url, provider_name="shenwen_grok", **kwargs)


class ShenwenDs41Provider(OpenAICompatibleProvider):
    """Shenwen DeepSeek V4.1 Flash channel (separate key/entitlement)."""
    provider_name = "shenwen_ds41"

    def __init__(self, api_key: str, base_url: str = "https://api.shenwenai.com/v1", **kwargs):
        super().__init__(api_key, base_url, provider_name="shenwen_ds41", **kwargs)

    @staticmethod
    def _message_text(msg: Dict[str, Any]) -> str:
        # Shenwen's DS41 channel often fills reasoning_content first and
        # may return content=null when the token budget is tight.  Do not
        # send thinking=disabled here: the gateway accepts it but then
        # returns empty content.  Use the reasoning text as a last-resort
        # worker answer so long labor does not fail closed.
        content = OpenAICompatibleProvider._message_text(msg)
        if content.strip():
            return content
        reasoning = msg.get("reasoning_content") if isinstance(msg, dict) else ""
        return reasoning if isinstance(reasoning, str) else ""


class ShenwenImagesProvider(OpenAICompatibleProvider):
    provider_name = "shenwen_images"

    def __init__(self, api_key: str, base_url: str = "https://api.shenwenai.com/v1", **kwargs):
        super().__init__(api_key, base_url, provider_name="shenwen_images", **kwargs)

    def generate_image(
        self,
        prompt: str,
        model: str = "gpt-image-2",
        n: int = 1,
        size: str = "1024x1024",
        quality: str = "medium",
        timeout: int = 900,
        idempotency_key: str = "",
        **kwargs,
    ) -> Dict[str, Any]:
        start_time = time.time()
        result = {
            "success": False,
            "images": [],
            "model": model,
            "usage": {},
            "error": "",
            "latency_ms": 0,
            "provider": self.provider_name,
        }

        if not prompt:
            result["error"] = "prompt is required"
            return result
        if not 1 <= n <= 5:
            result["error"] = "n must be between 1 and 5"
            return result

        boundary = validate_data_boundary(
            kwargs.pop("data_boundary", None), target="MODEL_CONTEXT", payload=prompt
        )
        if not boundary["valid"]:
            result["error"] = "DATA_BOUNDARY_BLOCKED:" + ",".join(boundary["errors"])
            result["governance"] = {
                "selected_route_state": "DATA_BOUNDARY_BLOCKED",
                "data_class": boundary.get("data_class"),
                "target": boundary.get("target"),
            }
            return result

        try:
            payload = {
                "model": model,
                "prompt": prompt,
                "n": n,
                "size": size,
                "quality": quality,
            }
            for key in [
                "background",
                "output_format",
                "output_compression",
                "moderation",
                "partial_images",
                "response_format",
                "stream",
                "user",
            ]:
                if key in kwargs:
                    payload[key] = kwargs[key]

            headers = self._build_headers({
                "Idempotency-Key": idempotency_key or str(uuid.uuid4()),
            })
            req = urllib.request.Request(
                f"{self.base_url}/images/generations",
                data=json.dumps(payload).encode("utf-8"),
                headers=headers,
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                response = json.loads(resp.read().decode("utf-8"))

            if response.get("error"):
                result["error"] = str(response["error"])
            else:
                result["images"] = response.get("data", [])
                result["model"] = response.get("model", model)
                result["usage"] = response.get("usage", {})
                result["success"] = bool(result["images"])
                if not result["success"]:
                    result["error"] = "no images in response"
        except urllib.error.HTTPError as e:
            try:
                error_data = json.loads(e.read().decode("utf-8", errors="replace"))
                error = error_data.get("error", {})
                result["error"] = error.get("message", str(error)) if isinstance(error, dict) else str(error)
            except Exception:
                result["error"] = f"HTTP {e.code}: {e.reason}"
        except urllib.error.URLError as e:
            result["error"] = f"URL Error: {e.reason}"
        except json.JSONDecodeError as e:
            result["error"] = f"JSON decode error: {e}"
        except Exception as e:
            result["error"] = str(e)

        result["latency_ms"] = int((time.time() - start_time) * 1000)
        return result


class NIMProvider(OpenAICompatibleProvider):
    """NVIDIA NIM 提供商"""

    provider_name = "nim"

    def __init__(self, api_key: str, base_url: str = "https://integrate.api.nvidia.com/v1", **kwargs):
        super().__init__(api_key, base_url, provider_name="nim", **kwargs)


class GitHubModelsProvider(OpenAICompatibleProvider):
    """GitHub Models 提供商"""

    provider_name = "github_models"

    def __init__(self, api_key: str, base_url: str = "https://models.inference.ai.azure.com", **kwargs):
        super().__init__(api_key, base_url, provider_name="github_models", **kwargs)


class GLMProvider(OpenAICompatibleProvider):
    """智谱 GLM 提供商"""

    provider_name = "glm"

    def __init__(self, api_key: str, base_url: str = "https://open.bigmodel.cn/api/paas/v4", **kwargs):
        super().__init__(api_key, base_url, provider_name="glm", **kwargs)


class APIYiProvider(OpenAICompatibleProvider):
    """API易 提供商（含 Gemini 中转）"""

    provider_name = "apiyi"

    def __init__(self, api_key: str, base_url: str = "https://api.apiyi.com", **kwargs):
        super().__init__(api_key, base_url, provider_name="apiyi", **kwargs)

    def _chat_completions_url(self) -> str:
        return f"{self.base_url}/v1/chat/completions"


class SambaNovaProvider(OpenAICompatibleProvider):
    """SambaNova 提供商"""

    provider_name = "sambanova"

    def __init__(self, api_key: str, base_url: str = "https://api.sambanova.ai/v1", **kwargs):
        super().__init__(api_key, base_url, provider_name="sambanova", **kwargs)


class OneAPIProvider(OpenAICompatibleProvider):
    """OneAPI 提供商"""

    provider_name = "oneapi"

    def __init__(self, api_key: str, base_url: str = "http://localhost:3000/v1", **kwargs):
        super().__init__(api_key, base_url, provider_name="oneapi", **kwargs)
        self._model_catalog = OneAPIModelCatalog()

    def chat(
        self,
        messages: List[Dict[str, str]],
        model: str = "",
        temperature: float = 0.7,
        max_tokens: int = 1024,
        timeout: int = 60,
        extra_headers: Dict = None,
        **kwargs,
    ) -> Dict[str, Any]:
        error = self._model_catalog.validate(self.base_url, self.api_key, model, timeout)
        if error:
            return {
                "success": False,
                "content": "",
                "model": model,
                "usage": {},
                "error": error,
                "latency_ms": 0,
                "provider": self.provider_name,
            }
        return super().chat(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout,
            extra_headers=extra_headers,
            **kwargs,
        )
