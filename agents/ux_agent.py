"""
UX Designer Agent — Especificaciones de diseño.
Prompt editable en: prompts/ux.md
"""
from langchain_core.messages import AIMessage
from agents.base import BaseAgent
from graph.state import WebForgeState


class UXAgent(BaseAgent):
    role         = "ux"
    display_name = "UX Designer"
    emoji        = "🎨"
    prompt_file  = "ux.md"

    def run(self, state: WebForgeState) -> dict:
        project      = state["project_name"]
        requirements = state.get("requirements", [])
        memories     = self.recall(f"diseño {project}", n_results=3)
        context      = self._format_context(memories)

        req_text = "\n".join(f"- {r}" for r in requirements) or "Ver solicitud original"

        prompt = f"""Proyecto: **{project}**

Requisitos del PO:
{req_text}
{context}
Crea las especificaciones completas de UX/UI."""

        response = self._chat(prompt)
        self.remember(f"Specs UX de {project}:\n{response}", doc_id=f"ux_specs_{project}")

        return {
            "ux_specs": response,
            "messages": [AIMessage(content=f"[{self.emoji} {self.display_name}]\n\n{response}", name="ux_agent")],
            "current_agent": "ux",
        }
