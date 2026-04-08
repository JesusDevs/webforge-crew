"""
WebForge-Crew — UI con streaming incremental + LangSmith live link.
Correr: uv run streamlit run ui.py
"""
import os
import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="WebForge-Crew", page_icon="⚡",
    layout="wide", initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');
html,body,.stApp{background:#0a0c10;font-family:'Inter',sans-serif;}
[data-testid="stSidebar"]{background:#0d0f14;border-right:1px solid #1e2130;}

/* Pipeline step en sidebar */
.step{display:flex;align-items:center;gap:10px;padding:9px 12px;border-radius:9px;margin:3px 0;border:1px solid transparent;font-size:13px;font-weight:500;transition:all .3s;}
.step-waiting{background:#111420;color:#2e3348;border-color:#1a1d2e;}
.step-running{background:#0d1a33;color:#60a5fa;border-color:#3b82f6;box-shadow:0 0 14px #3b82f618;animation:glow 1.3s infinite;}
.step-done   {background:#061a11;color:#34d399;border-color:#059669;}
.step-rejected{background:#1a0808;color:#f87171;border-color:#dc2626;}
.dot{width:7px;height:7px;border-radius:50%;flex-shrink:0;}
.dot-waiting{background:#2a2d40;}.dot-running{background:#3b82f6;animation:glow 1s infinite;}
.dot-done{background:#10b981;}.dot-rejected{background:#ef4444;}
@keyframes glow{0%,100%{opacity:.5;}50%{opacity:1;}}

/* Agent card */
.acard{border-radius:12px;padding:18px 20px;margin:10px 0;border:1px solid;}
.a-po     {background:#0d1020;border-color:#4f46e5;}
.a-ux     {background:#130d20;border-color:#7c3aed;}
.a-tl     {background:#0d1a2e;border-color:#0ea5e9;}
.a-dev    {background:#0a1a10;border-color:#059669;}
.a-qa-ok  {background:#061610;border-color:#10b981;}
.a-qa-fail{background:#1a0608;border-color:#ef4444;}
.a-devops {background:#161008;border-color:#f59e0b;}

.ahead{display:flex;align-items:center;gap:10px;margin-bottom:12px;padding-bottom:10px;border-bottom:1px solid rgba(255,255,255,.07);}
.aname{font-size:14px;font-weight:700;color:#e2e8f0;}
.arole{font-size:11px;color:#4a5568;margin-top:1px;}
.abadge{margin-left:auto;font-size:10px;font-weight:700;padding:3px 10px;border-radius:20px;}
.b-iter{background:#7c3aed22;color:#a78bfa;border:1px solid #7c3aed44;}
.b-ok  {background:#05966922;color:#34d399;border:1px solid #05966944;}
.b-fail{background:#dc262622;color:#f87171;border:1px solid #dc262644;}

.abody{font-size:13.5px;line-height:1.8;color:#c8cdd8;}

/* Feedback */
.fbbox{background:#1a0808;border:1px solid #7f1d1d;border-radius:8px;padding:14px 16px;margin:12px 0;font-size:13px;color:#fca5a5;}
.fbtitle{font-weight:700;color:#ef4444;font-size:11px;text-transform:uppercase;letter-spacing:.5px;margin-bottom:8px;}

/* Arrow between agents */
.arrow{text-align:center;color:#1e2130;font-size:18px;margin:2px 0;}

/* Title */
.ttl{font-size:26px;font-weight:800;color:#fff;letter-spacing:-.5px;}
.ttl span{color:#3b82f6;}
.sub{font-size:12px;color:#3a4060;margin-top:3px;}

/* Status pill */
.spill{display:inline-flex;align-items:center;gap:6px;background:#0d1a33;border:1px solid #1e3a6e;border-radius:20px;padding:5px 14px;font-size:12px;color:#60a5fa;margin-bottom:12px;}
.spill-done{background:#061a11;border-color:#1e4d32;color:#34d399;}
.spill-dot{width:6px;height:6px;border-radius:50%;background:currentColor;animation:glow .9s infinite;}

/* Progress bar override */
.stProgress>div>div{background:#3b82f6!important;}
</style>
""", unsafe_allow_html=True)

# ── Constantes ────────────────────────────────────────────────
PIPELINE = [
    ("po",        "📋", "Product Owner",  "Requisitos y user stories"),
    ("ux",        "🎨", "UX Designer",    "Paleta, layout, componentes"),
    ("tech_lead", "🧠", "Tech Lead",      "Elige el stack"),
    ("developer", "💻", "Developer",      "Escribe el código"),
    ("qa",        "🧪", "QA Engineer",    "Verifica calidad"),
    ("devops",    "🚀", "DevOps",         "Empaqueta y entrega"),
]
TOTAL_STEPS = len(PIPELINE)

DEV_LABELS = {
    "react":   ("⚛️",  "Dev React",   "React 18 · TypeScript · Tailwind"),
    "vanilla": ("💻",  "Dev Vanilla", "HTML5 · CSS3 · JavaScript"),
    "nextjs":  ("🔺",  "Dev Next.js", "Next.js 14 · TypeScript · Tailwind"),
}

CARD_CSS = {
    "po": "a-po", "ux": "a-ux", "tech_lead": "a-tl",
    "developer_vanilla": "a-dev", "developer_react": "a-dev", "developer_nextjs": "a-dev",
    "qa_ok": "a-qa-ok", "qa_fail": "a-qa-fail", "devops": "a-devops",
}

AGENT_CFG = {
    "po":                ("📋","Product Owner","Análisis de requisitos"),
    "ux":                ("🎨","UX Designer","Especificaciones de diseño"),
    "tech_lead":         ("🧠","Tech Lead","Decisión de stack tecnológico"),
    "developer_vanilla": ("💻","Dev Vanilla","HTML5 · CSS3 · JavaScript"),
    "developer_react":   ("⚛️","Dev React","React 18 · TypeScript · Tailwind"),
    "developer_nextjs":  ("🔺","Dev Next.js","Next.js 14 · TypeScript · Tailwind"),
    "qa":                ("🧪","QA Engineer","Revisión de calidad"),
    "devops":            ("🚀","DevOps","Configuración de despliegue"),
}

# ── Session state ─────────────────────────────────────────────
def init():
    defs = dict(
        running=False, finished=False,
        statuses={k:"waiting" for k,*_ in PIPELINE},
        events=[], code_files={},
        chosen_dev="", iteration=0,
        steps_done=0, current_agent_label="",
        ls_project=os.getenv("LANGCHAIN_PROJECT","webforge-crew"),
        ls_key=bool(os.getenv("LANGSMITH_API_KEY")),
    )
    for k,v in defs.items(): st.session_state.setdefault(k,v)

def reset():
    for k in ["running","finished","statuses","events","code_files",
              "chosen_dev","iteration","steps_done","current_agent_label"]:
        st.session_state.pop(k,None)
    init()

# ── Sidebar ───────────────────────────────────────────────────
def render_sidebar(sidebar_ph):
    steps_done = st.session_state.steps_done
    total      = TOTAL_STEPS
    pct        = int(steps_done / total * 100)

    with sidebar_ph.container():
        st.markdown("### ⚡ Pipeline")

        # Progress
        st.progress(pct / 100)
        st.markdown(
            f'<div style="font-size:11px;color:#3a4060;text-align:right;margin-top:-6px;margin-bottom:10px">'
            f'{steps_done}/{total} agentes · {pct}%</div>',
            unsafe_allow_html=True,
        )

        # Steps
        for key, emoji, name, desc in PIPELINE:
            status = st.session_state.statuses.get(key,"waiting")
            if key == "developer" and st.session_state.chosen_dev:
                icon, lbl, desc2 = DEV_LABELS.get(st.session_state.chosen_dev,(emoji,name,desc))
                emoji, name, desc = icon, lbl, desc2

            icon_map = {"waiting":"○","running":"◉","done":"✓","rejected":"✗"}
            st.markdown(f"""
            <div class="step step-{status}">
              <div class="dot dot-{status}"></div>
              <div style="flex:1">
                <div>{emoji} {name}</div>
                <div style="font-size:10px;color:#2a3040;margin-top:1px">{desc}</div>
              </div>
              <div style="font-size:14px">{icon_map[status]}</div>
            </div>""", unsafe_allow_html=True)

        # Iteracion QA
        if st.session_state.iteration > 1:
            st.markdown(f"""
            <div style="background:#1a0808;border:1px solid #7f1d1d;border-radius:8px;
                        padding:9px 12px;text-align:center;font-size:12px;color:#f87171;margin-top:8px">
              🔄 QA loop · iteración {st.session_state.iteration}
            </div>""", unsafe_allow_html=True)

        # LangSmith link
        st.markdown("---")
        if st.session_state.ls_key:
            proj = st.session_state.ls_project
            url  = f"https://smith.langchain.com/projects/{proj}"
            st.markdown(f"""
            <a href="{url}" target="_blank"
               style="display:flex;align-items:center;gap:8px;background:#0d1a33;
                      border:1px solid #1e3a6e;border-radius:8px;padding:10px 12px;
                      text-decoration:none;color:#60a5fa;font-size:12px;font-weight:600">
              🔬 Ver trazas en LangSmith ↗
              <span style="margin-left:auto;font-size:10px;color:#2a4060">proyecto: {proj}</span>
            </a>""", unsafe_allow_html=True)
        else:
            st.markdown(
                '<div style="font-size:11px;color:#2a3040;padding:8px">LangSmith no configurado — '
                'agrega LANGSMITH_API_KEY en .env</div>',
                unsafe_allow_html=True,
            )

        # Archivos si terminó
        if st.session_state.finished and st.session_state.code_files:
            st.markdown("---")
            st.markdown("**📁 Archivos generados**")
            for f in st.session_state.code_files:
                st.markdown(f"&nbsp;&nbsp;`{f}`")


# ── Render de un evento de agente ─────────────────────────────
def render_event(ev: dict):
    node     = ev["node"]
    content  = ev["content"]
    approved = ev.get("approved")
    iteration= ev.get("iteration", 1)
    feedback = ev.get("feedback", "")

    css_key = ("qa_ok" if approved else "qa_fail") if node == "qa" else node
    css     = CARD_CSS.get(css_key, "a-dev")
    emoji, name, role = AGENT_CFG.get(node, ("🤖", node, ""))

    badge = ""
    if node.startswith("developer") and iteration > 1:
        badge = f'<span class="abadge b-iter">iteración {iteration}</span>'
    elif node == "qa":
        badge = (f'<span class="abadge b-ok">✓ APROBADO</span>' if approved
                 else f'<span class="abadge b-fail">✗ RECHAZADO</span>')

    st.markdown(f"""
    <div class="acard {css}">
      <div class="ahead">
        <div style="font-size:22px">{emoji}</div>
        <div><div class="aname">{name}</div><div class="arole">{role}</div></div>
        {badge}
      </div>
    </div>""", unsafe_allow_html=True)

    # Contenido renderizado como markdown nativo
    with st.container():
        st.markdown(content)

    # Feedback cuando QA rechaza
    if node == "qa" and not approved and feedback:
        st.markdown(f"""
        <div class="fbbox">
          <div class="fbtitle">⬇ Feedback enviado al Developer</div>
          {feedback.replace(chr(10),'<br>')}
        </div>""", unsafe_allow_html=True)

    st.markdown('<div class="arrow">↓</div>', unsafe_allow_html=True)


# ── Main ──────────────────────────────────────────────────────
def main():
    init()

    # Header
    col_t, col_ls = st.columns([3,1])
    with col_t:
        st.markdown('<div class="ttl">⚡ Web<span>Forge</span>-Crew</div>', unsafe_allow_html=True)
        st.markdown('<div class="sub">Multi-agent AI pipeline · streaming en tiempo real</div>', unsafe_allow_html=True)

    # Sidebar placeholder (se actualiza en el loop)
    sidebar_ph = st.sidebar.empty()
    render_sidebar(sidebar_ph)

    st.markdown("---")

    # Formulario
    c1, c2 = st.columns([1, 2])
    with c1:
        project = st.text_input("Nombre del proyecto", placeholder="Mi Tienda Online",
                                disabled=st.session_state.running)
    with c2:
        request = st.text_area("Describe tu proyecto",
            placeholder="Qué quieres, para quién, secciones, estilo...",
            height=80, disabled=st.session_state.running)

    cb, cr, _ = st.columns([1,1,5])
    with cb:
        run = st.button("⚡ Construir", type="primary",
                        disabled=st.session_state.running, use_container_width=True)
    with cr:
        if st.button("↺ Nuevo", use_container_width=True): reset(); st.rerun()

    st.markdown("---")

    # Status pill
    status_ph = st.empty()

    def _pill(label="", done=False):
        if done:
            status_ph.markdown(
                '<div class="spill spill-done"><div class="spill-dot"></div>Pipeline completado</div>',
                unsafe_allow_html=True)
        elif label:
            status_ph.markdown(
                f'<div class="spill"><div class="spill-dot"></div>Trabajando · <b>{label}</b></div>',
                unsafe_allow_html=True)
        else:
            status_ph.empty()

    # ── Chat area — contenedor persistente (append mode) ──────
    # Renderizamos eventos previos al recargar
    chat_area = st.container()
    with chat_area:
        for ev in st.session_state.events:
            render_event(ev)
        if st.session_state.code_files and st.session_state.finished:
            _render_files(st.session_state.code_files)

    if st.session_state.finished:
        _pill(done=True)

    # ── Ejecutar pipeline ─────────────────────────────────────
    if run and project and request:
        reset()
        st.session_state.running = True
        _pill("Iniciando...")
        render_sidebar(sidebar_ph)

        from graph.workflow import build_graph, initial_state as make_state
        graph  = build_graph()
        gstate = make_state(project.strip(), request.strip())

        order = [k for k,*_ in PIPELINE]

        for chunk in graph.stream(gstate, stream_mode="updates"):
            for node_key, node_out in chunk.items():
                if node_key in ("__start__", "__end__"):
                    continue

                pk = "developer" if node_key.startswith("developer_") else node_key

                # Developer elegido
                if cd := node_out.get("chosen_developer"):
                    st.session_state.chosen_dev = cd

                # Iteracion
                if it := node_out.get("iteration"):
                    st.session_state.iteration = it

                # Actualizar statuses
                if pk in order:
                    idx = order.index(pk)
                    for prev in order[:idx]:
                        if st.session_state.statuses[prev] == "running":
                            st.session_state.statuses[prev] = "done"
                            st.session_state.steps_done = sum(
                                1 for s in st.session_state.statuses.values() if s == "done"
                            )

                qa_approved = node_out.get("qa_approved", None)
                if pk == "qa":
                    st.session_state.statuses["qa"] = "done" if qa_approved else "rejected"
                    if not qa_approved:
                        st.session_state.statuses["developer"] = "waiting"
                else:
                    st.session_state.statuses[pk] = "running"

                # Label actual
                cfg = AGENT_CFG.get(node_key, ("","",""))
                st.session_state.current_agent_label = f"{cfg[0]} {cfg[1]}"
                _pill(st.session_state.current_agent_label)

                # Sidebar actualizado
                render_sidebar(sidebar_ph)

                # ── Agregar mensaje al chat (append) ──────────
                for msg in node_out.get("messages", []):
                    raw     = msg.content if hasattr(msg,"content") else str(msg)
                    content = raw.split("\n\n",1)[-1] if "\n\n" in raw else raw
                    ev = dict(
                        node=node_key, content=content,
                        approved=qa_approved,
                        iteration=st.session_state.iteration,
                        feedback=node_out.get("feedback","") if pk == "qa" else "",
                    )
                    st.session_state.events.append(ev)
                    # ← solo el evento NUEVO va al chat (append)
                    with chat_area:
                        render_event(ev)

                # Code files
                if cf := node_out.get("code_files"):
                    st.session_state.code_files = cf

                # Marcar done
                if pk == "devops":
                    for k in st.session_state.statuses:
                        st.session_state.statuses[k] = "done"
                    st.session_state.steps_done = TOTAL_STEPS
                elif qa_approved is not False and pk != "qa":
                    st.session_state.statuses[pk] = "done"
                    st.session_state.steps_done = sum(
                        1 for s in st.session_state.statuses.values() if s=="done"
                    )

                render_sidebar(sidebar_ph)

        # Fin
        st.session_state.running  = False
        st.session_state.finished = True
        _pill(done=True)
        render_sidebar(sidebar_ph)
        with chat_area:
            _render_files(st.session_state.code_files)


def _render_files(code_files: dict):
    if not code_files: return
    EXT={".html":"html",".css":"css",".js":"javascript",
         ".ts":"typescript",".tsx":"typescript",".json":"json",
         ".md":"markdown",".toml":"toml",".sh":"bash"}
    st.markdown("---")
    st.markdown("### 📁 Archivos generados")
    tabs = st.tabs(list(code_files.keys()))
    for tab,(fname,content) in zip(tabs,code_files.items()):
        with tab:
            lang = EXT.get(Path(fname).suffix.lower(),"text")
            st.code(content, language=lang)
            st.download_button(
                f"⬇ Descargar {fname}", content.encode(),
                file_name=fname, key=f"dl_{fname}",
            )


if __name__ == "__main__":
    main()
