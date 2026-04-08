"""
WebForge-Crew — UI con streaming en tiempo real.
Muestra cada agente trabajando, la decision del QA y los loops de correccion.

Correr: uv run streamlit run ui.py
"""
import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="WebForge-Crew",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Estilos ──────────────────────────────────────────────────
st.markdown("""
<style>
  /* Fondo general */
  .stApp { background: #0f1117; }

  /* Card de agente */
  .agent-card {
    border-radius: 12px;
    padding: 14px 10px;
    text-align: center;
    font-size: 13px;
    font-weight: 600;
    border: 2px solid transparent;
    transition: all 0.3s ease;
    margin-bottom: 4px;
  }
  .agent-waiting  { background:#1e2130; color:#555; border-color:#2a2d3e; }
  .agent-running  { background:#1a2744; color:#4da6ff; border-color:#4da6ff;
                    box-shadow: 0 0 18px #4da6ff55; animation: pulse 1.2s infinite; }
  .agent-done     { background:#0d2b1e; color:#4caf7d; border-color:#4caf7d; }
  .agent-rejected { background:#2b0d0d; color:#ff5252; border-color:#ff5252; }

  @keyframes pulse {
    0%,100% { box-shadow: 0 0 12px #4da6ff44; }
    50%      { box-shadow: 0 0 28px #4da6ffaa; }
  }

  /* Burbujas de chat */
  .bubble {
    padding: 12px 16px;
    border-radius: 10px;
    margin: 8px 0;
    font-size: 13.5px;
    line-height: 1.6;
    border-left: 4px solid transparent;
  }
  .bubble-po       { background:#1a1f35; border-color:#7c83fd; }
  .bubble-ux       { background:#1f1a35; border-color:#c47cfd; }
  .bubble-techlead { background:#1a2535; border-color:#4da6ff; }
  .bubble-dev      { background:#1a2b1a; border-color:#4caf7d; }
  .bubble-qa-ok    { background:#0d2b1e; border-color:#4caf7d; }
  .bubble-qa-fail  { background:#2b0d0d; border-color:#ff5252; }
  .bubble-devops   { background:#1f2b1a; border-color:#ffd740; }

  /* Badge de iteracion */
  .iter-badge {
    display:inline-block; background:#ff5252; color:#fff;
    border-radius:20px; padding:2px 10px; font-size:11px;
    font-weight:700; margin-left:8px;
  }

  /* Titulo */
  .main-title {
    font-size: 2.4rem; font-weight: 800;
    background: linear-gradient(135deg, #4da6ff, #c47cfd, #4caf7d);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin-bottom: 0;
  }
  .sub-title { color: #666; font-size: 0.95rem; margin-top: 4px; }

  /* Divider */
  hr { border-color: #2a2d3e !important; }
</style>
""", unsafe_allow_html=True)


# ── Configuracion de agentes (orden del pipeline) ────────────
AGENTS = [
    ("po",         "📋", "Product Owner"),
    ("ux",         "🎨", "UX Designer"),
    ("tech_lead",  "🧠", "Tech Lead"),
    ("developer",  "💻", "Developer"),
    ("qa",         "🧪", "QA Engineer"),
    ("devops",     "🚀", "DevOps"),
]

DEVELOPER_LABEL = {
    "react":   "💻 Dev React",
    "vanilla": "💻 Dev Vanilla",
    "nextjs":  "💻 Dev Next.js",
}

BUBBLE_CLASS = {
    "po":        "bubble-po",
    "ux":        "bubble-ux",
    "tech_lead": "bubble-techlead",
    "developer_vanilla": "bubble-dev",
    "developer_react":   "bubble-dev",
    "developer_nextjs":  "bubble-dev",
    "qa":        "bubble-qa-ok",
    "devops":    "bubble-devops",
}


# ── Helpers de renderizado ───────────────────────────────────

