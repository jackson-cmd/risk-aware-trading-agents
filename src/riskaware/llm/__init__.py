"""Optional LLM review layer (off by default).

A bull analyst, a bear analyst and a risk judge read the structured evidence for
one buy candidate and return a bounded conviction adjustment and an optional
veto. The LLM never creates trades, never changes sizes or limits, and news
headlines reach it only as quoted, untrusted data.
"""

from __future__ import annotations

from ..config import LLMConfig
from .reviewer import LLMReviewer, LLMVerdict, ReviewRecord

OLLAMA_URL = "http://localhost:11434/v1"
CHOICES = ("openai", "ollama", "anthropic", "compat", "claude-cli", "codex-cli", "gemini-cli")
# the -cli choices use a logged-in subscription through its command-line tool; "default" = the tool's own default
DEFAULT_MODELS = {"openai": "gpt-5.6-luna", "ollama": "qwen2.5:3b", "anthropic": "claude-opus-5-5",
                  "claude-cli": "default", "codex-cli": "default", "gemini-cli": "default"}


def parse_choice(choice: str) -> tuple[str, str]:
    """'openai:gpt-5.6-luna' -> ('openai', 'gpt-5.6-luna'); 'ollama:qwen2.5:3b' -> ('ollama', 'qwen2.5:3b')."""
    kind, _, model = (choice or "").strip().partition(":")
    kind = kind.lower()
    if kind not in CHOICES:
        raise ValueError(f"LLM choice must look like provider:model with provider one of {', '.join(CHOICES)} "
                         f"(or 'off'), got '{choice}'")
    model = model.strip() or DEFAULT_MODELS.get(kind, "")
    if not model:
        raise ValueError(f"name a model, for example {kind}:my-model")
    return kind, model


def llm_config(choice: str, base: LLMConfig | None = None, base_url: str | None = None,
               key_env: str | None = None, effort: str | None = None, command: str | None = None) -> LLMConfig:
    """An enabled LLMConfig for a short choice such as 'openai:gpt-5.6-luna', 'ollama:qwen2.5:3b',
    'anthropic:claude-opus-5-5', 'compat:deepseek-chat' (any OpenAI-compatible server; give base_url), or a
    subscription through its command-line tool: 'claude-cli:sonnet', 'codex-cli', 'gemini-cli'."""
    kind, model = parse_choice(choice)
    c = (base or LLMConfig()).model_copy(deep=True)
    c.enabled = True
    c.model = model
    if kind.endswith("-cli"):
        c.provider = kind
        c.command = command or None
        c.base_url = None
        c.reasoning_effort = None
        c.timeout = max(c.timeout, 240.0)
        return c
    if kind == "anthropic":
        c.provider = "anthropic"
        c.base_url = base_url
        return c
    c.provider = "openai"
    if kind == "ollama":
        c.base_url = base_url or OLLAMA_URL
        c.api_key_env = key_env or "OLLAMA_API_KEY"  # usually unset: a local server needs no key
        c.timeout = max(c.timeout, 180.0)
    elif kind == "compat":
        if not base_url:
            raise ValueError("compat:<model> needs base_url, for example https://api.deepseek.com/v1")
        c.base_url = base_url
        c.api_key_env = key_env or c.api_key_env
    else:
        c.base_url = base_url
        c.api_key_env = key_env or "OPENAI_API_KEY"
    c.reasoning_effort = effort if effort is not None else ("none" if model.startswith(("gpt-5", "gpt-6")) else None)
    return c


def explain_error(error: str | None, model: str | None = None, lang: str = "en") -> str:
    """A failed review's error in one short line that says what to do, e.g. 'no API key: ...'."""
    if not error:
        return ""
    e, zh = error.lower(), lang == "zh"
    name = model or "the model"
    if "didn't provide an api key" in e or "not set" in e and "key" in e or "missing api key" in e:
        return ("没有 API key：这次运行读不到密钥。放进 ~/.riskaware/.env，或者 riskaware agents llm 名字 选择 --key-file 你的.env"
                if zh else "no API key: this run could not read one. Put it in ~/.riskaware/.env, or point the agent "
                           "at your .env with riskaware agents llm NAME CHOICE --key-file PATH")
    if "http 401" in e or "http 403" in e or "invalid api key" in e or "incorrect api key" in e:
        return "API key 被拒绝：检查密钥是否有效" if zh else "the API key was refused: check that it is still valid"
    if "not found, try pulling" in e:
        return (f"Ollama 里没有 {name}：运行 ollama pull {name}" if zh
                else f"{name} is not installed in Ollama: run ollama pull {name}")
    if "not recognized" in e or "invalid model" in e or "model_not_found" in e or "does not exist" in e:
        return (f"不认识模型 {name}：用 riskaware agents llm 名字 换一个模型" if zh
                else f"the model {name} is not recognized: pick another with riskaware agents llm NAME CHOICE")
    if "http 429" in e or "rate limit" in e or "quota" in e:
        return "被限流或额度用完" if zh else "rate limited or out of quota"
    if "connection refused" in e or "connectionerror" in e or "failed to establish" in e:
        return ("连不上模型服务：本地模型要先运行 ollama serve" if zh
                else "could not reach the model server (for a local model, run ollama serve)")
    if "timeout" in e or "timed out" in e:
        return "模型没有按时回复" if zh else "the model did not answer in time"
    if "no such file" in e or "filenotfounderror" in e or "command not found" in e:
        return "找不到命令行工具：检查 llm_command 或 PATH" if zh else "the command-line tool was not found (check PATH)"
    first = " ".join(error.split())
    return first[:140] + ("…" if len(first) > 140 else "")


def make_provider(cfg: LLMConfig):
    if not cfg.enabled:
        return None
    if cfg.provider == "anthropic":
        from .anthropic_provider import AnthropicProvider

        return AnthropicProvider(cfg)
    if cfg.provider.endswith("-cli"):
        from .cli_provider import CLIProvider

        return CLIProvider(cfg)
    from .openai_compat import OpenAICompatProvider

    return OpenAICompatProvider(cfg)


def make_reviewer(cfg: LLMConfig) -> LLMReviewer | None:
    provider = make_provider(cfg)
    return LLMReviewer(provider, cfg) if provider is not None else None


__all__ = ["LLMReviewer", "LLMVerdict", "ReviewRecord", "explain_error", "llm_config", "make_provider",
           "make_reviewer", "parse_choice"]
