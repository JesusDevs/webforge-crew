"""
Developer Agents — Tres especialistas, cada uno con su prompt .md editable.

  VanillaDeveloperAgent → prompts/developer_vanilla.md
  ReactDeveloperAgent   → prompts/developer_react.md
  NextjsDeveloperAgent  → prompts/developer_nextjs.md

El Tech Lead decide cuál se activa en el grafo.
"""
import re
from langchain_core.messages import AIMessage
from agents.base import BaseAgent
from graph.state import WebForgeState


# ── Clase base compartida para todos los developers ──────────

class _BaseDeveloperAgent(BaseAgent):
    """Lógica común a los tres developers."""

    display_name = "Developer"
    emoji        = "💻"

    def run(self, state: WebForgeState) -> dict:
        project      = state["project_name"]
        requirements = state.get("requirements", [])
        ux_specs     = state.get("ux_specs", "")
        feedback     = state.get("feedback", "")
        iteration    = state.get("iteration", 0)
        memories     = self.recall(f"código {project}", n_results=2)
        context      = self._format_context(memories)

        req_text = "\n".join(f"- {r}" for r in requirements) or "Ver solicitud original"

        feedback_block = ""
        if feedback:
            feedback_block = (
                f"\n\n---\n"
                f"⚠️ FEEDBACK DE QA (iteración {iteration}) — debes corregir esto:\n"
                f"{feedback}\n---\n"
            )

        prompt = f"""Proyecto: **{project}**

REQUISITOS:
{req_text}

ESPECIFICACIONES UX/UI:
{ux_specs or "Crea un diseño moderno y profesional basado en los requisitos."}
{feedback_block}
{context}
Implementa el proyecto web COMPLETO con todos los archivos necesarios.
Usa los marcadores de bloque de código con nombre de archivo como indica tu rol."""

        response   = self._chat(prompt)
        code_files = _extract_code_files(response)

        self.remember(
            f"Código {project} v{iteration}:\n{response[:800]}",
            doc_id=f"dev_{self.role}_{project}_v{iteration}",
        )

        return {
            "code_files":    code_files,
            "messages":      [AIMessage(
                content=f"[{self.emoji} {self.display_name}] (iter {iteration + 1})\n\n{response}",
                name=f"{self.role}_agent",
            )],
            "current_agent": self.role,
            "feedback":      "",
        }


# ── Los tres developers especializados ───────────────────────

class VanillaDeveloperAgent(_BaseDeveloperAgent):
    role         = "developer"          # key en config/models.py → DEVELOPER_MODEL
    display_name = "Developer Vanilla"
    prompt_file  = "developer_vanilla.md"


class ReactDeveloperAgent(_BaseDeveloperAgent):
    role         = "developer_react"    # key en config/models.py → DEVELOPER_REACT_MODEL
    display_name = "Developer React"
    prompt_file  = "developer_react.md"


class NextjsDeveloperAgent(_BaseDeveloperAgent):
    role         = "developer_nextjs"   # key en config/models.py → DEVELOPER_NEXTJS_MODEL
    display_name = "Developer Next.js"
    prompt_file  = "developer_nextjs.md"


# ── Extractor de archivos de código ──────────────────────────

def _extract_code_files(text: str) -> dict[str, str]:
    """Extrae bloques ` ```lang:archivo ``` ` del texto generado."""
    pattern = r"```(?:\w+)?:(\S+)\n([\s\S]*?)```"
    files   = {fname.strip(): content.strip() for fname, content in re.findall(pattern, text)}

    if not files:
        fallbacks = {
            "index.html": r"```html\n([\s\S]*?)```",
            "styles.css": r"```css\n([\s\S]*?)```",
            "main.js":    r"```(?:js|javascript)\n([\s\S]*?)```",
            "App.tsx":    r"```tsx\n([\s\S]*?)```",
        }
        for fname, pat in fallbacks.items():
            m = re.search(pat, text)
            if m:
                files[fname] = m.group(1).strip()

    return files if files else {"index.html": text}
