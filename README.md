<div align="center">
  <a href="https://youtu.be/4rDzbP5-gyw">
    <img src="https://img.youtube.com/vi/4rDzbP5-gyw/0.jpg" alt="Unlimited SVG: Baidu’s 0.5B Active Local AI Turns Any Image Into Editable SVG Code!">
  </a>
  <h3>📺 <a href="https://youtu.be/4rDzbP5-gyw">Watch the full tutorial on YouTube</a></h3>
</div>

# Baidu Unlimited-SVG — Local Image-to-Vector Pipeline

![License](https://img.shields.io/badge/License-MIT-22C55E?style=flat-square)
![Model Size](https://img.shields.io/badge/Parameters-3.34B%20Total%20%2F%200.5B%20Active-2962FF?style=flat-square)
![Canvas](https://img.shields.io/badge/Native%20Canvas-2048x2048-00E5FF?style=flat-square)
![Context](https://img.shields.io/badge/Context-32K%20Tokens-FFD400?style=flat-square)

> Convert raster screenshots, research charts, and transparent logos into clean, layered, editable SVG code locally with Baidu's MIT-licensed 0.5B active MoE vision-language model.

---

## 📊 Production Test Workflows

| Workflow | Capability Tested | Input Artifact | Expected Deliverable |
| :--- | :--- | :--- | :--- |
| UI Screenshot-to-Editable Vector | Separates layers and preserves editable text | Four-panel interface diagram with code labels | Layered vector file ready for Figma |
| Scanned Research Chart Digitizer | Keeps crisp axis geometry and labels | Grouped bar chart with legend text | Searchable vector chart with sharp bars |
| Transparent Brand Logo Vectorizer | Reconstructs overlapping shapes without black artifacts | Transparent mascot badge with overlapping hands | Clean z-ordered vector brand asset |

---

## 🚀 Installation & Setup (Windows PowerShell)

### Step 1: Create Environment, Install Dependencies & Download Weights

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -U torch transformers accelerate safetensors pillow huggingface_hub

hf download markldn/Unlimited-SVG-GGUF Unlimited-SVG-Q8_0.gguf --local-dir models/unlimited-svg-gguf
hf download markldn/Unlimited-SVG-GGUF mmproj-Unlimited-SVG-F16.gguf --local-dir models/unlimited-svg-gguf
```

### Step 2: Run Production Pipeline

```powershell
python main.py
```

Generated vector files and timing metrics are saved automatically to `outputs/`.

---

## 💡 Practical Use Cases

- 🎨 **Screenshot-to-Figma Component Extraction**: Turn cropped UI mockups into grouped `<g>` layers and editable `<text>` blocks without manual tracing.
- 📊 **Research Paper Chart Digitization**: Convert blurry raster plots from PDFs into crisp, searchable vector figures at `temperature=0`.
- 🛡️ **Offline Brand Logo Vectorization**: Vectorize client PNG logos with transparent backgrounds locally without uploading proprietary assets to cloud APIs.
- 📐 **Sketch-to-CAD Cleanup**: Transform rough engineering diagrams into deterministic, resolution-independent vector paths.
- ⚡ **Automated Batch Asset Pipelines**: Process folders of raster icons into lightweight, z-ordered SVGs for web and mobile apps.

---

## 🗺️ Future Feature Roadmap

- 🔌 **Optional vLLM & GGUF Server Toggle**: Switch seamlessly between Hugging Face Transformers and local `llama-cpp-python` / vLLM endpoints.
- 🎞️ **Sequential Stroke Animation Exporter**: Inject CSS keyframe animations onto z-ordered `<path>` elements for self-drawing explainer graphics.
- 🗂️ **Batch Folder Watcher**: Automatically vectorize new PNGs dropped into `inputs/` with configurable temperature presets.
- 🔍 **SSIM Visual Fidelity Scorer**: Compare rendered SVG outputs against source rasters to flag multi-pass candidates automatically.

---

**Keywords:** baidu unlimited svg, unlimited svg, adobe illustrator alternative, batch image to svg, free vector converter, png to svg ai, raster to vector ai, local image to vector, figma image to svg, baidu ernie multimodal, image to svg ai, logo to vector ai, ai vectorization, ai svg generator, deepencoder, llama.cpp vision, recraft ai alternative, figma ai alternative, deepseek-ocr, unlimited-svg, baidu/unlimited-svg, image to svg, image to svg free, best ai svg generator, local image ai

