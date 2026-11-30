"""One door to the model. Swap provider with LLM_PROVIDER=anthropic|azure."""

import os
from typing import TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)

DEFAULT_MODEL = "claude-opus-5-5"


class ModelRefused(RuntimeError):
    """The model declined. The harness treats this as 'send to a human'."""


def structured[T: BaseModel](system: str, user: str, schema: type[T]) -> T:
    provider = os.getenv("LLM_PROVIDER", "anthropic")
    if provider == "azure":
        return _azure(system, user, schema)
    return _anthropic(system, user, schema)


def _anthropic[T: BaseModel](system: str, user: str, schema: type[T]) -> T:
    import anthropic

    client = anthropic.Anthropic()
    response = client.beta.messages.parse(
        model=os.getenv("CLAIMS_MODEL", DEFAULT_MODEL),
        max_tokens=16000,
        system=system,
        messages=[{"role": "user", "content": user}],
        output_format=schema,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if response.stop_reason == "refusal" or response.parsed_output is None:
        raise ModelRefused(f"stop_reason={response.stop_reason}")
    return response.parsed_output


def _azure[T: BaseModel](system: str, user: str, schema: type[T]) -> T:
    # Needs: pip install "claims-harness[azure]", AZURE_OPENAI_ENDPOINT,
    # AZURE_OPENAI_API_KEY and AZURE_OPENAI_DEPLOYMENT. Not run in CI (no key).
    from openai import OpenAI

    client = OpenAI(
        base_url=os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/") + "/openai/v1/",
        api_key=os.environ["AZURE_OPENAI_API_KEY"],
    )
    completion = client.chat.completions.parse(
        model=os.environ["AZURE_OPENAI_DEPLOYMENT"],
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        response_format=schema,
    )
    parsed = completion.choices[0].message.parsed
    if parsed is None:
        raise ModelRefused("azure returned no parsed output")
    return parsed
