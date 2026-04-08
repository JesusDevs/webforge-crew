"""
Clase base para todos los agentes de WebForge-Crew.
Provee: modelo de IA, memoria vectorial, carga de prompts MD y utilidades.
"""
from __future__ import annotations

from pathlib import Path
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from config.models import get_model
from memory import vector_store

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


class BaseAgent:
    """
    Agente base con acceso a LLM y memoria vectorial.
    Todos los agentes heredan de esta clase.
    """

    role: str         = "base"
    display_name: str = "Base Agent"
    emoji: str        = "🤖"
    prompt_file: str  = ""      # nombre del .md en /prompts/

    def __init__(self) -> None:
        self.llm: BaseChatModel = get_model(self.role)
        self._system_prompt: str = self._load_prompt()

    # ── Carga de prompts ─────────────────────────────────────

    def _load_prompt(self) -> str:
        """Lee el system prompt desde el archivo .md en /prompts/."""
        if not self.prompt_file:
            return f"Eres el agente {self.display_name}."
        path = PROMPTS_DIR / self.prompt_file
        if not path.exists():
            raise FileNotFoundError(
                f"Prompt no encontrado: {path}\n"
                f"Crea el archivo prompts/{self.prompt_file} para personalizar este agente."
            )
        return path.read_text(encoding="utf-8")

    # ── Comunicación ─────────────────────────────────────────

    def _chat(self, user_message: str, system_override: str | None = None) -> str:
        """
        Envía un mensaje al LLM usando el system prompt cargado del .md.
        Opcionalmente puedes pasar un system_override para casos especiales.
        """
        system = system_override or self._system_prompt
        messages = [
            SystemMessage(content=system),
            HumanMessage(content=user_message),
        ]
        response = self.llm.invoke(messages)
        return response.content if hasattr(response, "content") else str(response)

    # ── Memoria vectorial ────────────────────────────────────

    def remember(self, content: str, doc_id: str | None = None) -> str:
        """Guarda información en la memoria vectorial compartida."""
        return vector_store.save(self.role, content, doc_id)

    def recall(self, query: str, n_results: int = 3) -> list[str]:
        """Busca información relevante en toda la memoria compartida."""
        return vector_store.search(query, n_results=n_results)

    def recall_own(self, query: str, n_results: int = 3) -> list[str]:
        """Busca solo en la memoria guardada por este agente."""
        return vector_store.search(query, agent_filter=self.role, n_results=n_results)

    # ── Utilidades ───────────────────────────────────────────

    def _format_context(self, memories: list[str]) -> str:
        """Formatea memorias recuperadas en un bloque de contexto."""
        if not memories:
            return ""
        items = "\n".join(f"  - {m[:300]}" for m in memories)
        return f"\n\n[Contexto relevante de la memoria del equipo]\n{items}\n"

    def __repr__(self) -> str:
        return f"{self.emoji} {self.display_name} ({self.role})"
