#!/usr/bin/env bash
# ═══════════════════════════════════════════════════════════════
#  NEXUS AI — Startup Script
#  Starts the FastAPI backend server
#  Usage: bash scripts/start.sh
# ═══════════════════════════════════════════════════════════════

set -e

# ── Colors ────────────────────────────────────────────────────
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo ""
echo -e "${BLUE}╔══════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║       NEXUS AI — Multi-Agent System      ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════╝${NC}"
echo ""

# ── Check Python ──────────────────────────────────────────────
if ! command -v python3 &>/dev/null; then
  echo -e "${RED}✗ Python3 not found. Please install Python 3.10+${NC}"
  exit 1
fi
echo -e "${GREEN}✓ Python3 found: $(python3 --version)${NC}"

# ── Check Ollama ──────────────────────────────────────────────
if ! command -v ollama &>/dev/null; then
  echo -e "${YELLOW}⚠  Ollama not found. Install from https://ollama.com${NC}"
  echo -e "${YELLOW}   The server will start but LLM calls will fail.${NC}"
else
  echo -e "${GREEN}✓ Ollama found: $(ollama --version 2>/dev/null || echo 'installed')${NC}"

  # Start Ollama serve in background if not already running
  if ! curl -s http://localhost:11434/api/tags &>/dev/null; then
    echo -e "${YELLOW}  Starting Ollama daemon…${NC}"
    ollama serve &>/dev/null &
    sleep 3
    echo -e "${GREEN}  Ollama daemon started.${NC}"
  else
    echo -e "${GREEN}✓ Ollama daemon already running.${NC}"
  fi
fi

# ── Activate virtual env if present ──────────────────────────
if [ -d "venv" ]; then
  source venv/bin/activate
  echo -e "${GREEN}✓ Virtual environment activated.${NC}"
fi

# ── Ensure dependencies installed ────────────────────────────
pip install -q -r requirements.txt
echo -e "${GREEN}✓ Dependencies OK.${NC}"

# ── Create memory store directory ────────────────────────────
mkdir -p memory_store

echo ""
echo -e "${BLUE}▶  Starting server on http://localhost:8000${NC}"
echo -e "${BLUE}   API docs: http://localhost:8000/docs${NC}"
echo -e "${BLUE}   Press Ctrl+C to stop.${NC}"
echo ""

# ── Launch FastAPI ────────────────────────────────────────────
python3 -m uvicorn backend.api.main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --reload \
  --reload-dir backend
