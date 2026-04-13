"""Claude LLM client — supports both API (paid) and CLI (Max subscription) backends."""

from __future__ import annotations

import json
import logging
import subprocess
import time
from dataclasses import dataclass, field
from typing import Any, Type, TypeVar

from pydantic import BaseModel

from wikibase.config import LLMBackend, LLMModel, WikiBaseConfig

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)

MODEL_PRICES: dict[str, tuple[float, float]] = {
    "claude-haiku-4-5-20251001": (0.80, 4.00),
    "claude-sonnet-4-6": (3.00, 15.00),
    "claude-opus-4-6": (15.00, 75.00),
}


@dataclass
class LLMUsage:
    model: str
    tokens_in: int
    tokens_out: int
    cost: float
    latency_ms: float


@dataclass
class LLMSession:
    calls: list[LLMUsage] = field(default_factory=list)

    @property
    def total_tokens_in(self) -> int:
        return sum(c.tokens_in for c in self.calls)

    @property
    def total_tokens_out(self) -> int:
        return sum(c.tokens_out for c in self.calls)

    @property
    def total_cost(self) -> float:
        return sum(c.cost for c in self.calls)

    @property
    def total_calls(self) -> int:
        return len(self.calls)


def _compute_cost(model: str, tokens_in: int, tokens_out: int) -> float:
    prices = MODEL_PRICES.get(model)
    if prices is None:
        return 0.0
    input_price, output_price = prices
    return (tokens_in * input_price / 1_000_000) + (tokens_out * output_price / 1_000_000)


