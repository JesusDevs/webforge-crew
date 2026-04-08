"""
WebForge-Crew — Punto de entrada principal.

Ejecuta el equipo multi-agente para generar una página web completa.

Uso:
    python main.py                          # Modo interactivo
    python main.py --project "Mi Portfolio" --request "Quiero un portfolio..."
"""
import argparse
import sys
import io

# Forzar UTF-8 en Windows para evitar errores de codificación
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from rich.console import Console
from rich.panel   import Panel
from rich.text    import Text
from rich.rule    import Rule
from rich.table   import Table

from graph.workflow  import build_graph, initial_state
from config.settings import AI_PROVIDER, MAX_ITERATIONS

console = Console(force_terminal=True, highlight=False)

BANNER = """
 __    __ ___  ____  ____  __  __  ____  ____  ___  ____     ___  ____  ___  _    __
/ / /\\ \\ | __|| __ )| ___||  \\/  ||___ \\|  __|| __||  _ \\   / __||  _ \\| __|| |  / /
\\ \\/  \\/ | _|  | _ \\ | _|  | |\\/| | |__) | _|  | _| | |_) | | (__ | |_) | _| | |  \\  \\
 \\__/\\__/ |___| |___/ |_|   |_|  |_||____/ |___| |___||____/   \\___||____/ |___| |_|  \\_\\
"""

AGENT_ICONS = {
    "po":        ("📋", "Product Owner",    "cyan"),
    "ux":        ("🎨", "UX Designer",      "magenta"),
    "developer": ("💻", "Developer",        "green"),
    "qa":        ("🧪", "QA Engineer",      "yellow"),
    "devops":    ("🚀", "DevOps Engineer",  "blue"),
}


def print_banner() -> None:
    console.print(BANNER, style="bold cyan")
    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column(style="bold")
    table.add_column()
    table.add_row("🤖 Proveedor IA:", f"[bold green]{AI_PROVIDER.upper()}[/]")
    table.add_row("🔄 Max iteraciones:", str(MAX_ITERATIONS))
    console.print(table)
    console.print()


def print_agent_header(agent_key: str) -> None:
    icon, name, color = AGENT_ICONS.get(agent_key, ("🤖", agent_key, "white"))
    console.print(Rule(f" {icon} {name} ", style=color))


def run_pipeline(project_name: str, user_request: str) -> None:
    console.print(Panel(
        f"[bold]Proyecto:[/] {project_name}\n"
        f"[bold]Solicitud:[/] {user_request}",
        title="🚀 Iniciando WebForge-Crew",
        border_style="cyan",
    ))

    graph = build_graph()
    state = initial_state(project_name, user_request)

    console.print("\n[dim]Ejecutando pipeline de agentes...[/]\n")

    try:
        final_state = graph.invoke(state)
    except KeyboardInterrupt:
        console.print("\n[red]Pipeline interrumpido por el usuario.[/]")
        sys.exit(0)

    # ── Resumen final ─────────────────────────────────────────
    console.print()
    console.print(Rule(" ✅ Pipeline Completado ", style="bold green"))

    code_files = final_state.get("code_files", {})
    if code_files:
        console.print(f"\n[bold green]Archivos generados:[/]")
        for fname in code_files:
            console.print(f"  📄 {fname}")

    console.print(Panel(
        f"[green]El proyecto '{project_name}' ha sido completado exitosamente.\n"
        f"Revisa la carpeta [bold]output/{project_name}/[/] para ver los archivos.",
        border_style="green",
        title="🎉 Entrega Final",
    ))


def interactive_mode() -> None:
    print_banner()

    console.print("[bold cyan]Bienvenido a WebForge-Crew[/]")
    console.print("Tu equipo de 5 agentes IA para crear páginas web.\n")

    project_name = console.input("[bold]📋 Nombre del proyecto:[/] ").strip()
    if not project_name:
        project_name = "Mi Proyecto Web"

    console.print("\n[bold]💬 Describe tu página web (qué necesitas, para qué, para quién):[/]")
    user_request = console.input("> ").strip()
    if not user_request:
        user_request = "Una página web moderna y profesional."

    console.print()
    run_pipeline(project_name, user_request)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="WebForge-Crew — Equipo multi-agente para desarrollo web",
    )
    parser.add_argument("--project", "-p", help="Nombre del proyecto")
    parser.add_argument("--request", "-r", help="Descripción de la página web")
    args = parser.parse_args()

    print_banner()

    if args.project and args.request:
        run_pipeline(args.project, args.request)
    else:
        interactive_mode()


if __name__ == "__main__":
    main()
