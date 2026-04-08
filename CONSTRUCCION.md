# Como se construyo WebForge-Crew

Guia paso a paso de todo lo que se hizo para levantar este proyecto desde cero.

---

## 1. Que es este proyecto

Un sistema multi-agente con **LangGraph** donde 5 agentes de IA colaboran para
generar paginas web completas. Cada agente tiene un rol especifico y se comunican
a traves de un estado compartido.

```
PO → UX → Developer → QA → DevOps
              ↑           |
              └───────────┘  (si QA rechaza el codigo, max 3 intentos)
```

---

## 2. Tecnologias elegidas y por que

| Tecnologia | Por que se eligio |
|---|---|
| **LangGraph** | Orquesta el flujo entre agentes con estado compartido tipado |
| **Ollama** | Modelos de IA gratis y locales, sin pagar API |
| **ChromaDB** | Base de datos vectorial local para memoria entre agentes |
| **sentence-transformers** | Embeddings locales (all-MiniLM-L6-v2), sin internet ni API key |
| **uv** | Gestor de entornos Python rapido y portable |
| **Rich** | Output bonito en terminal |

---

## 3. Estructura de archivos creada

```
WebForge-Crew/
├── pyproject.toml          # Dependencias (uv las instala automatico)
├── .env.example            # Plantilla de configuracion
├── .env                    # Tu configuracion local (no subir a git)
├── main.py                 # Punto de entrada, CLI interactivo
│
├── config/
│   ├── settings.py         # Lee variables del .env
│   └── models.py           # Fabrica de modelos: Ollama | Claude | OpenAI
│
├── agents/
│   ├── base.py             # Clase base: LLM + memoria vectorial
│   ├── po_agent.py         # Product Owner: genera requisitos
│   ├── ux_agent.py         # UX Designer: paleta, layout, componentes
│   ├── developer_agent.py  # Developer: escribe HTML/CSS/JS
│   ├── qa_agent.py         # QA: revisa el codigo y aprueba/rechaza
│   └── devops_agent.py     # DevOps: configuracion de despliegue + guarda archivos
│
├── graph/
│   ├── state.py            # WebForgeState (TypedDict compartido)
│   └── workflow.py         # Grafo LangGraph: nodos + condicionales
│
├── memory/
│   └── vector_store.py     # ChromaDB: guardar y buscar contexto entre agentes
│
└── output/                 # Aqui se guardan los proyectos generados
    └── Landing_Page_Cafe/
        ├── index.html
        ├── styles.css
        ├── main.js
        └── DEPLOY.md
```

---

## 4. Pasos para construirlo

### Paso 1 — Verificar herramientas disponibles

```bash
# Verificar que Ollama ya estaba instalado con modelos
ollama list
# Resultado: llama3.2, codellama, y otros ya presentes

# Verificar que uv estaba instalado
uv --version
# Resultado: uv 0.11.3
```

### Paso 2 — Crear la carpeta del proyecto

```bash
mkdir C:\Users\iorim\WebForge-Crew
cd C:\Users\iorim\WebForge-Crew
mkdir config agents graph memory tools output
```

### Paso 3 — Configurar pyproject.toml (dependencias con uv)

Se creo `pyproject.toml` en lugar de `requirements.txt` para que `uv` gestione
todo automaticamente. Las dependencias clave:

```toml
[project]
name = "webforge-crew"
requires-python = ">=3.11,<3.14"
dependencies = [
    "langgraph>=0.2.0",
    "langchain-ollama>=0.2.0",
    "langchain-anthropic>=0.2.0",
    "chromadb>=0.5.0",
    "sentence-transformers>=3.0.0",
    "rich>=13.0.0",
    ...
]
```

### Paso 4 — Instalar dependencias

```bash
uv sync
# uv descarga Python 3.13 automaticamente si no hay uno compatible
# Instala 132 paquetes en el .venv local
```

### Paso 5 — Diseno del estado compartido (graph/state.py)

El estado es un `TypedDict` que todos los agentes leen y escriben:

```python
class WebForgeState(TypedDict):
    project_name: str
    user_request: str
    messages: Annotated[list, add_messages]  # historial de conversacion
    requirements: list[str]    # del PO
    ux_specs: str              # del UX
    code_files: dict[str, str] # del Developer {archivo: contenido}
    test_results: str          # del QA
    deployment_config: str     # del DevOps
    iteration: int             # contador de reintentos
    qa_approved: bool          # QA aprobo?
    feedback: str              # feedback de QA al Developer
```

### Paso 6 — Fabrica de modelos (config/models.py)

Un solo punto de configuracion para cambiar entre proveedores:

