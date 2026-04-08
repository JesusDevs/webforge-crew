"""
Configuración central de WebForge-Crew.
Lee variables de .env y expone settings tipados.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ── Proveedor ────────────────────────────────────────────────
AI_PROVIDER: str = os.getenv("AI_PROVIDER", "ollama").lower()

# ── Ollama ───────────────────────────────────────────────────
OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
AGENT_MODELS = {
    "po":               os.getenv("PO_MODEL",               "llama3.2"),
    "ux":               os.getenv("UX_MODEL",               "llama3.2"),
    "tech_lead":        os.getenv("TECH_LEAD_MODEL",        "llama3.2"),
    "developer":        os.getenv("DEVELOPER_MODEL",        "codellama"),        # Vanilla
    "developer_react":  os.getenv("DEVELOPER_REACT_MODEL",  "qwen2.5-coder:7b"),
    "developer_nextjs": os.getenv("DEVELOPER_NEXTJS_MODEL", "qwen2.5-coder:7b"),
    "qa":               os.getenv("QA_MODEL",               "llama3.2"),
    "devops":           os.getenv("DEVOPS_MODEL",           "llama3.2"),
}

# ── Claude ───────────────────────────────────────────────────
ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL: str      = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6")

# ── OpenAI ───────────────────────────────────────────────────
OPENAI_API_KEY:  str = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
OPENAI_MODEL:    str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# ── Vector DB ────────────────────────────────────────────────
CHROMA_PERSIST_DIR:  str = os.getenv("CHROMA_PERSIST_DIR", "./output/chroma_db")
CHROMA_COLLECTION:   str = os.getenv("CHROMA_COLLECTION",  "webforge_memory")

# ── Proyecto ─────────────────────────────────────────────────
OUTPUT_DIR:      Path = Path(os.getenv("OUTPUT_DIR", "./output"))
MAX_ITERATIONS:  int  = int(os.getenv("MAX_ITERATIONS", "3"))

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
