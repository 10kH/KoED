import os
import time

from openai import APIConnectionError, APIStatusError, OpenAI, RateLimitError


class ChatModel:
    def __init__(self, model: str, base_url: str | None, api_key_env: str, retries: int = 5):
        self.model = model
        self.retries = retries
        self.client = OpenAI(base_url=base_url, api_key=os.environ.get(api_key_env) or "EMPTY")

    def chat(self, messages: list[dict], temperature: float, max_tokens: int) -> str:
        for attempt in range(self.retries):
            try:
                out = self.client.chat.completions.create(
                    model=self.model, messages=messages, temperature=temperature, max_tokens=max_tokens,
                )
                return (out.choices[0].message.content or "").strip()
            except (RateLimitError, APIConnectionError) as e:
                error = e
            except APIStatusError as e:
                if e.status_code < 500:
                    raise
                error = e
            time.sleep(min(60, 2 ** attempt))
        raise RuntimeError(f"{self.model}: giving up after {self.retries} attempts") from error
