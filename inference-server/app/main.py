from fastapi import FastAPI
from .engine import InferenceEngine
from .schemas import (
    ChatCompletionRequest,
    ChatCompletionResponse,
    ChatCompletionChoice,
    ChatMessage,
)
from .utils import make_id
from .config import settings

app = FastAPI(title="Krista AI Inference Server")
engine: InferenceEngine | None = None


def get_engine() -> InferenceEngine:
    global engine
    if engine is None:
        engine = InferenceEngine()
    return engine


@app.get("/health")
def health():
    return {
        "status": "ok",
        "backend": settings.backend,
        "checkpoint_path": settings.checkpoint_path,
    }


@app.get("/v1/models")
def list_models():
    return {
        "object": "list",
        "data": [
            {
                "id": "krista-minigpt",
                "object": "model",
                "owned_by": "me",
            }
        ],
    }


@app.post("/v1/chat/completions", response_model=ChatCompletionResponse)
def create_chat_completion(request: ChatCompletionRequest):
    current_engine = get_engine()

    text = current_engine.generate(
        messages=request.messages,
        max_new_tokens=request.max_tokens,
        temperature=request.temperature,
        top_p=request.top_p,
    )

    return ChatCompletionResponse(
        id=make_id("chatcmpl"),
        object="chat.completion",
        model=request.model or "krista-minigpt",
        choices=[
            ChatCompletionChoice(
                index=0,
                message=ChatMessage(role="assistant", content=text),
                finish_reason="stop",
            )
        ],
    )