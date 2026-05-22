<div align="center">

# 🧠 Reasoning Chain Viz
### Visualize How AI Thinks

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Made with ❤️](https://img.shields.io/badge/Made%20with-❤️-red.svg)]()

**Parse, visualize, and compare chain-of-thought reasoning from frontier AI models**

*MiMo · DeepSeek-R1 · QwQ · Custom Models*

</div>

---

## 🎯 What Is This?

Modern reasoning models like **MiMo**, **DeepSeek-R1**, and **QwQ** don't just give answers — they *think*. They plan, calculate, verify, backtrack, and reflect. But all that reasoning is buried inside opaque text blocks.

**Reasoning Chain Viz** extracts, structures, and visualizes that hidden reasoning process so you can actually *see* how AI models think through problems.

## ✨ Features

- 🔍 **Parse** reasoning chains from multiple model formats
- 🌳 **Visualize** reasoning as interactive tree structures
- 📊 **Analyze** reasoning patterns (backtracking, verification, depth)
- ⚖️ **Compare** how different models approach the same problem
- 📤 **Export** to HTML reports, JSON, and Markdown
- 🎨 **Beautiful** terminal output with color coding

## 📸 Preview

### Reasoning Tree Visualization
```
🧠 Problem: What is 17 × 24?

├── 📋 Step 1 [PLANNING] Break down the multiplication
│   ├── "I'll decompose 17 × 24 into simpler parts"
│   └── Confidence: ██████████ 85%
│
├── 🔢 Step 2 [CALCULATION] Compute 17 × 20
│   ├── 17 × 20 = 340
│   └── Confidence: ██████████ 95%
│
├── 🔢 Step 3 [CALCULATION] Compute 17 × 4
│   ├── 17 × 4 = 68
│   └── Confidence: █████████░ 90%
│
├── ✅ Step 4 [VERIFICATION] Check: 340 + 68
│   ├── 340 + 68 = 408
│   ├── "Let me verify: 17 × 25 = 425, minus 17 = 408 ✓"
│   └── Confidence: ██████████ 98%
│
└── 🎯 Step 5 [CONCLUSION] Final answer: 408
    └── Confidence: ██████████ 97%
```

### Confidence Heat Map
```
Step  │ Confidence │ Visualization
──────┼────────────┼──────────────────────────
  1   │    85%     │ ████████▓░░░░░░
  2   │    95%     │ █████████████▓░
  3   │    90%     │ █████████████░░
  4   │    98%     │ ██████████████▓
  5   │    97%     │ ██████████████▓
```

### Model Comparison
```
  MiMo vs DeepSeek-R1 vs QwQ — Problem: "Solve x² + 5x + 6 = 0"

  MiMo          DeepSeek-R1       QwQ
  ─────         ───────────       ───
  Planning ✅    Planning ✅        Planning ✅
  Factor ✅      Quadratic Fml ✅  Factor ✅
  Verify ❌      Substitute ✅     Verify ✅
  Answer ✅      Check ± ✅        Verify ✅
                 Answer ✅          Answer ✅

  Verifications: MiMo=0  DeepSeek=2  QwQ=2
  Steps:         MiMo=3  DeepSeek=4  QwQ=4
  Pattern:  MiMo=efficient  DeepSeek=thorough  QwQ=cautious
```

## 🚀 Installation

```bash
# From PyPI (coming soon)
pip install reasoning-chain-viz

# From source (recommended)
git clone https://github.com/AXA3743/reasoning-chain-viz.git
cd reasoning-chain-viz
pip install -e .
```

## 📖 Quick Start

### Command Line

```bash
# Parse and visualize a single reasoning chain
reasonviz analyze output.txt --model mimo

# Compare two models side-by-side
reasonviz compare mimo_output.txt deepseek_output.txt --model1 mimo --model2 deepseek

# Generate HTML report
reasonviz report output.txt --model mimo --output report.html

# Run the demo with sample chains
reasonviz demo
```

### Python API

```python
from src.chain_parser import ReasoningChainParser
from src.chain_visualizer import ReasoningVisualizer
from src.pattern_analyzer import PatternAnalyzer
from src.comparison import ReasoningComparator
from src.export import Exporter

# Parse a reasoning chain
parser = ReasoningChainParser(model_type="mimo")
chain = parser.parse("""
<think>
Let me think about this step by step.
First, I need to understand what's being asked...
</think>
<think>
Breaking down the problem into parts...
Actually, wait. Let me reconsider my approach.
</think>
<think>
The correct approach is...
I can verify this by substituting back...
✓ Confirmed.
</think>
Final answer is 42.
""")

# Visualize as tree
viz = ReasoningVisualizer()
print(viz.render_tree(chain))

# Analyze patterns
analyzer = PatternAnalyzer()
metrics = analyzer.analyze(chain)
print(f"Steps: {metrics['total_steps']}")
print(f"Verifications: {metrics['verification_count']}")
print(f"Backtracks: {metrics['backtrack_count']}")
print(f"Depth: {metrics['reasoning_depth']}")

# Export HTML report
exporter = Exporter()
exporter.to_html(chain, "report.html", title="MiMo Reasoning Analysis")
```

## 📊 Analysis Metrics

| Metric | Description |
|--------|-------------|
| **Total Steps** | Number of distinct reasoning steps |
| **Verification Count** | Times the model checked its own work |
| **Backtrack Count** | Times the model reversed course |
| **Reasoning Depth** | Longest chain of dependent steps |
| **Self-Corrections** | Errors caught and fixed |
| **Token Efficiency** | Useful reasoning tokens / total tokens |
| **Confidence Score** | Average confidence across steps |

## 🔧 Supported Models

| Model | Format | Status |
|-------|--------|--------|
| **MiMo** | `<think>...</think>` + `</think>` | ✅ Full |
| **DeepSeek-R1** | `<think>...</think>` | ✅ Full |
| **QwQ** | `<think>...</think>` | ✅ Full |
| **Custom** | Configurable delimiters | ✅ Full |

## 📁 Project Structure

```
reasoning-chain-viz/
├── src/
│   ├── chain_parser.py      # Parse reasoning chains from model outputs
│   ├── chain_visualizer.py  # Generate visualizations (tree, timeline, heatmap)
│   ├── pattern_analyzer.py  # Analyze reasoning patterns & metrics
│   ├── comparison.py        # Compare chains across models
│   └── export.py            # Export to HTML, JSON, Markdown
├── templates/
│   └── report.html          # HTML report template (dark theme)
├── examples/
│   ├── demo.py              # Interactive demo
│   └── sample_chains/       # Sample reasoning chain files
├── setup.py                 # Package setup with CLI entry point
├── requirements.txt
└── LICENSE                  # MIT
```

## 🤝 Contributing

Contributions welcome! Ideas for improvement:
- Support for more model formats
- Real-time streaming visualization
- Jupyter notebook widget
- Web UI with interactive trees
- Statistical analysis across many chains

```bash
git clone https://github.com/AXA3743/reasoning-chain-viz.git
cd reasoning-chain-viz
pip install -e ".[dev]"
pytest
```

## 📄 License

MIT — see [LICENSE](LICENSE)

---

<div align="center">

**Built to understand how AI thinks** 🧠

[Report Bug](https://github.com/AXA3743/reasoning-chain-viz/issues) · [Request Feature](https://github.com/AXA3743/reasoning-chain-viz/issues)

</div>
