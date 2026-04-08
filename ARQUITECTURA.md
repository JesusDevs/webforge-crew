# Arquitectura de WebForge-Crew

## Que es esto

Un sistema donde 6 agentes de IA trabajan en cadena para construir una pagina web completa.
Tu describes lo que quieres, ellos lo construyen solos.

---

## El equipo (agentes)

```
📋 Product Owner   →   define QUE se construye
🎨 UX Designer     →   define COMO se ve
🧠 Tech Lead       →   decide CON QUE se construye
💻 Developer       →   construye el codigo
🧪 QA Engineer     →   verifica que este bien
🚀 DevOps          →   empaqueta y entrega
```

---

## Flujo completo

```
Tu descripcion
      │
      ▼
┌─────────────┐
│  📋 PO      │  Lee tu solicitud y genera requisitos + user stories
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  🎨 UX      │  Define colores, tipografia, layout, componentes, responsive
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  🧠 Tech    │  Analiza requisitos y UX, elige el mejor Developer
│    Lead     │
└──────┬──────┘
       │
   que stack?
       │
   ┌───┴──────────────┐
   │                  │                  │
   ▼                  ▼                  ▼
[Vanilla]         [React]           [Next.js]
HTML/CSS/JS    React+TypeScript   Next.js 14
               +Tailwind          +TypeScript
                                  +Tailwind
   │                  │                  │
   └──────────────────┴──────────────────┘
                       │
                       ▼
              ┌─────────────────┐
              │   🧪 QA         │  Revisa: funcionalidad, codigo,
              │                 │  UX, responsive, a11y, seguridad
              └────────┬────────┘
                       │
              ┌────────┴────────┐
              │                 │
           APROBADO         RECHAZADO
              │                 │
              │         vuelve al Developer
              │         (maximo 3 intentos)
              │
              ▼
     ┌─────────────────┐
     │   🚀 DevOps     │  Genera config de deploy + guarda archivos
     └─────────────────┘
              │
              ▼
     output/tu-proyecto/
     ├── index.html
     ├── styles.css
     ├── main.js
     └── DEPLOY.md
```

---

## Como se comunican los agentes

Todos los agentes comparten un objeto llamado **State**. Es como una pizarra
donde cada agente lee lo que hicieron los anteriores y escribe su resultado.

```
┌─────────────────────────────────────────┐
│              WebForgeState              │
│                                         │
│  project_name      "Mi Cafeteria"       │
│  user_request      "Quiero una..."      │
│                                         │
│  requirements      [lista del PO]       │  ← escribe PO, leen todos
│  ux_specs          "Colores: #F5E..."   │  ← escribe UX, lee Developer
│  chosen_developer  "react"              │  ← escribe TechLead, lee workflow
│  code_files        {index.html: ...}   │  ← escribe Developer, lee QA
│  test_results      "APROBADO 9/10"     │  ← escribe QA
│  deployment_config "npm run build..."  │  ← escribe DevOps
│                                         │
│  iteration         2                    │  control de reintentos
│  qa_approved       true                 │  decision de flujo
│  feedback          "Falta el form..."  │  QA → Developer
└─────────────────────────────────────────┘
```

Ningun agente le habla directamente a otro. Todo pasa por el State.
LangGraph es el motor que mueve el State de nodo en nodo.

---

## La memoria vectorial (ChromaDB)

Ademas del State (que dura un proyecto), los agentes tienen una **memoria persistente**
entre proyectos usando ChromaDB.

```
Proyecto 1 ──► PO guarda requisitos en ChromaDB
Proyecto 1 ──► UX guarda specs en ChromaDB
Proyecto 1 ──► QA guarda resultado en ChromaDB

Proyecto 2 ──► Developer consulta: "como hice el header antes?"
                                           │
                                    ChromaDB responde
                                    con contexto relevante
```

Esto permite que con el tiempo los agentes mejoren basandose en proyectos anteriores.

```
WebForge-Crew/
└── output/
    └── chroma_db/       ← aqui vive la memoria persistente
```

---

## Como decide el Tech Lead

El Tech Lead tiene su logica en `prompts/tech_lead.md` (editable).
Compara el proyecto contra estos criterios:

```
¿Necesita SEO critico o SSR?          → Next.js
¿Mucha interactividad o estado?        → React
¿Landing page, portfolio, sitio info?  → Vanilla

¿Es rapido y sin dependencias          → Vanilla
lo mas importante?
```

El Tech Lead escribe exactamente `DECISION: react` (o vanilla/nextjs)
al final de su respuesta. El workflow lee esa palabra y enruta al Developer correcto.

