"""Non-agentic Harbor agent for T3: one model call, no tools, no follow-up turns.

The task instruction and the task's images are sent in a single OpenAI-compatible
Chat Completions request. The model must write its reasoning and end with a line
"Answer: X"; that letter is written to /workspace/answer.txt for the verifier. A reply
without such a line counts as no answer.

  PYTHONPATH=. harbor run -p tasks -i "t3-*" \\
      -a ybcad_agents.single_shot:SingleShotAgent -m openai/<model> --effort medium

Endpoint and key come from OPENAI_BASE_URL (default https://api.openai.com/v1) and
OPENAI_API_KEY. Provider-specific request fields (e.g. a thinking switch) can be merged in
as JSON through YBCAD_EXTRA_BODY. The request, reply and token usage are saved in the trial's agent logs.
"""
import asyncio
import base64
import json
import os
import re
import tempfile
from pathlib import Path
from typing import override

import httpx

from harbor.agents.base import BaseAgent
from harbor.agents.capabilities import AgentCapabilities
from harbor.environments.base import BaseEnvironment
from harbor.models.agent.context import AgentContext

INPUT_DIR = "/workspace/inputs"
ANSWER_PATH = "/workspace/answer.txt"
REPLY_RULE = ("First explain your reasoning step by step: what the code does to the part and how each "
              "candidate agrees or disagrees with it. Then end your reply with a final line of the form "
              "\"Answer: X\", where X is one of A, B, C or D.")


def single_shot_prompt(instruction: str) -> str:
    """The task text without the agentic parts: images are attached in order instead of
    being files, and the answer is the reply instead of a file write."""
    text = re.sub(r"\n## Files\n.*?(?=\n## |\Z)", "\n", instruction, flags=re.S)
    text = re.sub(r"\n## Answer\n.*\Z", "", text, flags=re.S).rstrip()
    return f"{text}\n\nThe images are attached in order (Image 1, Image 2).\n\n{REPLY_RULE}"


def parse_letter(reply: str) -> str:
    """The letter on the last 'Answer: X' line; '' if the reply has none."""
    found = re.findall(r"\banswer\W{0,3}[:：]\W{0,3}([ABCD])\b", reply, re.I)
    return found[-1].upper() if found else ""


class SingleShotAgent(BaseAgent):
    capabilities = AgentCapabilities(reasoning_effort=True)

    def __init__(self, *args, **kwargs):
        self._effort = kwargs.get("reasoning_effort")
        super().__init__(*args, **kwargs)

    @staticmethod
    @override
    def name() -> str:
        return "single-shot"

    @override
    def version(self) -> str:
        return "1.0.0"

    @override
    async def setup(self, environment: BaseEnvironment) -> None:
        pass

    async def _images(self, environment: BaseEnvironment) -> list[bytes]:
        listing = await environment.exec(f"ls -1 {INPUT_DIR}")
        names = sorted(n for n in (listing.stdout or "").split() if n.lower().endswith(".png"))
        out = []
        with tempfile.TemporaryDirectory() as tmp:
            for n in names:
                local = Path(tmp) / n
                await environment.download_file(f"{INPUT_DIR}/{n}", local)
                out.append(local.read_bytes())
        return out

    async def _call(self, payload: dict) -> dict:
        base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        headers = {"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"}
        last = None
        for attempt in range(4):  # transport errors and 429 / 5xx only; the model answers once
            try:
                async with httpx.AsyncClient(timeout=600) as client:
                    r = await client.post(f"{base}/chat/completions", json=payload, headers=headers)
                if r.status_code == 429 or r.status_code >= 500:
                    raise httpx.HTTPStatusError(f"HTTP {r.status_code}", request=r.request, response=r)
                r.raise_for_status()
                return r.json()
            except (httpx.TransportError, httpx.HTTPStatusError) as e:
                last = e
                if isinstance(e, httpx.HTTPStatusError) and e.response.status_code < 500 \
                        and e.response.status_code != 429:
                    raise
                await asyncio.sleep(5 * 2 ** attempt)
        raise RuntimeError(f"model call failed after retries: {last}")

    @override
    async def run(self, instruction: str, environment: BaseEnvironment, context: AgentContext) -> None:
        model = (self.model_name or "").split("/", 1)[-1]
        prompt = single_shot_prompt(instruction)
        images = await self._images(environment)
        content = [{"type": "text", "text": prompt}] + [
            {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(b).decode()}}
            for b in images]
        payload = {"model": model, "messages": [{"role": "user", "content": content}]}
        if self._effort:
            payload["reasoning_effort"] = self._effort
        if os.environ.get("YBCAD_EXTRA_BODY"):
            payload.update(json.loads(os.environ["YBCAD_EXTRA_BODY"]))
        data = await self._call(payload)
        message = (data.get("choices") or [{}])[0].get("message", {})
        reply = message.get("content") or ""
        thinking = message.get("reasoning_content") or ""  # providers that return hidden reasoning
        letter = parse_letter(reply)
        await environment.exec(f"printf '%s\\n' '{letter}' > {ANSWER_PATH}")
        usage = data.get("usage") or {}
        context.n_input_tokens = usage.get("prompt_tokens")
        context.n_output_tokens = usage.get("completion_tokens")
        cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens")
        if cached is not None:
            context.n_cache_tokens = cached
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        (self.logs_dir / "single_shot.json").write_text(json.dumps({
            "model": model, "reasoning_effort": self._effort, "prompt": prompt, "n_images": len(images),
            "extra_body": os.environ.get("YBCAD_EXTRA_BODY"), "reply": reply, "thinking": thinking,
            "parsed_letter": letter, "usage": usage}, ensure_ascii=False, indent=1))
