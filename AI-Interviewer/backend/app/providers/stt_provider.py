from fastapi import UploadFile
from groq import Groq
from app.core.config import settings


class STTProvider:
    async def transcribe(self, file: UploadFile) -> dict:
        if settings.stt_provider.lower() == "groq" and settings.groq_api_key:
            client = Groq(api_key=settings.groq_api_key)
            data = await file.read()
            if len(data) < 100:
                return {"transcript": "", "confidence": 0, "message": "The audio recording is too short."}
            response = client.audio.transcriptions.create(
                file=(file.filename or "answer.webm", data),
                model=settings.stt_model,
                response_format="verbose_json",
                temperature=0,
                timeout=20,
            )
            transcript = getattr(response, "text", "") or ""
            segments = getattr(response, "segments", []) or []
            confidence_values = [
                segment.get("avg_logprob")
                for segment in segments
                if isinstance(segment, dict) and isinstance(segment.get("avg_logprob"), (int, float))
            ]
            confidence = 0
            if confidence_values:
                confidence = round(max(0, min(100, (1 + sum(confidence_values) / len(confidence_values)) * 100)))
            return {
                "transcript": transcript,
                "confidence": confidence,
                "message": "Review the transcript before submitting." if transcript else "No speech was detected.",
            }
        return {
            "transcript": "",
            "confidence": 0,
            "message": "Speech transcription is not configured. Please type or enable a configured STT provider.",
        }
