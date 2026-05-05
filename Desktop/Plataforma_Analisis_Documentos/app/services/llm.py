import ollama

from app.core.config import get_settings

settings = get_settings()


class LLMService:
    _instance: "LLMService | None" = None

    def __new__(cls) -> "LLMService":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        self.model = settings.ollama_llm_model

    def generate(self, prompt: str) -> str:
        response = ollama.chat(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )
        return response["message"]["content"]

    def generate_with_context(self, question: str, context: str) -> str:
        prompt = f"""Eres un asistente útil que responde preguntas sobre documentos.
Responde de manera clara y precisa basándote ONLY en el contexto proporcionado.

Contexto relevante:
{context}

Pregunta: {question}

Responde en español de manera profesional. Si no tienes suficiente información
en el contexto, indica que no encontraste información relevante."""

        return self.generate(prompt)


def get_llm_service() -> LLMService:
    return LLMService()