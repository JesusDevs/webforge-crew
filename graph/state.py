"""
Estado compartido del grafo WebForge-Crew.
Todos los agentes leen y escriben sobre este estado.
"""
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages


class WebForgeState(TypedDict):
    # ── Input inicial ─────────────────────────────────────────
    project_name: str
    user_request: str

    # ── Conversación entre agentes ────────────────────────────
    messages: Annotated[list, add_messages]

    # ── Artefactos por agente ─────────────────────────────────
    requirements:      list[str]       # PO
    ux_specs:          str             # UX
    code_files:        dict[str, str]  # Developer {archivo: contenido}
    test_results:      str             # QA
    deployment_config: str             # DevOps

    # ── Decisión del Tech Lead ────────────────────────────────
    chosen_developer: str   # "react" | "vanilla" | "nextjs"
    developer_reason: str   # justificación de la elección

    # ── Control de flujo ──────────────────────────────────────
    current_agent: str
    iteration:     int
    qa_approved:   bool
    status:        str   # "running" | "completed" | "failed"
    feedback:      str   # feedback de QA al Developer
