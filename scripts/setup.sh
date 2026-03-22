#!/usr/bin/env bash
# ═══════════════════════════════════════════════════════════════
#  NEXUS AI — First-Time Setup Script
#  Run ONCE to prepare your environment.
#  Usage: bash scripts/setup.sh
# ═══════════════════════════════════════════════════════════════

set -e
GREEN='\033[0;32m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; NC='\033[0m'

echo ""
echo "════════════════════════════════════════"
echo " NEXUS AI First-Time Setup"
echo "════════════════════════════════════════"
echo ""

# ── 1. Python version check ───────────────────────────────────
PYTHON_VERSION=$(python3 -c 'import sys; print(sys.version_info.minor)')
if [ "$PYTHON_VERSION" -lt 10 ]; then
  echo -e "${RED}✗ Python 3.10+ required. You have Python 3.$PYTHON_VERSION${NC}"
  exit 1
fi
echo -e "${GREEN}✓ Python version OK.${NC}"

# ── 2. Create virtual environment ────────────────────────────
echo "Creating virtual environment (venv)…"
python3 -m venv venv
source venv/bin/activate
echo -e "${GREEN}✓ venv created and activated.${NC}"

# ── 3. Upgrade pip ───────────────────────────────────────────
pip install --upgrade pip --quiet
echo -e "${GREEN}✓ pip upgraded.${NC}"

# ── 4. Install Python packages ───────────────────────────────
echo "Installing Python packages…"
pip install -r requirements.txt --quiet
echo -e "${GREEN}✓ All packages installed.${NC}"

# ── 5. Copy .env ─────────────────────────────────────────────
if [ ! -f .env ]; then
  cp .env.example .env
  echo -e "${GREEN}✓ .env created from .env.example.${NC}"
fi

# ── 6. Create memory_store directory ─────────────────────────
mkdir -p memory_store
echo -e "${GREEN}✓ memory_store/ directory created.${NC}"

# ── 7. Ollama check ──────────────────────────────────────────
echo ""
if command -v ollama &>/dev/null; then
  echo -e "${GREEN}✓ Ollama is installed.${NC}"
  echo ""
  echo "Pulling llama3 model (this may take a few minutes)…"
  ollama pull llama3
  echo -e "${GREEN}✓ llama3 model ready.${NC}"
else
  echo -e "${YELLOW}⚠  Ollama not found.${NC}"
  echo ""
  echo "  Install Ollama manually:"
  echo "  → Linux/Mac: curl -fsSL https://ollama.com/install.sh | sh"
  echo "  → Windows:   https://ollama.com/download"
  echo ""
  echo "  Then pull a model:"
  echo "  → ollama pull llama3"
  echo ""
fi

# ── Done ──────────────────────────────────────────────────────
echo ""
echo "════════════════════════════════════════"
echo -e "${GREEN} Setup complete!${NC}"
echo ""
echo " To start the system:"
echo "   source venv/bin/activate"
echo "   bash scripts/start.sh"
echo ""
echo " Then open: http://localhost:8000"
echo "════════════════════════════════════════"
echo ""
