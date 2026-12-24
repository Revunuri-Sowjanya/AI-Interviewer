import json
from typing import Callable, TypeVar
from groq import APIError, Groq
from app.core.config import settings

T = TypeVar("T")
GROQ_REQUEST_TIMEOUT_SECONDS = 10

class GroqProvider:
    def __init__(self):
        self.client = Groq(api_key=settings.groq_api_key) if settings.groq_api_key else None

    def complete_chat(self, messages: list[dict[str, str]]) -> str:
        if not self.client:
            raise RuntimeError("Priya chat is unavailable because GROQ_API_KEY is not configured.")
        try:
            response = self.client.chat.completions.create(
                model=settings.groq_model,
                messages=messages,
                temperature=0.7,
                timeout=GROQ_REQUEST_TIMEOUT_SECONDS,
            )
        except APIError as error:
            raise RuntimeError("Priya could not reply just now. Please try again.") from error
        message = response.choices[0].message.content
        if not message or not message.strip():
            raise RuntimeError("Priya returned an empty reply. Please try again.")
        return message.strip()

    def complete_json(self, system: str, user: str) -> dict:
        if not self.client:
            raise RuntimeError("Groq is not configured")
        response = self.client.chat.completions.create(
            model=settings.groq_model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature=0.2,
            response_format={"type": "json_object"},
            timeout=GROQ_REQUEST_TIMEOUT_SECONDS,
        )
        content = response.choices[0].message.content
        return json.loads(content)

    def complete_json_with_fallback(self, system: str, user: str) -> dict:
        return self.complete_validated(system, user, lambda value: value)

    def complete_validated(
        self,
        system: str,
        user: str,
        validator: Callable[[dict], T],
        response_schema: dict | None = None,
    ) -> T:
        if not self.client:
            raise RuntimeError("Groq is not configured")
        first_response = (
            self._complete_text(system, user, response_schema)
            if response_schema
            else self._complete_text(system, user)
        )
        try:
            return validator(json.loads(first_response))
        except Exception:
            repair_user = (
                "The previous response failed JSON/schema validation. Repair it. "
                "Return only JSON that matches the requested output schema.\n"
                f"Original request:\n{user[:8000]}\n"
                f"Invalid response:\n{first_response[:4000]}"
            )
            try:
                repaired = (
                    self._complete_text(system, repair_user, response_schema)
                    if response_schema
                    else self._complete_text(system, repair_user)
                )
                return validator(json.loads(repaired))
            except Exception as repair_error:
                raise RuntimeError("Groq returned invalid structured output after one repair attempt") from repair_error

    def _complete_text(self, system: str, user: str, response_schema: dict | None = None) -> str:
        if not self.client:
            raise RuntimeError("Groq is not configured")
        response_format = {"type": "json_object"}
        if response_schema:
            response_format = {
                "type": "json_schema",
                "json_schema": {
                    "name": "validated_response",
                    "strict": True,
                    "schema": response_schema,
                },
            }
        response = self.client.chat.completions.create(
            model=settings.groq_model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature=0.2,
            response_format=response_format,
            timeout=GROQ_REQUEST_TIMEOUT_SECONDS,
        )
        return response.choices[0].message.content or ""
