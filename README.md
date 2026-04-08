# WebForge-Crew 🤖⚡

> Equipo de 5 agentes IA que colaboran para forjar páginas web completas.
> Powered by LangGraph + Ollama (gratis) | Claude | OpenAI

```
PO 📋 ──► UX 🎨 ──► Developer 💻 ──► QA 🧪 ──► DevOps 🚀
                           ↑                  │
                           └──────────────────┘  (si QA rechaza)
```

## Agentes

| Agente | Rol | Modelo por defecto |
|--------|-----|-------------------|
| 📋 **Product Owner** | Requisitos y user stories | llama3.2 |
| 🎨 **UX Designer** | Paleta, layout, componentes | llama3.2 |
| 💻 **Developer** | HTML, CSS, JavaScript | codellama |
| 🧪 **QA Engineer** | Pruebas y validación | llama3.2 |
| 🚀 **DevOps** | Despliegue y entrega | llama3.2 |

## Setup rápido

```bash
# 1. Doble clic en setup.bat (Windows)
#    o manualmente:
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

## Configurar proveedor de IA

Edita `.env`:

```bash
# Ollama (gratis, local) — RECOMENDADO para empezar
AI_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434

# Claude (necesita API key)
AI_PROVIDER=claude
ANTHROPIC_API_KEY=sk-ant-...

# OpenAI o compatible (LM Studio, LocalAI, etc.)
AI_PROVIDER=openai
OPENAI_API_KEY=sk-...
```

## Modelos Ollama necesarios

```bash
ollama pull llama3.2    # PO, UX, QA, DevOps
ollama pull codellama   # Developer (mejor para código)

# Alternativas para mejor código:
ollama pull deepseek-coder
ollama pull qwen2.5-coder
```

## Uso

```bash
# Modo interactivo
python main.py

# Con argumentos
python main.py --project "Mi Portfolio" --request "Quiero un portfolio personal moderno con sección de proyectos, habilidades y contacto"
```

## Estructura del proyecto

```
WebForge-Crew/
├── agents/         # Los 5 agentes (PO, UX, Dev, QA, DevOps)
├── config/         # Modelos de IA y settings
├── graph/          # Grafo LangGraph (estado + workflow)
├── memory/         # ChromaDB — memoria vectorial compartida
├── output/         # Proyectos generados aquí
├── main.py         # Punto de entrada
├── .env            # Tu configuración (no subir a git)
└── setup.bat       # Setup automático Windows
```

## Memoria vectorial

Los agentes usan ChromaDB (local, gratis) para compartir contexto:
- El PO guarda los requisitos → el Developer puede consultarlos
- El UX guarda las specs → el Developer aplica el diseño
- El QA guarda el historial de reviews

## IDE recomendado

**VS Code** (gratis) — [descargar](https://code.visualstudio.com/)
- Abre la carpeta `WebForge-Crew/` y acepta las extensiones recomendadas

**PyCharm Community** (gratis, JetBrains) — [descargar](https://www.jetbrains.com/pycharm/download/)
