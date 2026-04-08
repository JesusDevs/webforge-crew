# Comandos de WebForge-Crew

## Setup (solo la primera vez)

```bash
# Clonar el repo
git clone https://github.com/JesusDevs/webforge-crew
cd webforge-crew

# Instalar dependencias (uv descarga Python automaticamente)
uv sync

# Copiar configuracion y editarla
cp .env.example .env
```

Edita `.env` y elige tu proveedor de IA:
```bash
AI_PROVIDER=ollama   # gratis, local — recomendado para empezar
```

Si usas Ollama, descarga los modelos:
```bash
ollama pull llama3.2
ollama pull codellama
ollama pull qwen2.5-coder:7b
```

---

## Correr el pipeline

```bash
# Modo interactivo (te pregunta proyecto y descripcion)
uv run python main.py

# Con argumentos directos
uv run python main.py --project "Mi Tienda" --request "E-commerce de ropa urbana con carrito de compras"

# Shortcut (alias recomendado, ver abajo)
webforge
```

---

## Ver los archivos generados

Los proyectos se guardan en:
```
output/<nombre-proyecto>/
├── index.html
├── styles.css
├── main.js        (o archivos React/Next.js)
└── DEPLOY.md
```

Ruta completa en Windows:
```
C:\Users\iorim\WebForge-Crew\output\<nombre-proyecto>\index.html
```

---

## Cambiar el comportamiento de un agente

No toques Python. Solo edita el `.md` del agente:

```bash
# Editar el Developer React
code prompts/developer_react.md

# Editar la logica del Tech Lead
code prompts/tech_lead.md
```

---

## Cambiar el modelo de IA

Edita `.env`:

```bash
# Usar Claude en vez de Ollama
AI_PROVIDER=claude
ANTHROPIC_API_KEY=sk-ant-...

# Cambiar modelo por agente (solo con Ollama)
DEVELOPER_REACT_MODEL=deepseek-coder:6.7b
TECH_LEAD_MODEL=mistral-small:22b
```

---

## Git — versionar cambios

```bash
# Ver estado del repo
git status

# Ver que cambio
git diff

# Guardar cambios de prompts
git add prompts/
git commit -m "feat: mejorar prompt del Developer React para usar styled-components"

# Guardar cambios de agentes
git add agents/ graph/
git commit -m "feat: agregar agente backend"

# Subir a GitHub
git push
```

---

## Crear alias para correr mas rapido

**Windows (PowerShell) — agregar a tu perfil:**
```powershell
# Abrir perfil
notepad $PROFILE

# Agregar esta linea
function webforge { uv run python C:\Users\iorim\WebForge-Crew\main.py @args }
```

Luego reinicia PowerShell y usa:
```bash
webforge
webforge --project "Landing" --request "Portfolio de fotografo"
```

---

## Limpiar memoria vectorial (ChromaDB)

Si quieres que los agentes empiecen sin contexto de proyectos anteriores:
```bash
# Borrar la base vectorial
rm -rf output/chroma_db/

# Se regenera automaticamente en el proximo run
uv run python main.py
```

---

## Comandos git utiles para este proyecto

```bash
# Ver historial de cambios en los prompts
git log --oneline prompts/

# Volver un prompt a una version anterior
git checkout abc1234 -- prompts/developer_react.md

# Comparar version actual con la anterior
git diff HEAD~1 prompts/developer_react.md

# Crear rama para experimentar con un agente nuevo
git checkout -b feat/agente-backend
```
