"""
Fábrica de modelos de IA.
Soporta: Ollama (gratis), Claude (Anthropic), OpenAI-compatible.
"""
from langchain_core.language_models import BaseChatModel
from config.settings import (
    AI_PROVIDER, OLLAMA_BASE_URL, AGENT_MODELS,
    ANTHROPIC_API_KEY, CLAUDE_MODEL,
    OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL,
)


def get_model(agent_role: str) -> BaseChatModel:
    """
    Retorna el modelo configurado para un agente específico.

    Args:
        agent_role: "po" | "ux" | "developer" | "qa" | "devops"

    Returns:
        Instancia de LangChain chat model lista para usar.
    """
    provider = AI_PROVIDER

    if provider == "ollama":
        return _build_ollama(agent_role)
    elif provider == "claude":
        return _build_claude()
    elif provider == "openai":
        return _build_openai()
    else:
        raise ValueError(
            f"Proveedor '{provider}' no reconocido. "
            "Usa: ollama | claude | openai en AI_PROVIDER del .env"
        )


def _build_ollama(agent_role: str) -> BaseChatModel:
    from langchain_ollama import ChatOllama

    model_name = AGENT_MODELS.get(agent_role, "llama3.2")
    return ChatOllama(
        model=model_name,
        base_url=OLLAMA_BASE_URL,
        temperature=0.7,
    )


def _build_claude() -> BaseChatModel:
    from langchain_anthropic import ChatAnthropic

    if not ANTHROPIC_API_KEY:
        raise EnvironmentError(
            "ANTHROPIC_API_KEY no está configurada en .env"
        )
    return ChatAnthropic(
        model=CLAUDE_MODEL,
        api_key=ANTHROPIC_API_KEY,
        temperature=0.7,
    )


def _build_openai() -> BaseChatModel:
    from langchain_openai import ChatOpenAI

    if not OPENAI_API_KEY:
        raise EnvironmentError(
            "OPENAI_API_KEY no está configurada en .env"
        )
    return ChatOpenAI(
        model=OPENAI_MODEL,
        api_key=OPENAI_API_KEY,
        base_url=OPENAI_BASE_URL,
        temperature=0.7,
    )
