"""
DevOps Engineer Agent — Despliegue y entrega final.
Prompt editable en: prompts/devops.md
"""
import json
from pathlib import Path
from langchain_core.messages import AIMessage
from agents.base import BaseAgent
from graph.state import WebForgeState
from config.settings import OUTPUT_DIR


class DevOpsAgent(BaseAgent):
    role         = "devops"
    display_name = "DevOps Engineer"
    emoji        = "🚀"
    prompt_file  = "devops.md"

    def run(self, state: WebForgeState) -> dict:
        project      = state["project_name"]
        code_files   = state.get("code_files", {})
        chosen_dev   = state.get("chosen_developer", "vanilla")
        dev_reason   = state.get("developer_reason", "")

        files_list = "\n".join(f"- {f}" for f in code_files.keys())

        prompt = f"""Proyecto: **{project}**
Stack usado: `{chosen_dev}`

Archivos entregados:
{files_list or "index.html, styles.css, main.js"}

QA aprobó el código. Genera la configuración de despliegue
adecuada para el stack `{chosen_dev}` y el reporte final del proyecto."""

        response    = self._chat(prompt)
        project_dir = _save_project(project, code_files, response)

        delivery = (
            f"[{self.emoji} {self.display_name}]\n\n"
            f"{response}\n\n"
            f"---\n"
            f"Proyecto guardado en: `{project_dir}`\n"
            f"Archivos: {', '.join(code_files.keys())}"
        )

        return {
            "deployment_config": response,
            "messages":          [AIMessage(content=delivery, name="devops_agent")],
            "current_agent":     "devops",
            "status":            "completed",
        }


def _save_project(name: str, code_files: dict[str, str], devops_config: str) -> Path:
    safe        = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)
    project_dir = OUTPUT_DIR / safe
    project_dir.mkdir(parents=True, exist_ok=True)

    for filename, content in code_files.items():
        path = project_dir / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    (project_dir / "DEPLOY.md").write_text(devops_config, encoding="utf-8")
    (project_dir / "webforge_meta.json").write_text(
        json.dumps({"project": name, "files": list(code_files.keys())}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return project_dir