---

## Los modelos de IA por agente

Cada agente usa el modelo mas adecuado para su tarea (configurable en `.env`):

```
Agente           Modelo default         Por que
────────────────────────────────────────────────────────
📋 PO            llama3.2               Bueno para analisis y redaccion
🎨 UX            llama3.2               Bueno para descripcion visual
🧠 Tech Lead     llama3.2               Bueno para razonamiento
💻 Vanilla Dev   codellama              Especializado en codigo general
⚛️  React Dev    qwen2.5-coder:7b       Mejor para TypeScript/JSX moderno
🔺 Next.js Dev   qwen2.5-coder:7b       Mejor para TypeScript/JSX moderno
🧪 QA            llama3.2               Bueno para analisis critico
🚀 DevOps        llama3.2               Bueno para instrucciones tecnicas
```

Para cambiar cualquier modelo, edita `.env`:
```bash
DEVELOPER_REACT_MODEL=deepseek-coder:6.7b
TECH_LEAD_MODEL=mistral-small:22b
```

---

## Como personalizar un agente

Cada agente tiene su prompt en un archivo `.md` en `/prompts/`.
**No necesitas tocar Python para cambiar el comportamiento.**

```
prompts/
├── po.md                ← cambia como el PO redacta requisitos
├── ux.md                ← cambia que incluye el UX en sus specs
├── tech_lead.md         ← cambia los criterios de decision del stack
├── developer_vanilla.md ← cambia el estilo de codigo Vanilla
├── developer_react.md   ← cambia el estilo de codigo React
├── developer_nextjs.md  ← cambia el estilo de codigo Next.js
├── qa.md                ← cambia que criterios evalua QA
└── devops.md            ← cambia que configuracion genera DevOps
```

Ejemplo: si quieres que el Developer React use `styled-components` en vez de Tailwind,
editas `prompts/developer_react.md` y cambias la linea del stack. Listo.

---

## Estructura de carpetas

```
WebForge-Crew/
│
├── main.py                  ← punto de entrada, CLI
│
├── prompts/                 ← system prompts editables (aqui personalizas)
│   ├── po.md
│   ├── ux.md
│   ├── tech_lead.md
│   ├── developer_vanilla.md
│   ├── developer_react.md
│   ├── developer_nextjs.md
│   ├── qa.md
│   └── devops.md
│
├── agents/                  ← logica de cada agente (Python)
│   ├── base.py              ← clase base: LLM + memoria + carga de .md
│   ├── po_agent.py
│   ├── ux_agent.py
│   ├── tech_lead_agent.py
│   ├── developer_agent.py   ← contiene Vanilla + React + Next.js
│   ├── qa_agent.py
│   └── devops_agent.py
│
├── graph/                   ← el grafo LangGraph
│   ├── state.py             ← definicion del State compartido
│   └── workflow.py          ← nodos, edges, enrutadores condicionales
│
├── memory/
│   └── vector_store.py      ← ChromaDB: guardar y buscar contexto
│
├── config/
│   ├── settings.py          ← lee variables del .env
│   └── models.py            ← fabrica de modelos (Ollama/Claude/OpenAI)
│
└── output/                  ← proyectos generados aqui
    ├── chroma_db/           ← memoria vectorial persistente
    └── Mi-Proyecto/
        ├── index.html
        ├── styles.css
        ├── main.js
        └── DEPLOY.md
```

---

## Tecnologias usadas

| Tecnologia | Rol |
|---|---|
| **LangGraph** | Motor del grafo: mueve el State entre agentes, maneja los condicionales |
| **LangChain** | Abstraccion para hablar con cualquier LLM con la misma interfaz |
| **Ollama** | Corre modelos de IA gratis y locales (llama3.2, codellama, qwen2.5-coder) |
| **ChromaDB** | Base de datos vectorial local para la memoria entre proyectos |
| **sentence-transformers** | Convierte texto en vectores para buscar en ChromaDB (local, sin API) |
| **uv** | Gestor de entorno Python: instala dependencias y corre el proyecto |
| **Rich** | Hace el output en terminal legible y con colores |

---

## Resumen en una linea por componente

- **State** → la pizarra compartida entre agentes
- **Agentes** → especialistas que leen el State, hacen su trabajo, escriben en el State
- **Workflow** → el director que decide quien habla y cuando
- **Prompts .md** → las instrucciones de cada agente, editables sin tocar codigo
- **ChromaDB** → la memoria de largo plazo del equipo
- **Ollama** → los cerebros (modelos de IA) que corren localmente gratis
