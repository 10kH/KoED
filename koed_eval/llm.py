import os
import time

from openai import APIConnectionError, APIStatusError, BadRequestError, OpenAI, RateLimitError


def _rejects_sampling_params(error: BadRequestError) -> bool:
    message = str(error).lower()
    return "unsupported" in message and ("max_tokens" in message or "temperature" in message)


class ChatModel:
    """OpenAI-compatible chat client that adapts to reasoning models.

    Reasoning models either reject `max_tokens`/`temperature` (OpenAI: HTTP 400) or spend the
    whole `max_tokens` budget on hidden reasoning and return empty content with
    finish_reason "length" (OpenRouter and most providers). The first case switches the model to
    `max_completion_tokens` without temperature; both cases add `reasoning_budget` tokens on top
    of the requested output length. If a reasoning model still stops on length, the extra budget
    doubles up to 8 x `reasoning_budget`. A non-reasoning model that stops on length is not retried:
    that is the requested output limit working. The switch is kept for later calls to the same model.
    """

    def __init__(self, model: str, base_url: str | None, api_key_env: str,
                 reasoning_budget: int = 4096, retries: int = 5):
        self.model = model
        self.retries = retries
        self.reasoning_budget = reasoning_budget
        self.client = OpenAI(base_url=base_url, api_key=os.environ.get(api_key_env) or "EMPTY")
        self.completion_tokens_param = False
        self.extra_budget = 0
        self.max_extra_budget = 8 * reasoning_budget

    def _params(self, temperature: float, max_tokens: int) -> dict:
        budget = max_tokens + self.extra_budget
        if self.completion_tokens_param:
            return {"max_completion_tokens": budget}
        return {"temperature": temperature, "max_tokens": budget}

    def chat(self, messages: list[dict], temperature: float, max_tokens: int) -> str:
        error: Exception | None = None
        attempt = 0
        while attempt < self.retries:
            try:
                out = self.client.chat.completions.create(
                    model=self.model, messages=messages, **self._params(temperature, max_tokens),
                )
            except BadRequestError as e:
                if not self.completion_tokens_param and _rejects_sampling_params(e):
                    self.completion_tokens_param = True
                    self.extra_budget = max(self.extra_budget, self.reasoning_budget)
                    continue
                raise
            except (RateLimitError, APIConnectionError) as e:
                error = e
            except APIStatusError as e:
                if e.status_code < 500:
                    raise
                error = e
            else:
                choice = out.choices[0]
                content = (choice.message.content or "").strip()
                cut_by_reasoning = choice.finish_reason == "length" and (not content or self.extra_budget)
                if cut_by_reasoning and self.extra_budget < self.max_extra_budget:
                    self.extra_budget = min(self.max_extra_budget, max(self.reasoning_budget, 2 * self.extra_budget))
                    continue
                return content
            attempt += 1
            time.sleep(min(60, 2 ** attempt))
        raise RuntimeError(f"{self.model}: giving up after {self.retries} attempts") from error