class LLMClient:
    """Unified client that routes to API or CLI backend based on config.

    CLI backend uses your Claude Max subscription via the `claude` command.
    API backend uses the Anthropic SDK with per-token billing.
    """

    def __init__(self, config: WikiBaseConfig):
        self._config = config
        self._backend = config.llm_backend
        self.session = LLMSession()

        if self._backend == LLMBackend.API:
            import anthropic
            self._api_client = anthropic.Anthropic(api_key=config.anthropic_api_key)
        else:
            self._cli_path = config.claude_cli_path
            # Verify CLI is available
            try:
                result = subprocess.run(
                    [self._cli_path, "--version"],
                    capture_output=True, text=True, timeout=10,
                )
                logger.info("Claude CLI found: %s", result.stdout.strip())
            except FileNotFoundError:
                raise RuntimeError(
                    f"Claude CLI not found at '{self._cli_path}'. "
                    f"Install Claude Code or set WIKIBASE_CLAUDE_CLI_PATH. "
                    f"Alternatively, set WIKIBASE_LLM_BACKEND=api with an API key."
                )

    def complete(
        self,
        system: str,
        messages: list[dict[str, Any]],
        model: str | LLMModel | None = None,
        max_tokens: int = 4096,
    ) -> tuple[str, LLMUsage]:
        """Send a completion request. Routes to API or CLI."""
        model_id = self._resolve_model(model)

        if self._backend == LLMBackend.API:
            return self._complete_api(system, messages, model_id, max_tokens)
        else:
            return self._complete_cli(system, messages, model_id, max_tokens)

    def complete_structured(
        self,
        system: str,
        messages: list[dict[str, Any]],
        schema: Type[T],
        model: str | LLMModel | None = None,
        max_tokens: int = 4096,
    ) -> tuple[T, LLMUsage]:
        """Send a completion and parse into a Pydantic model."""
        schema_json = json.dumps(schema.model_json_schema(), indent=2)
        augmented_system = (
            f"{system}\n\n"
            f"You MUST respond with valid JSON that conforms to this schema:\n"
            f"```json\n{schema_json}\n```\n"
            f"Return ONLY the JSON object, no markdown fencing, no explanation."
        )

        text, usage = self.complete(
            system=augmented_system, messages=messages,
            model=model, max_tokens=max_tokens,
        )

        cleaned = self._strip_fencing(text)

        try:
            return schema.model_validate_json(cleaned), usage
        except Exception as first_error:
            logger.warning("First parse failed: %s. Retrying.", first_error)

        retry_messages = messages + [
            {"role": "assistant", "content": text},
            {"role": "user", "content": f"Invalid JSON. Error: {first_error}\nFix and return ONLY valid JSON."},
        ]

        text2, usage2 = self.complete(
            system=augmented_system, messages=retry_messages,
            model=model, max_tokens=max_tokens,
        )

        combined = LLMUsage(
            model=usage.model,
            tokens_in=usage.tokens_in + usage2.tokens_in,
            tokens_out=usage.tokens_out + usage2.tokens_out,
            cost=usage.cost + usage2.cost,
            latency_ms=usage.latency_ms + usage2.latency_ms,
        )

        cleaned2 = self._strip_fencing(text2)
        try:
            return schema.model_validate_json(cleaned2), combined
        except Exception as second_error:
            raise ValueError(
                f"Failed after retry. Errors: {first_error}, {second_error}. "
                f"Response: {text2[:500]}"
            ) from second_error

    # ── API Backend ──────────────────────────────────────────────────────

    def _complete_api(
        self, system: str, messages: list[dict], model_id: str, max_tokens: int,
    ) -> tuple[str, LLMUsage]:
        start = time.monotonic()
        response = self._api_client.messages.create(
            model=model_id, max_tokens=max_tokens,
            system=system, messages=messages,
        )
        latency_ms = (time.monotonic() - start) * 1000
        tokens_in = response.usage.input_tokens
        tokens_out = response.usage.output_tokens
        cost = _compute_cost(model_id, tokens_in, tokens_out)

        usage = LLMUsage(model=model_id, tokens_in=tokens_in,
                         tokens_out=tokens_out, cost=cost, latency_ms=latency_ms)
        self.session.calls.append(usage)

        text = response.content[0].text if response.content else ""
        logger.info("API call: model=%s in=%d out=%d cost=$%.4f", model_id, tokens_in, tokens_out, cost)
        return text, usage

    # ── CLI Backend (Claude Max subscription) ────────────────────────────

    def _complete_cli(
        self, system: str, messages: list[dict], model_id: str, max_tokens: int,
    ) -> tuple[str, LLMUsage]:
        """Call Claude via the CLI. Uses your Max subscription — no per-token cost."""

        # Build the prompt from system + messages
        prompt = self._build_cli_prompt(system, messages)

        # Map model IDs to CLI model flags
        model_flag = self._cli_model_flag(model_id)

        start = time.monotonic()

        cmd = [
            self._cli_path,
            "-p", prompt,
            "--output-format", "text",
            "--max-turns", "1",
            "--no-input",
        ]
        if model_flag:
            cmd.extend(["--model", model_flag])

        logger.info("CLI call: model=%s prompt_len=%d", model_id, len(prompt))

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,  # 5 min max
            )
            if result.returncode != 0:
                logger.error("CLI error (rc=%d): %s", result.returncode, result.stderr[:500])
                raise RuntimeError(f"Claude CLI failed: {result.stderr[:500]}")

            text = result.stdout.strip()
        except subprocess.TimeoutExpired:
            raise RuntimeError("Claude CLI timed out after 300 seconds")

        latency_ms = (time.monotonic() - start) * 1000

        # Estimate tokens (CLI doesn't report exact counts)
        est_tokens_in = len(prompt) // 4
        est_tokens_out = len(text) // 4

        usage = LLMUsage(
            model=model_id,
            tokens_in=est_tokens_in,
            tokens_out=est_tokens_out,
            cost=0.0,  # Free with Max subscription
            latency_ms=latency_ms,
        )
        self.session.calls.append(usage)

        logger.info(
            "CLI call done: model=%s est_in=%d est_out=%d latency=%.0fms cost=$0.00",
            model_id, est_tokens_in, est_tokens_out, latency_ms,
        )
        return text, usage

    def _build_cli_prompt(self, system: str, messages: list[dict]) -> str:
        """Combine system prompt and messages into a single prompt for the CLI."""
        parts = []
        if system:
            parts.append(f"<system>\n{system}\n</system>\n")

        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "user":
                parts.append(f"<user>\n{content}\n</user>")
            elif role == "assistant":
                parts.append(f"<assistant>\n{content}\n</assistant>")

        return "\n".join(parts)

    def _cli_model_flag(self, model_id: str) -> str | None:
        """Map model IDs to CLI --model flags."""
        if "haiku" in model_id:
            return "haiku"
        elif "sonnet" in model_id:
            return "sonnet"
        elif "opus" in model_id:
            return "opus"
        return None

    # ── Helpers ───────────────────────────────────────────────────────────

    def _resolve_model(self, model: str | LLMModel | None) -> str:
        if model is None:
            return self._config.ingest_model.value
        if isinstance(model, LLMModel):
            return model.value
        return model

    @staticmethod
    def _strip_fencing(text: str) -> str:
        cleaned = text.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            lines = [l for l in lines if not l.strip().startswith("```")]
            cleaned = "\n".join(lines)
        return cleaned
