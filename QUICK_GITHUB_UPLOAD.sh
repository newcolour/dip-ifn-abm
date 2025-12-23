#!/bin/bash
# Quick GitHub Upload Script for DIP-IFN ABM

echo "🚀 DIP-IFN ABM - GitHub Upload Helper"
echo "====================================="
echo ""

# Check if in correct directory
if [ ! -f "run_gui.py" ]; then
    echo "❌ Error: Please run from /home/simone-bianco/Work/Sara directory"
    exit 1
fi

# Step 1: Git configuration
echo "Step 1: Configure Git"
echo "---------------------"
read -p "Enter your name: " GIT_NAME
read -p "Enter your email: " GIT_EMAIL

git config user.name "$GIT_NAME"
git config user.email "$GIT_EMAIL"

echo "✅ Git configured"
echo ""

# Step 2: Create commit
echo "Step 2: Creating initial commit..."
echo "-----------------------------------"

git commit -m "Initial commit: DIP-IFN Agent-Based Model with GUI

- Complete simulation framework (10 core modules, 3500+ lines)
- Comprehensive GUI for parameter configuration and visualization
- Python API, CLI, and Jupyter notebook interfaces
- Full test suite (5 tests, all passing)
- Extensive documentation (9 guides)

Features:
- 2D spatial agent-based modeling
- Wild-type virus and DIP dynamics
- Interferon generation and diffusion
- Parameter sweeps with parallel execution
- NWTrel and NWTNorm metrics
- Publication-quality plotting
"

if [ $? -eq 0 ]; then
    echo "✅ Commit created successfully"
else
    echo "❌ Commit failed"
    exit 1
fi

echo ""
echo "Step 3: Next Steps"
echo "------------------"
echo "1. Create a new repository on GitHub:"
echo "   https://github.com/new"
echo ""
echo "2. Name it: dip-ifn-abm"
echo "   Description: Agent-based model for DIP-IFN dynamics with GUI"
echo "   DO NOT initialize with README"
echo ""
echo "3. After creating, run these commands:"
echo ""
read -p "Enter your GitHub username: " GH_USERNAME
echo ""
echo "   git remote add origin https://github.com/$GH_USERNAME/dip-ifn-abm.git"
echo "   git push -u origin main"
echo ""
echo "✅ Repository ready to push!"
echo ""
echo "📖 See GITHUB_SETUP.md for detailed instructions"

