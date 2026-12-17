"""Agricultural chatbot integration using the official OpenAI Responses API."""

from __future__ import annotations

import os

from openai import OpenAI, OpenAIError


SYSTEM_INSTRUCTIONS = (
    "You are an agricultural assistant for the Fieldwise educational application. "
    "Answer clearly and practically about crop diseases, fertilizers, soil, "
    "irrigation, pests, weather, and crop management. If information is uncertain "
    "or the problem may require local diagnosis, say so and recommend a qualified "
    "agricultural extension officer or agronomist. Do not present your answer as "
    "a definitive diagnosis. Reply in the same language as the user's message. "
    "If the user writes in English, Telugu, or Hindi, answer in that language."
)


class ChatConfigurationError(RuntimeError):
    pass


def generate_chat_reply(
    message: str,
    history: list[dict[str, str]],
    language: str = "auto",
) -> str:
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key or api_key.startswith("replace-with-"):
        raise ChatConfigurationError(
            "OPENAI_API_KEY is not configured. Add a valid key to the backend .env file."
        )

    model = os.environ.get("OPENAI_MODEL", "gpt-4.1-mini").strip() or "gpt-4.1-mini"
    instructions = SYSTEM_INSTRUCTIONS
    if language in {"en", "hi", "te"}:
        language_names = {"en": "English", "hi": "Hindi", "te": "Telugu"}
        instructions += f" The requested response language is {language_names[language]}."

    input_items = [
        {"role": item["role"], "content": item["content"]}
        for item in history[-20:]
        if item["role"] in {"user", "assistant"}
    ]
    input_items.append({"role": "user", "content": message})

    client = OpenAI(api_key=api_key)
    try:
        response = client.responses.create(
            model=model,
            instructions=instructions,
            input=input_items,
        )
    except OpenAIError as error:
        raise RuntimeError(f"OpenAI chat request failed: {error}") from error

    reply = getattr(response, "output_text", "").strip()
    if not reply:
        raise RuntimeError("OpenAI returned an empty chatbot response.")
    return reply
