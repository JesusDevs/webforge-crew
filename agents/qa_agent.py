"""
QA Engineer Agent — Revisión de calidad del código.
Prompt editable en: prompts/qa.md
"""
from langchain_core.messages import AIMessage
from agents.base import BaseAgent
from graph.state import WebForgeState


class QAAgent(BaseAgent):
    role         = "qa"
    display_name = "QA Engineer"
    emoji        = "🧪"
    prompt_file  = "qa.md"

    def run(self, state: WebForgeState) -> dict:
        project      = state["project_name"]
        requirements = state.get("requirements", [])
        ux_specs     = state.get("ux_specs", "")
        code_files   = state.get("code_files", {})
        iteration    = state.get("iteration", 0)
        chosen_dev   = state.get("chosen_developer", "vanilla")

        req_text  = "\n".join(f"- {r}" for r in requirements) or "Ver solicitud"
        code_text = "\n\n".join(
            f"=== {f} ===\n{c}" for f, c in code_files.items()
        ) or "Sin código entregado"

        prompt = f"""Proyecto: **{project}** — Developer usado: `{chosen_dev}` — Revisión #{iteration + 1}

REQUISITOS:
{req_text}

SPECS UX:
{ux_specs[:400] if ux_specs else "No especificadas"}...

CÓDIGO ENTREGADO:
{code_text[:3500]}

Realiza la revisión completa según tu proceso de 7 dimensiones."""

        response = self._chat(prompt)
        approved = "APROBADO" in response.upper() and "RECHAZADO" not in response.upper()
        feedback = "" if approved else _extract_feedback(response)

        self.remember(
            f"QA {project} iter {iteration}: {'PASS' if approved else 'FAIL'}\n{response[:400]}",
            doc_id=f"qa_{project}_v{iteration}",
        )

        return {
            "test_results": response,
            "qa_approved":  approved,
            "feedback":     feedback,
            "messages":     [AIMessage(
                content=f"[{self.emoji} {self.display_name}] (rev {iteration + 1})\n\n{response}",
                name="qa_agent",
            )],
            "current_agent": "qa",
            "iteration":     iteration + 1,
        }


def _extract_feedback(text: str) -> str:
    lines, capture = [], False
    for line in text.split("\n"):
        if "CRÍTICO" in line.upper() or "CRITICO" in line.upper():
            capture = True
            continue
        if capture:
            s = line.strip()
            if s.startswith(("-", "*", "•", "[")) or (s and s[0].isdigit()):
                lines.append(s)
            elif not s and lines:
                break
    return "\n".join(lines) if lines else text[:500]
