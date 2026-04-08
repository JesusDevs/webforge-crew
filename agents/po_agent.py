"""
Product Owner Agent — Define requisitos y user stories.
Prompt editable en: prompts/po.md
"""
from langchain_core.messages import AIMessage
from agents.base import BaseAgent
from graph.state import WebForgeState


class ProductOwnerAgent(BaseAgent):
    role         = "po"
    display_name = "Product Owner"
    emoji        = "📋"
    prompt_file  = "po.md"

    def run(self, state: WebForgeState) -> dict:
        project  = state["project_name"]
        request  = state["user_request"]
        memories = self.recall(f"requisitos {project}", n_results=3)
        context  = self._format_context(memories)

        prompt = f"""Proyecto: **{project}**

Solicitud del cliente:
{request}
{context}
Genera los requisitos completos para este proyecto web."""

        response = self._chat(prompt)
        requirements = _parse_requirements(response)
        self.remember(f"Requisitos de {project}:\n{response}", doc_id=f"po_req_{project}")

        return {
            "requirements": requirements,
            "messages": [AIMessage(content=f"[{self.emoji} {self.display_name}]\n\n{response}", name="po_agent")],
            "current_agent": "po",
        }


def _parse_requirements(text: str) -> list[str]:
    lines = []
    for line in text.split("\n"):
        s = line.strip()
        if s and (s[0].isdigit() or s.startswith(("-", "*", "•"))):
            lines.append(s.lstrip("0123456789.-*•) ").strip())
    return lines if lines else [text[:500]]
