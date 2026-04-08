"""
Tech Lead Agent — Analiza el proyecto y elige al Developer más adecuado.
Prompt editable en: prompts/tech_lead.md

Developers disponibles: react | vanilla | nextjs
"""
import re
from langchain_core.messages import AIMessage
from agents.base import BaseAgent
from graph.state import WebForgeState

VALID_DEVELOPERS = {"react", "vanilla", "nextjs"}
DEFAULT_DEVELOPER = "vanilla"


class TechLeadAgent(BaseAgent):
    role         = "tech_lead"
    display_name = "Tech Lead"
    emoji        = "🧠"
    prompt_file  = "tech_lead.md"

    def run(self, state: WebForgeState) -> dict:
        project      = state["project_name"]
        requirements = state.get("requirements", [])
        ux_specs     = state.get("ux_specs", "")

        req_text = "\n".join(f"- {r}" for r in requirements) or "Ver solicitud original"

        prompt = f"""Proyecto: **{project}**

Requisitos del PO:
{req_text}

Specs UX (resumen):
{ux_specs[:600] if ux_specs else "No disponibles"}...

Analiza el proyecto y decide qué Developer del equipo es el más adecuado.
Recuerda terminar con exactamente: DECISION: <react|vanilla|nextjs>"""

        response  = self._chat(prompt)
        chosen    = _extract_decision(response)
        reason    = _extract_reason(response, chosen)

        self.remember(
            f"Tech Lead decision {project}: {chosen}\n{response[:400]}",
            doc_id=f"techlead_{project}",
        )

        decision_summary = (
            f"[{self.emoji} {self.display_name}]\n\n"
            f"{response}\n\n"
            f"---\n**Developer asignado: `{chosen}`**"
        )

        return {
            "chosen_developer": chosen,
            "developer_reason": reason,
            "messages": [AIMessage(content=decision_summary, name="tech_lead_agent")],
            "current_agent": "tech_lead",
        }


def _extract_decision(text: str) -> str:
    """Extrae la decisión del Tech Lead del texto de respuesta."""
    match = re.search(r"DECISION:\s*(react|vanilla|nextjs)", text, re.IGNORECASE)
    if match:
        return match.group(1).lower()
    # Fallback: buscar mención dominante
    counts = {dev: text.lower().count(dev) for dev in VALID_DEVELOPERS}
    best = max(counts, key=counts.get)
    return best if counts[best] > 0 else DEFAULT_DEVELOPER


def _extract_reason(text: str, chosen: str) -> str:
    """Extrae un resumen breve de la justificación."""
    lines = [l.strip() for l in text.split("\n") if l.strip().startswith("-")]
    return "\n".join(lines[:5]) if lines else f"Tech Lead eligió {chosen} para este proyecto."