def render_pipeline(statuses: dict, chosen_dev: str = "") -> str:
    """Genera HTML del pipeline con estados coloreados."""
    cards = []
    for key, emoji, label in AGENTS:
        display = label
        if key == "developer" and chosen_dev:
            display = DEVELOPER_LABEL.get(chosen_dev, label)
            emoji = "⚛️" if chosen_dev == "react" else ("🔺" if chosen_dev == "nextjs" else "💻")

        status = statuses.get(key, "waiting")
        css = f"agent-{status}"
        icon = {"waiting": "○", "running": "◉", "done": "✓", "rejected": "✗"}.get(status, "○")
        cards.append(
            f'<div class="agent-card {css}">'
            f'{emoji}<br>{display}<br><span style="font-size:16px">{icon}</span>'
            f'</div>'
        )

    # Conectores entre cards
    cols = "".join(
        f'<div style="flex:1">{c}</div>'
        + ('<div style="color:#333;font-size:20px;align-self:center;padding:0 4px">→</div>'
           if i < len(cards) - 1 else "")
        for i, c in enumerate(cards)
    )
    return f'<div style="display:flex;align-items:stretch;gap:2px;margin:12px 0">{cols}</div>'


def bubble(icon: str, name: str, content: str, css_class: str, iteration: int = 0) -> str:
    badge = f'<span class="iter-badge">iteración {iteration}</span>' if iteration > 1 else ""
    short = content[:1800] + ("…" if len(content) > 1800 else "")
    short = short.replace("<", "&lt;").replace(">", "&gt;")
    return (
        f'<div class="bubble {css_class}">'
        f'<b>{icon} {name}</b>{badge}<br><br>'
        f'<pre style="white-space:pre-wrap;font-size:12.5px;margin:0">{short}</pre>'
        f'</div>'
    )


# ── Estado de sesion ─────────────────────────────────────────

