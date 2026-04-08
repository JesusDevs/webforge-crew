"""
Grafo principal de WebForge-Crew (LangGraph).

Flujo:
    START
      └─► PO ──► UX ──► TechLead ──┬─► Developer React   ─┐
                                    ├─► Developer Vanilla  ─┼─► QA ──┬─► DevOps ──► END
                                    └─► Developer Next.js  ─┘        │
                                              ▲                       │
                                              └───────────────────────┘
                                                (si QA rechaza, max MAX_ITERATIONS)
"""
from langgraph.graph import StateGraph, START, END
from graph.state import WebForgeState
from agents.po_agent        import ProductOwnerAgent
from agents.ux_agent        import UXAgent
from agents.tech_lead_agent import TechLeadAgent
from agents.developer_agent import VanillaDeveloperAgent, ReactDeveloperAgent, NextjsDeveloperAgent
from agents.qa_agent        import QAAgent
from agents.devops_agent    import DevOpsAgent
from config.settings        import MAX_ITERATIONS


# ── Instancias de agentes ────────────────────────────────────
_po         = ProductOwnerAgent()
_ux         = UXAgent()
_tech_lead  = TechLeadAgent()
_dev_vanilla = VanillaDeveloperAgent()
_dev_react   = ReactDeveloperAgent()
_dev_nextjs  = NextjsDeveloperAgent()
_qa         = QAAgent()
_devops     = DevOpsAgent()


# ── Nodos ────────────────────────────────────────────────────

def node_po(state: WebForgeState) -> dict:        return _po.run(state)
def node_ux(state: WebForgeState) -> dict:        return _ux.run(state)
def node_tech_lead(state: WebForgeState) -> dict: return _tech_lead.run(state)
def node_dev_vanilla(state: WebForgeState) -> dict: return _dev_vanilla.run(state)
def node_dev_react(state: WebForgeState) -> dict:   return _dev_react.run(state)
def node_dev_nextjs(state: WebForgeState) -> dict:  return _dev_nextjs.run(state)
def node_qa(state: WebForgeState) -> dict:        return _qa.run(state)
def node_devops(state: WebForgeState) -> dict:    return _devops.run(state)


# ── Enrutadores condicionales ────────────────────────────────

def route_tech_lead(state: WebForgeState) -> str:
    """Tech Lead decide qué Developer activar."""
    chosen = state.get("chosen_developer", "vanilla")
    routes = {"react": "developer_react", "nextjs": "developer_nextjs"}
    return routes.get(chosen, "developer_vanilla")


def route_after_qa(state: WebForgeState) -> str:
    """QA decide si va a DevOps o vuelve al mismo Developer."""
    approved  = state.get("qa_approved", False)
    iteration = state.get("iteration", 0)

    if approved or iteration >= MAX_ITERATIONS:
        return "devops"

    # Vuelve al developer que fue elegido por el Tech Lead
    chosen = state.get("chosen_developer", "vanilla")
    routes = {"react": "developer_react", "nextjs": "developer_nextjs"}
    return routes.get(chosen, "developer_vanilla")


# ── Construcción del grafo ───────────────────────────────────

def build_graph() -> StateGraph:
    graph = StateGraph(WebForgeState)

    # Registrar nodos
    graph.add_node("po",               node_po)
    graph.add_node("ux",               node_ux)
    graph.add_node("tech_lead",        node_tech_lead)
    graph.add_node("developer_vanilla", node_dev_vanilla)
    graph.add_node("developer_react",   node_dev_react)
    graph.add_node("developer_nextjs",  node_dev_nextjs)
    graph.add_node("qa",               node_qa)
    graph.add_node("devops",           node_devops)

    # Flujo lineal inicial
    graph.add_edge(START,        "po")
    graph.add_edge("po",         "ux")
    graph.add_edge("ux",         "tech_lead")

    # Tech Lead → Developer elegido
    graph.add_conditional_edges(
        "tech_lead",
        route_tech_lead,
        {
            "developer_vanilla": "developer_vanilla",
            "developer_react":   "developer_react",
            "developer_nextjs":  "developer_nextjs",
        },
    )

    # Todos los developers → QA
    graph.add_edge("developer_vanilla", "qa")
    graph.add_edge("developer_react",   "qa")
    graph.add_edge("developer_nextjs",  "qa")

    # QA → DevOps (ok) o Developer (rechazado, vuelve al mismo)
    graph.add_conditional_edges(
        "qa",
        route_after_qa,
        {
            "devops":            "devops",
            "developer_vanilla": "developer_vanilla",
            "developer_react":   "developer_react",
            "developer_nextjs":  "developer_nextjs",
        },
    )

    graph.add_edge("devops", END)
    return graph.compile()


def initial_state(project_name: str, user_request: str) -> WebForgeState:
    return WebForgeState(
        project_name=project_name,
        user_request=user_request,
        messages=[],
        requirements=[],
        ux_specs="",
        code_files={},
        test_results="",
        deployment_config="",
        chosen_developer="",
        developer_reason="",
        current_agent="",
        iteration=0,
        qa_approved=False,
        status="running",
        feedback="",
    )