```python
# En .env:  AI_PROVIDER=ollama | claude | openai

def get_model(agent_role: str) -> BaseChatModel:
    if AI_PROVIDER == "ollama":
        return ChatOllama(model=AGENT_MODELS[agent_role])
    elif AI_PROVIDER == "claude":
        return ChatAnthropic(model=CLAUDE_MODEL)
    elif AI_PROVIDER == "openai":
        return ChatOpenAI(model=OPENAI_MODEL)
```

Cada agente puede usar un modelo distinto (por ejemplo, `codellama` para el Developer).

### Paso 7 — Memoria vectorial compartida (memory/vector_store.py)

ChromaDB persiste en disco. Todos los agentes pueden guardar y consultar:

```python
# El PO guarda los requisitos:
vector_store.save("po", "Requisitos del proyecto: ...")

# El Developer consulta contexto relevante:
vector_store.search("codigo HTML para cafeteria", n_results=3)
```

Los embeddings son locales con `sentence-transformers/all-MiniLM-L6-v2` (no necesita API).

### Paso 8 — Los 5 agentes (agents/)

Cada agente hereda de `BaseAgent` que provee:
- `self.llm` — el modelo de IA configurado
- `self.remember(content)` — guarda en ChromaDB
- `self.recall(query)` — busca en ChromaDB
- `self._chat(system, user)` — llama al LLM

Cada agente implementa `.run(state) -> dict` que retorna solo los campos
del estado que modifica.

| Agente | System prompt enfocado en... | Modelo |
|---|---|---|
| ProductOwnerAgent | Requisitos funcionales y user stories | llama3.2 |
| UXAgent | Paleta HEX, layout wireframe, componentes CSS | llama3.2 |
| DeveloperAgent | Codigo completo HTML/CSS/JS con marcadores para extraer archivos | codellama |
| QAAgent | Revision: funcionalidad, accesibilidad, responsive, seguridad | llama3.2 |
| DevOpsAgent | Nginx, Docker, Netlify/Vercel, guarda archivos en disco | llama3.2 |

### Paso 9 — Grafo LangGraph (graph/workflow.py)

```python
graph = StateGraph(WebForgeState)

graph.add_node("po",        node_po)
graph.add_node("ux",        node_ux)
graph.add_node("developer", node_developer)
graph.add_node("qa",        node_qa)
graph.add_node("devops",    node_devops)

# Flujo principal
graph.add_edge(START, "po")
graph.add_edge("po",  "ux")
graph.add_edge("ux",  "developer")
graph.add_edge("developer", "qa")

# Condicional: QA aprueba -> DevOps, rechaza -> Developer (max 3 veces)
graph.add_conditional_edges("qa", route_after_qa,
    {"devops": "devops", "developer": "developer"})

graph.add_edge("devops", END)
```

### Paso 10 — Primer run exitoso

```bash
uv run python main.py \
  --project "Landing Page Cafe" \
  --request "Landing page para cafeteria artesanal Cafe Roast..."
```

**Resultado:**
```
output/Landing_Page_Cafe/
  ├── index.html
  ├── styles.css
  ├── main.js
  └── DEPLOY.md
```

---

## 5. Problemas que se resolvieron

### Error de codificacion Windows (cp1252)

El banner ASCII con caracteres especiales crasheaba en Windows.

**Solucion:** Forzar UTF-8 al inicio de `main.py`:
```python
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
```

### Python 3.14 incompatible con pydantic-v1

LangChain usa internamente pydantic v1 que no soporta Python 3.14.

**Solucion:** Restringir en `pyproject.toml`:
```toml
requires-python = ">=3.11,<3.14"
```
`uv` baja automaticamente a Python 3.13.

---

## 6. Correr el proyecto

```bash
cd C:\Users\iorim\WebForge-Crew

# Primera vez
uv sync

# Modo interactivo
uv run python main.py

# Con argumentos
uv run python main.py --project "Mi Tienda" --request "E-commerce de ropa..."
```

---

## 7. Cambiar el proveedor de IA

Edita `.env` y cambia `AI_PROVIDER`:

```bash
# Ollama (gratis, ya funciona)
AI_PROVIDER=ollama
DEVELOPER_MODEL=qwen2.5-coder   # tienes este instalado, mejor para codigo

# Claude
AI_PROVIDER=claude
ANTHROPIC_API_KEY=sk-ant-...

# OpenAI o LM Studio
AI_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_BASE_URL=http://localhost:1234/v1  # para LM Studio local
```

---

## 8. Modelos Ollama recomendados (ya los tienes instalados)

```
llama3.2         → PO, UX, QA, DevOps
codellama        → Developer (codigo general)
qwen2.5-coder    → Developer (mejor opcion para codigo web)
deepseek-coder   → Developer (alternativa)
```

Para cambiar el modelo del Developer en `.env`:
```bash
DEVELOPER_MODEL=qwen2.5-coder
```
