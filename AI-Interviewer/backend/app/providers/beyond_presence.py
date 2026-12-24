import httpx
from app.core.config import settings


class BeyondPresenceProvider:
    def status(self) -> dict:
        missing = [
            name
            for name, value in (
                ("BEYOND_PRESENCE_API_KEY", settings.beyond_presence_api_key),
                ("BEYOND_PRESENCE_AVATAR_ID", settings.beyond_presence_avatar_id),
            )
            if not value
        ]
        available = not missing
        return {
            "configured": available,
            "available": available,
            "mode": "managed_agent" if available else "unavailable",
            "missing_configuration": missing,
            "message": (
                "Beyond Presence managed interviewer is ready."
                if available
                else "Beyond Presence video is unavailable. Configure these backend settings: "
                + ", ".join(missing)
            ),
        }

    def _headers(self) -> dict[str, str]:
        return {"x-api-key": settings.beyond_presence_api_key}

    def _url(self, path: str) -> str:
        return f"{settings.beyond_presence_api_url.rstrip('/')}/{path.lstrip('/')}"

    async def create_session(
        self,
        name: str,
        system_prompt: str,
        greeting: str,
        time_limit_minutes: int = 15,
    ) -> dict:
        status = self.status()
        if not status["available"]:
            raise RuntimeError(status["message"])
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(
                self._url("/agents"),
                headers=self._headers(),
                json={
                    "name": name[:100],
                    "avatar_id": settings.beyond_presence_avatar_id,
                    "system_prompt": system_prompt,
                    "language": "en-US",
                    "greeting": greeting[:1000],
                    "max_session_length_minutes": time_limit_minutes,
                },
            )
            response.raise_for_status()
            agent = response.json()
        agent_id = agent.get("id")
        if not agent_id:
            raise RuntimeError("Beyond Presence did not return a managed agent ID.")
        return {
            "id": agent_id,
            "url": f"https://bey.chat/{agent_id}",
            "mode": "managed_agent",
            "configured": True,
            "available": True,
        }

    async def end_session(self, agent_id: str) -> None:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.delete(
                self._url(f"/agents/{agent_id}"),
                headers=self._headers(),
            )
            if response.status_code != 404:
                response.raise_for_status()

    async def get_latest_conversation(self, agent_id: str) -> dict | None:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(
                self._url("/conversations"),
                headers=self._headers(),
                params={"limit": 50},
            )
            response.raise_for_status()
        conversations = response.json().get("data", [])
        matching = [item for item in conversations if item.get("agent_id") == agent_id]
        return matching[0] if matching else None

    async def get_conversation_messages(self, conversation_id: str) -> list[dict]:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(
                self._url(f"/conversations/{conversation_id}/messages"),
                headers=self._headers(),
            )
            response.raise_for_status()
        messages = response.json()
        if not isinstance(messages, list):
            raise RuntimeError("Beyond Presence returned an invalid conversation transcript.")
        return [
            message
            for message in messages
            if message.get("sender") in ("ai", "user") and message.get("message")
        ]
