"""
WebForge-Crew — UI profesional con streaming en tiempo real.
Correr: uv run streamlit run ui.py
"""
import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="WebForge-Crew",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, .stApp { background:#0a0c10; font-family:'Inter',sans-serif; }

/* Sidebar */
[data-testid="stSidebar"] { background:#0d0f14; border-right:1px solid #1e2130; }

/* Pipeline card en sidebar */
.pipe-card {
  display:flex; align-items:center; gap:10px;
  padding:10px 14px; border-radius:10px; margin:4px 0;
  border:1px solid transparent; transition:all .3s;
  font-size:13px; font-weight:500;
}
.pipe-waiting  { background:#111420; color:#3a3f55; border-color:#1e2130; }
.pipe-running  { background:#0d1a33; color:#60a5fa; border-color:#3b82f6;
                 box-shadow:0 0 16px #3b82f622; animation:glow 1.4s infinite; }
.pipe-done     { background:#061a11; color:#34d399; border-color:#059669; }
.pipe-rejected { background:#1a0808; color:#f87171; border-color:#dc2626; }
.pipe-dot { width:8px;height:8px;border-radius:50%;flex-shrink:0; }
.dot-waiting  { background:#2a2d40; }
.dot-running  { background:#3b82f6; animation:glow 1s infinite; }
.dot-done     { background:#10b981; }
.dot-rejected { background:#ef4444; }
@keyframes glow {
  0%,100% { opacity:.6; } 50% { opacity:1; }
}

/* Agent message card */
.agent-msg {
  border-radius:12px; padding:18px 20px; margin:12px 0;
  border:1px solid; position:relative;
}
.agent-po       { background:#0d1020; border-color:#4f46e5; }
.agent-ux       { background:#130d20; border-color:#7c3aed; }
.agent-tl       { background:#0d1a2e; border-color:#0ea5e9; }
.agent-dev      { background:#0a1a10; border-color:#059669; }
.agent-qa-ok    { background:#061610; border-color:#10b981; }
.agent-qa-fail  { background:#1a0608; border-color:#ef4444; }
.agent-devops   { background:#161008; border-color:#f59e0b; }

.agent-header {
  display:flex; align-items:center; gap:10px;
  margin-bottom:14px; padding-bottom:10px;
  border-bottom:1px solid rgba(255,255,255,.07);
}
.agent-name { font-size:14px; font-weight:700; }
.agent-role { font-size:11px; color:#555; margin-top:1px; }
.agent-badge {
  margin-left:auto; font-size:10px; font-weight:700;
  padding:3px 10px; border-radius:20px;
}
.badge-iter { background:#7c3aed22; color:#a78bfa; border:1px solid #7c3aed44; }
.badge-ok   { background:#05966922; color:#34d399; border:1px solid #05966944; }
.badge-fail { background:#dc262622; color:#f87171; border:1px solid #dc262644; }

.agent-body { font-size:13.5px; line-height:1.75; color:#c8cdd8; }

/* Feedback box */
.feedback-box {
  background:#1a0a0a; border:1px solid #7f1d1d; border-radius:8px;
  padding:14px 16px; margin:16px 0; font-size:13px; color:#fca5a5;
}
.feedback-title { font-weight:700; color:#ef4444; margin-bottom:8px; font-size:12px; }

/* Connector */
.connector {
  display:flex; align-items:center; gap:8px;
  color:#2a2d40; font-size:12px; margin:2px 0 2px 20px;
}
.connector-line { flex:1; height:1px; background:#1e2130; }

/* Files tabs */
.stTabs [data-baseweb="tab"] { font-size:12px; }

/* Title */
.title-wrap { padding:8px 0 20px; }
.title-main { font-size:28px; font-weight:800; color:#fff; letter-spacing:-.5px; }
.title-main span { color:#3b82f6; }
.title-sub  { font-size:13px; color:#4a5060; margin-top:2px; }

/* Input styling */
.stTextInput input, .stTextArea textarea {
  background:#0d0f14 !important;
  border:1px solid #1e2130 !important;
  color:#c8cdd8 !important;
  border-radius:8px !important;
}
.stButton button {
  border-radius:8px !important; font-weight:600 !important;
}

/* Status bar */
.status-bar {
  background:#0d0f14; border:1px solid #1e2130; border-radius:10px;
  padding:10px 14px; font-size:12px; color:#4a5060; margin-bottom:16px;
}
.status-active { color:#60a5fa; font-weight:600; }
</style>
""", unsafe_allow_html=True)


# ── Config agentes ────────────────────────────────────────────

PIPELINE = [
    ("po",        "📋", "Product Owner",   "Define requisitos y user stories"),
    ("ux",        "🎨", "UX Designer",     "Paleta, layout, componentes, responsive"),
    ("tech_lead", "🧠", "Tech Lead",       "Elige el stack tecnológico"),
    ("developer", "💻", "Developer",       "Escribe el código"),
    ("qa",        "🧪", "QA Engineer",     "Verifica calidad y aprueba"),
    ("devops",    "🚀", "DevOps",          "Empaqueta y entrega"),
]

DEV_LABELS = {
    "react":   ("⚛️",  "Dev React",    "React 18 + TypeScript + Tailwind"),
    "vanilla": ("💻",  "Dev Vanilla",  "HTML5 + CSS3 + JavaScript"),
    "nextjs":  ("🔺",  "Dev Next.js",  "Next.js 14 + TypeScript + Tailwind"),
}

MSG_STYLE = {
    "po":                "agent-po",
    "ux":                "agent-ux",
    "tech_lead":         "agent-tl",
    "developer_vanilla": "agent-dev",
    "developer_react":   "agent-dev",
    "developer_nextjs":  "agent-dev",
    "qa_ok":             "agent-qa-ok",
    "qa_fail":           "agent-qa-fail",
    "devops":            "agent-devops",
}

AGENT_COLORS = {
    "po": "#4f46e5", "ux": "#7c3aed", "tech_lead": "#0ea5e9",
    "developer": "#059669", "qa": "#10b981", "devops": "#f59e0b",
}


# ── Session state ─────────────────────────────────────────────

def init():
    defs = dict(
        running=False, finished=False,
        statuses={k: "waiting" for k, *_ in PIPELINE},
        events=[],          # lista de dicts con info de cada evento
        code_files={},
        chosen_dev="",
        iteration=0,
        current_label="",
    )
    for k, v in defs.items():
        st.session_state.setdefault(k, v)

def reset():
    for k in ["running","finished","statuses","events","code_files","chosen_dev","iteration","current_label"]:
        st.session_state.pop(k, None)
    init()


# ── Sidebar — pipeline status ─────────────────────────────────

def render_sidebar():
    with st.sidebar:
        st.markdown("### ⚡ Pipeline")
        st.markdown("---")

        for key, emoji, name, desc in PIPELINE:
            status = st.session_state.statuses.get(key, "waiting")

            # Developer muestra el stack elegido
            if key == "developer" and st.session_state.chosen_dev:
                icon, lbl, desc = DEV_LABELS.get(st.session_state.chosen_dev, (emoji, name, desc))
                emoji, name = icon, lbl

            dot_class  = f"dot-{status}"
            card_class = f"pipe-{status}"
            icon_status = {"waiting":"○","running":"◉","done":"✓","rejected":"✗"}.get(status,"○")

            st.markdown(f"""
            <div class="pipe-card {card_class}">
              <div class="pipe-dot {dot_class}"></div>
              <div>
                <div>{emoji} {name}</div>
                <div style="font-size:10px;color:#333;margin-top:1px">{desc}</div>
              </div>
              <div style="margin-left:auto;font-size:16px">{icon_status}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")

        if st.session_state.iteration > 1:
            st.markdown(f"""
            <div style="background:#1a0a0a;border:1px solid #7f1d1d;border-radius:8px;
                        padding:10px;text-align:center;font-size:12px;color:#f87171">
              🔄 QA rechazó — iteración {st.session_state.iteration}
            </div>
            """, unsafe_allow_html=True)

        if st.session_state.finished:
            files = list(st.session_state.code_files.keys())
            if files:
                st.markdown("---")
                st.markdown("**📁 Archivos generados**")
                for f in files:
                    st.markdown(f"&nbsp;&nbsp;`{f}`")


# ── Render de un evento de agente ─────────────────────────────

def render_event(ev: dict):
    node     = ev["node"]
    content  = ev["content"]
    approved = ev.get("approved", None)
    iteration= ev.get("iteration", 1)
    feedback = ev.get("feedback", "")

    # Determinar estilo
    if node == "qa":
        style_key = "qa_ok" if approved else "qa_fail"
    else:
        style_key = node if node in MSG_STYLE else "developer_vanilla"
    css = MSG_STYLE.get(style_key, "agent-dev")

    # Info del agente
    cfg = {
        "po":               ("📋","Product Owner","Análisis de requisitos"),
        "ux":               ("🎨","UX Designer","Especificaciones de diseño"),
        "tech_lead":        ("🧠","Tech Lead","Decisión de stack tecnológico"),
        "developer_vanilla":("💻","Dev Vanilla","HTML5 · CSS3 · JavaScript"),
        "developer_react":  ("⚛️","Dev React","React 18 · TypeScript · Tailwind"),
        "developer_nextjs": ("🔺","Dev Next.js","Next.js 14 · TypeScript · Tailwind"),
        "qa":               ("🧪","QA Engineer","Revisión de calidad"),
        "devops":           ("🚀","DevOps","Configuración de despliegue"),
    }
    emoji, name, role = cfg.get(node, ("🤖", node, ""))

    # Badge
    badge = ""
    if node.startswith("developer") and iteration > 1:
        badge = f'<span class="agent-badge badge-iter">iteración {iteration}</span>'
    elif node == "qa":
        if approved:
            badge = f'<span class="agent-badge badge-ok">✓ APROBADO</span>'
        else:
            badge = f'<span class="agent-badge badge-fail">✗ RECHAZADO</span>'

    # Cuerpo del mensaje — renderizar markdown limpio
    body = content.strip()

    st.markdown(f"""
    <div class="agent-msg {css}">
      <div class="agent-header">
        <div style="font-size:22px">{emoji}</div>
        <div>
          <div class="agent-name">{name}</div>
          <div class="agent-role">{role}</div>
        </div>
        {badge}
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Contenido en markdown nativo de Streamlit (renderiza código, listas, etc.)
    with st.container():
        st.markdown(
            f'<div class="agent-body">', unsafe_allow_html=True
        )
        st.markdown(body)
        st.markdown('</div>', unsafe_allow_html=True)

    # Feedback de QA al Developer
    if node == "qa" and not approved and feedback:
        st.markdown(f"""
        <div class="feedback-box">
          <div class="feedback-title">⬇ ENVIANDO ESTE FEEDBACK AL DEVELOPER</div>
          {feedback.replace(chr(10),'<br>')}
        </div>
        """, unsafe_allow_html=True)

    # Conector visual
    st.markdown("""
    <div class="connector">
      <div class="connector-line"></div>
    </div>
    """, unsafe_allow_html=True)


# ── Main ──────────────────────────────────────────────────────

def main():
    init()
    render_sidebar()

    # Header
    st.markdown("""
    <div class="title-wrap">
      <div class="title-main">⚡ Web<span>Forge</span>-Crew</div>
      <div class="title-sub">Equipo de agentes IA para construir páginas web · streaming en tiempo real</div>
    </div>
    """, unsafe_allow_html=True)

    # Formulario
    c1, c2 = st.columns([1, 2])
    with c1:
        project = st.text_input("Nombre del proyecto", placeholder="Mi Tienda Online",
                                disabled=st.session_state.running)
    with c2:
        request = st.text_area("Describe tu proyecto",
            placeholder="Qué quieres construir, para quién, qué secciones necesitas, qué estilo...",
            height=80, disabled=st.session_state.running)

    cb, cr, _ = st.columns([1, 1, 5])
    with cb:
        run = st.button("⚡ Construir", type="primary", disabled=st.session_state.running,
                        use_container_width=True)
    with cr:
        if st.button("↺ Nuevo", use_container_width=True):
            reset(); st.rerun()

    st.markdown("---")

    # Status bar
    status_ph = st.empty()
    chat_ph   = st.empty()

    def _refresh_status(label=""):
        active = label or st.session_state.current_label
        if active:
            status_ph.markdown(f"""
            <div class="status-bar">
              Pipeline activo · <span class="status-active">{active}</span>
            </div>""", unsafe_allow_html=True)
        elif st.session_state.finished:
            status_ph.markdown("""
            <div class="status-bar" style="color:#10b981;border-color:#059669">
              ✓ Pipeline completado exitosamente
            </div>""", unsafe_allow_html=True)

    # Renderizar eventos previos
    def _render_all_events():
        with chat_ph.container():
            for ev in st.session_state.events:
                render_event(ev)
            if st.session_state.code_files and st.session_state.finished:
                _render_files(st.session_state.code_files)

    if st.session_state.events:
        _refresh_status()
        _render_all_events()

    # ── Ejecutar ──────────────────────────────────────────────
    if run and project and request:
        reset()
        st.session_state.running = True
        _refresh_status("Iniciando...")

        from graph.workflow import build_graph, initial_state as make_state
        graph  = build_graph()
        gstate = make_state(project.strip(), request.strip())

        for chunk in graph.stream(gstate, stream_mode="updates"):
            for node_key, node_out in chunk.items():
                if node_key in ("__start__", "__end__"):
                    continue

                # Clave del pipeline
                pk = "developer" if node_key.startswith("developer_") else node_key

                # Developer elegido
                if cd := node_out.get("chosen_developer"):
                    st.session_state.chosen_dev = cd
                    # Actualizar label del developer en pipeline
                    if cd in DEV_LABELS:
                        icon, lbl, _ = DEV_LABELS[cd]
                        for i, (k, e, n, d) in enumerate(PIPELINE):
                            if k == "developer":
                                PIPELINE[i] = ("developer", icon, lbl, d)

                # Iteracion
                if it := node_out.get("iteration"):
                    st.session_state.iteration = it

                # Actualizar statuses
                order = [k for k,*_ in PIPELINE]
                if pk in order:
                    idx = order.index(pk)
                    for prev in order[:idx]:
                        if st.session_state.statuses[prev] == "running":
                            st.session_state.statuses[prev] = "done"

                qa_approved = node_out.get("qa_approved", None)
                if pk == "qa":
                    st.session_state.statuses["qa"] = "done" if qa_approved else "rejected"
                    if not qa_approved:
                        st.session_state.statuses["developer"] = "waiting"
                else:
                    st.session_state.statuses[pk] = "running"

                # Status label
                label_map = {k: f"{e} {n}" for k,e,n,_ in PIPELINE}
                st.session_state.current_label = label_map.get(pk, pk)
                _refresh_status()

                # Extraer contenido del mensaje
                for msg in node_out.get("messages", []):
                    raw = msg.content if hasattr(msg, "content") else str(msg)
                    # Quitar el prefijo [emoji Nombre] que el agente añade
                    content = raw.split("\n\n", 1)[-1] if "\n\n" in raw else raw

                    ev = dict(
                        node=node_key,
                        content=content,
                        approved=qa_approved,
                        iteration=st.session_state.iteration,
                        feedback=node_out.get("feedback", "") if pk == "qa" else "",
                    )
                    st.session_state.events.append(ev)

                # Code files
                if cf := node_out.get("code_files"):
                    st.session_state.code_files = cf

                # Marcar done
                if pk == "devops":
                    for k in st.session_state.statuses:
                        st.session_state.statuses[k] = "done"
                elif qa_approved is not False and pk != "qa":
                    st.session_state.statuses[pk] = "done"

                _render_all_events()

        st.session_state.running  = False
        st.session_state.finished = True
        st.session_state.current_label = ""
        _refresh_status()
        _render_all_events()


def _render_files(code_files: dict):
    EXT = {".html":"html",".css":"css",".js":"javascript",
           ".ts":"typescript",".tsx":"typescript",".json":"json",
           ".md":"markdown",".toml":"toml",".sh":"bash"}
    st.markdown("---")
    st.markdown("### 📁 Archivos generados")
    tabs = st.tabs(list(code_files.keys()))
    for tab, (fname, content) in zip(tabs, code_files.items()):
        with tab:
            lang = EXT.get(Path(fname).suffix.lower(), "text")
            st.code(content, language=lang)
            st.download_button(
                f"⬇ Descargar {fname}", content.encode(),
                file_name=fname, key=f"dl_{fname}",
            )


if __name__ == "__main__":
    main()
