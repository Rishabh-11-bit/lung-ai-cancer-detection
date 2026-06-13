# LungAI — Lung Cancer Detection using Deep Learning

An AI-powered web application for detecting lung cancer from CT scan images using ResNet-based deep learning.

## What it does

- Accepts CT scan images as input
- Classifies scans using a fine-tuned ResNet model with Grad-CAM visualization
- Provides confidence scores and visual explanations for predictions
- Web interface built with Flask

## Quick Start

```bash
pip install -r requirements.txt
python app.py
# Open: http://localhost:5000
```

## Architecture

```
CT Scan Input
    │
    ▼
ResNet Model (PyTorch)
    │
    ├── Classification (benign / malignant / normal)
    └── Grad-CAM Heatmap (visual explanation)
```

## Tech Stack

- Python, PyTorch
- ResNet (transfer learning)
- Grad-CAM for explainability
- Flask (web interface)
- NumPy, OpenCV

## Results

Model trained on lung CT scan datasets. See `results/` for training metrics and evaluation outputs.
