import httpx
import base64
from app.core.config import settings


class TTSProvider:
    async def synthesize(self, text: str) -> dict:
        if not settings.tts_api_url or not settings.tts_api_key:
            return {"configured": False, "text": text, "audio_url": None}
        headers = {"Authorization": f"Bearer {settings.tts_api_key}", "Content-Type": "application/json"}
        payload = {"model": settings.tts_model or "tts-1", "voice": settings.tts_voice, "input": text}
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(settings.tts_api_url, headers=headers, json=payload)
            response.raise_for_status()
            content_type = response.headers.get("content-type", "audio/mpeg")
            return {
                "configured": True,
                "text": text,
                "audio_base64": base64.b64encode(response.content).decode("ascii"),
                "content_type": content_type,
            }