def init_state():
    defaults = {
        "running":       False,
        "finished":      False,
        "statuses":      {k: "waiting" for k, *_ in AGENTS},
        "messages_html": [],
        "code_files":    {},
        "chosen_dev":    "",
        "qa_loops":      0,
        "final_status":  "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def reset_state():
    keys = ["running","finished","statuses","messages_html","code_files","chosen_dev","qa_loops","final_status"]
    for k in keys:
        if k in st.session_state:
            del st.session_state[k]
    init_state()


# ── Mapeo: clave del chunk → clave del pipeline ──────────────

def _pipeline_key(chunk_key: str) -> str:
    if chunk_key.startswith("developer_"):
        return "developer"
    return chunk_key


# ── Pagina principal ─────────────────────────────────────────

def main():
    init_state()

    # Header
    st.markdown('<div class="main-title">⚡ WebForge-Crew</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Equipo de agentes IA para construir páginas web — streaming en tiempo real</div>', unsafe_allow_html=True)
    st.markdown("<hr>", unsafe_allow_html=True)

    # Formulario
    col1, col2 = st.columns([1, 2])
    with col1:
        project_name = st.text_input("Nombre del proyecto", placeholder="Mi Tienda Online")
    with col2:
        user_request = st.text_area(
            "Descripción del proyecto",
            placeholder="Describe qué quieres construir, para quién, qué secciones necesitas...",
            height=90,
        )

    col_btn, col_reset, _ = st.columns([1, 1, 4])
    with col_btn:
        run_btn = st.button("⚡ Construir", type="primary", disabled=st.session_state.running)
    with col_reset:
        if st.button("↺ Reiniciar"):
            reset_state()
            st.rerun()

    st.markdown("<hr>", unsafe_allow_html=True)

    # Placeholders
    pipeline_ph = st.empty()
    chat_ph     = st.empty()
    files_ph    = st.empty()

    # Render inicial del pipeline
    pipeline_ph.markdown(
        render_pipeline(st.session_state.statuses, st.session_state.chosen_dev),
        unsafe_allow_html=True,
    )

    # Render mensajes previos (si ya corrio)
    if st.session_state.messages_html:
        with chat_ph.container():
            for html in st.session_state.messages_html:
                st.markdown(html, unsafe_allow_html=True)

    # Render archivos previos
    if st.session_state.code_files and st.session_state.finished:
        _render_files(files_ph, st.session_state.code_files)

    # ── Ejecutar pipeline ─────────────────────────────────────
    if run_btn and project_name and user_request:
        reset_state()
        st.session_state.running = True

        from graph.workflow import build_graph, initial_state as make_state
        graph = build_graph()
        state = make_state(project_name.strip(), user_request.strip())

        # Iterar el grafo con streaming
        for chunk in graph.stream(state, stream_mode="updates"):
            for node_key, node_output in chunk.items():
                if node_key in ("__start__", "__end__"):
                    continue

                pipeline_key = _pipeline_key(node_key)
                chosen       = node_output.get("chosen_developer") or st.session_state.chosen_dev
                if chosen:
                    st.session_state.chosen_dev = chosen

                # Marcar nodos anteriores como done
                order = [k for k, *_ in AGENTS]
                if pipeline_key in order:
                    idx = order.index(pipeline_key)
                    for prev in order[:idx]:
                        if st.session_state.statuses[prev] == "running":
                            st.session_state.statuses[prev] = "done"

                # Estado del nodo actual
                qa_approved = node_output.get("qa_approved", None)
                if pipeline_key == "qa":
                    iteration = node_output.get("iteration", 1)
                    if qa_approved is False:
                        st.session_state.statuses["qa"] = "rejected"
                        st.session_state.statuses["developer"] = "waiting"
                        st.session_state.qa_loops = iteration
                    else:
                        st.session_state.statuses["qa"] = "done"
                else:
                    st.session_state.statuses[pipeline_key] = "running"

                # Actualizar pipeline visual
                pipeline_ph.markdown(
                    render_pipeline(st.session_state.statuses, st.session_state.chosen_dev),
                    unsafe_allow_html=True,
                )

                # Agregar burbuja del agente
                messages = node_output.get("messages", [])
                for msg in messages:
                    content = msg.content if hasattr(msg, "content") else str(msg)
                    # Limpiar el prefijo que el agente ya incluye
                    clean = content.split("\n\n", 1)[-1] if "\n\n" in content else content

                    # Elegir estilo
                    css = BUBBLE_CLASS.get(node_key, "bubble-dev")
                    if node_key == "qa" and qa_approved is False:
                        css = "bubble-qa-fail"

                    cfg = {
                        "po":         ("📋", "Product Owner"),
                        "ux":         ("🎨", "UX Designer"),
                        "tech_lead":  ("🧠", "Tech Lead"),
                        "developer_vanilla": ("💻", f"Developer Vanilla  →  iter {st.session_state.qa_loops or 1}"),
                        "developer_react":   ("⚛️", f"Developer React  →  iter {st.session_state.qa_loops or 1}"),
                        "developer_nextjs":  ("🔺", f"Developer Next.js  →  iter {st.session_state.qa_loops or 1}"),
                        "qa":         ("🧪", "QA Engineer"),
                        "devops":     ("🚀", "DevOps Engineer"),
                    }
                    icon, name = cfg.get(node_key, ("🤖", node_key))
                    html = bubble(icon, name, clean, css)
                    st.session_state.messages_html.append(html)

                # Render chat
                with chat_ph.container():
                    for html in st.session_state.messages_html:
                        st.markdown(html, unsafe_allow_html=True)

                # Actualizar archivos si el Developer entrego
                code_files = node_output.get("code_files")
                if code_files:
                    st.session_state.code_files = code_files

                # Marcar done al terminar
                if pipeline_key == "devops":
                    for k in st.session_state.statuses:
                        st.session_state.statuses[k] = "done"
                    pipeline_ph.markdown(
                        render_pipeline(st.session_state.statuses, st.session_state.chosen_dev),
                        unsafe_allow_html=True,
                    )
                elif qa_approved is not False:
                    st.session_state.statuses[pipeline_key] = "done"
                    pipeline_ph.markdown(
                        render_pipeline(st.session_state.statuses, st.session_state.chosen_dev),
                        unsafe_allow_html=True,
                    )

        st.session_state.running  = False
        st.session_state.finished = True
        _render_files(files_ph, st.session_state.code_files)


def _render_files(placeholder, code_files: dict):
    """Muestra los archivos generados con syntax highlighting y boton de descarga."""
    if not code_files:
        return

    EXT_LANG = {".html": "html", ".css": "css", ".js": "javascript",
                ".ts": "typescript", ".tsx": "typescript", ".json": "json",
                ".md": "markdown", ".toml": "toml", ".sh": "bash"}

    with placeholder.container():
        st.markdown("---")
        st.markdown("### 📁 Archivos generados")

        tabs = st.tabs(list(code_files.keys()))
        for tab, (fname, content) in zip(tabs, code_files.items()):
            with tab:
                ext  = Path(fname).suffix.lower()
                lang = EXT_LANG.get(ext, "text")
                st.code(content, language=lang)
                st.download_button(
                    label=f"⬇ Descargar {fname}",
                    data=content.encode("utf-8"),
                    file_name=fname,
                    mime="text/plain",
                    key=f"dl_{fname}",
                )


if __name__ == "__main__":
    main()
