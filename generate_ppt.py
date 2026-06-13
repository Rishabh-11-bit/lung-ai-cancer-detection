from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import copy

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)

# ── COLOUR PALETTE ────────────────────────────────────────────────────────────
DARK  = RGBColor(0x0d, 0x1b, 0x2a)   # deep navy
BLUE  = RGBColor(0x00, 0x78, 0xd4)   # accent blue
TEAL  = RGBColor(0x00, 0xb4, 0xd8)   # highlight teal
WHITE = RGBColor(0xff, 0xff, 0xff)
LGRAY = RGBColor(0xf0, 0xf4, 0xf8)   # light bg
MGRAY = RGBColor(0x55, 0x55, 0x55)   # body text
GREEN = RGBColor(0x10, 0xb9, 0x81)   # pros
RED   = RGBColor(0xef, 0x44, 0x44)   # cons
AMBER = RGBColor(0xf5, 0x9e, 0x0b)   # highlight

blank_layout = prs.slide_layouts[6]   # totally blank

# ── HELPERS ───────────────────────────────────────────────────────────────────
def add_rect(slide, l, t, w, h, fill=None, line=None, line_w=Pt(0)):
    shape = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    shape.line.fill.background()
    if fill:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    else:
        shape.fill.background()
    if line:
        shape.line.color.rgb = line
        shape.line.width = line_w
    else:
        shape.line.fill.background()
    return shape

def add_text(slide, text, l, t, w, h,
             size=18, bold=False, color=WHITE,
             align=PP_ALIGN.LEFT, italic=False, wrap=True):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    p  = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size   = Pt(size)
    run.font.bold   = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return tb

def add_para(tf, text, size=13, bold=False, color=MGRAY,
             align=PP_ALIGN.LEFT, space_before=0, italic=False):
    from pptx.util import Pt as _Pt
    from pptx.oxml.ns import qn
    from lxml import etree
    p = tf.add_paragraph()
    p.alignment = align
    p.space_before = _Pt(space_before)
    run = p.add_run()
    run.text = text
    run.font.size   = _Pt(size)
    run.font.bold   = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return p

def slide_base(title_text, subtitle_text=None, bg=LGRAY, bar=True):
    slide = prs.slides.add_slide(blank_layout)
    # Background
    add_rect(slide, 0, 0, 13.33, 7.5, fill=bg)
    # Top bar
    if bar:
        add_rect(slide, 0, 0, 13.33, 1.0, fill=DARK)
        add_text(slide, title_text, 0.35, 0.12, 11, 0.75,
                 size=26, bold=True, color=WHITE)
        if subtitle_text:
            add_text(slide, subtitle_text, 0.35, 0.68, 11, 0.35,
                     size=13, color=TEAL)
    return slide

def accent_bar(slide, l, t, h=0.04, color=TEAL):
    add_rect(slide, l, t, 0.06, h, fill=color)

def card(slide, l, t, w, h, fill=WHITE, line=BLUE, line_w=Pt(1.2)):
    add_rect(slide, l, t, w, h, fill=fill, line=line, line_w=line_w)

def bullet_block(slide, items, l, t, w, size=13, color=MGRAY, marker='•', spacing=0.35):
    for i, item in enumerate(items):
        add_text(slide, f'{marker}  {item}', l, t + i*spacing, w, 0.38,
                 size=size, color=color)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 1 — COVER
# ══════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_rect(slide, 0, 0, 13.33, 7.5, fill=DARK)
add_rect(slide, 0, 0, 13.33, 0.08, fill=TEAL)
add_rect(slide, 0, 7.42, 13.33, 0.08, fill=TEAL)

add_text(slide, 'LungAI', 1.2, 1.6, 11, 1.4,
         size=72, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text(slide, 'Lung Cancer Detection from CT Scans using Deep Learning',
         1.2, 3.1, 11, 0.7, size=22, color=TEAL, align=PP_ALIGN.CENTER)
add_rect(slide, 4.5, 3.95, 4.33, 0.05, fill=BLUE)
add_text(slide, 'ResNet50  •  Transfer Learning  •  Grad-CAM  •  Flask',
         1.2, 4.15, 11, 0.5, size=15, color=RGBColor(0xaa,0xbb,0xcc),
         align=PP_ALIGN.CENTER)
add_text(slide, 'IQ-OTH/NCCD Dataset  |  PyTorch 2.0+  |  2026',
         1.2, 5.6, 11, 0.4, size=13, color=RGBColor(0x77,0x88,0x99),
         align=PP_ALIGN.CENTER)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 2 — PROJECT OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
slide = slide_base('Project Overview', 'What is LungAI and what does it do?')
# Left card
card(slide, 0.3, 1.15, 5.9, 5.9)
add_text(slide, 'The Problem', 0.5, 1.25, 5.5, 0.4, size=16, bold=True, color=DARK)
add_rect(slide, 0.5, 1.68, 5.5, 0.03, fill=TEAL)
items = [
    'Lung cancer is the #1 cause of cancer deaths globally',
    'Early detection drastically improves survival rates',
    'Manual CT scan analysis is time-consuming & subjective',
    'AI-assisted detection can reduce radiologist workload',
    'Provides visual explanation — not just a black-box answer',
]
for i, it in enumerate(items):
    add_text(slide, f'•  {it}', 0.5, 1.8+i*0.58, 5.5, 0.55, size=12.5, color=MGRAY)

# Right card
card(slide, 6.5, 1.15, 6.5, 5.9)
add_text(slide, 'System At a Glance', 6.7, 1.25, 6.1, 0.4, size=16, bold=True, color=DARK)
add_rect(slide, 6.7, 1.68, 6.1, 0.03, fill=BLUE)
specs = [
    ('Task',       'Binary Classification (Normal / Abnormal)'),
    ('Input',      'CT scan image — any resolution'),
    ('Output',     'Label + Confidence + Grad-CAM heatmap'),
    ('Model',      'ResNet50 + Custom Head'),
    ('Dataset',    'IQ-OTH/NCCD (Kaggle)'),
    ('Split',      '75% Train / 15% Val / 10% Test'),
    ('Framework',  'PyTorch 2.0+  |  Flask'),
    ('Interface',  'CLI + Web App (port 5000)'),
]
for i, (k, v) in enumerate(specs):
    add_rect(slide, 6.6, 1.85+i*0.61, 6.2, 0.55,
             fill=LGRAY if i%2==0 else WHITE, line=None)
    add_text(slide, k, 6.7, 1.88+i*0.61, 2.0, 0.45, size=11.5, bold=True, color=BLUE)
    add_text(slide, v, 8.7, 1.88+i*0.61, 4.0, 0.45, size=11.5, color=MGRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 3 — DATASET & PREPROCESSING
# ══════════════════════════════════════════════════════════════════════════════
slide = slide_base('Dataset & Preprocessing', 'IQ-OTH/NCCD Lung Cancer Dataset — CT scan slices')

card(slide, 0.3, 1.15, 4.0, 5.9)
add_text(slide, 'Dataset Details', 0.5, 1.25, 3.7, 0.4, size=15, bold=True, color=DARK)
add_rect(slide, 0.5, 1.68, 3.6, 0.03, fill=TEAL)
details = [
    'Source: Kaggle IQ-OTH/NCCD',
    'Classes: Normal, Benign, Malignant',
    'Merged to Binary: Normal vs Abnormal',
    'Seed=42 for reproducibility',
    '75% Train / 15% Val / 10% Test',
    'Custom SubsetWithTransform wrapper',
    'Batch size: 32',
    'Workers: 0 (Windows safe)',
]
for i, d in enumerate(details):
    add_text(slide, f'•  {d}', 0.5, 1.82+i*0.6, 3.7, 0.52, size=11.5, color=MGRAY)

card(slide, 4.6, 1.15, 4.6, 5.9)
add_text(slide, 'Normalization Formula', 4.8, 1.25, 4.2, 0.4, size=15, bold=True, color=DARK)
add_rect(slide, 4.8, 1.68, 4.2, 0.03, fill=BLUE)
add_rect(slide, 4.8, 1.78, 4.2, 0.9, fill=RGBColor(0xe8,0xf4,0xff), line=BLUE, line_w=Pt(0.8))
add_text(slide, 'x_norm = (x_raw − mean) / std\nmean = [0.485, 0.456, 0.406]\nstd  = [0.229, 0.224, 0.225]',
         4.95, 1.82, 4.0, 0.8, size=10.5, color=DARK)

add_text(slide, 'Training Augmentations', 4.8, 2.82, 4.2, 0.4, size=14, bold=True, color=DARK)
augs = [
    'Resize 244×244 → RandomCrop 224×224',
    'RandomHorizontalFlip (p=0.5)',
    'RandomRotation ±15°',
    'RandomAffine (translate ±10%)',
    'ColorJitter (brightness, contrast)',
    'RandomGrayscale (p=0.1)',
    'ToTensor + ImageNet Normalize',
]
for i, a in enumerate(augs):
    add_text(slide, f'✓  {a}', 4.8, 3.12+i*0.52, 4.2, 0.45, size=11, color=MGRAY)

card(slide, 9.5, 1.15, 3.5, 5.9)
add_text(slide, 'Pros & Cons', 9.7, 1.25, 3.1, 0.4, size=15, bold=True, color=DARK)
add_rect(slide, 9.7, 1.68, 3.1, 0.03, fill=GREEN)
add_text(slide, 'PROS', 9.7, 1.78, 3.1, 0.35, size=12, bold=True, color=GREEN)
pros = ['Reproducible splits','Prevents data leakage','Augmentation reduces overfitting','Medical domain augmentations']
for i, p in enumerate(pros):
    add_text(slide, f'+  {p}', 9.7, 2.15+i*0.48, 3.1, 0.42, size=10.5, color=GREEN)
add_text(slide, 'CONS', 9.7, 4.22, 3.1, 0.35, size=12, bold=True, color=RED)
cons = ['No class-balanced sampling','Single seed split','No cross-validation']
for i, c_ in enumerate(cons):
    add_text(slide, f'−  {c_}', 9.7, 4.6+i*0.48, 3.1, 0.42, size=10.5, color=RED)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 4 — RESNET50 ARCHITECTURE
# ══════════════════════════════════════════════════════════════════════════════
slide = slide_base('ResNet50 Architecture', 'Technique: Residual Learning for Image Recognition')

# Architecture flow — center
add_rect(slide, 0.3, 1.15, 8.8, 5.9, fill=WHITE, line=BLUE, line_w=Pt(0.8))
add_text(slide, 'Architecture & Residual Formula', 0.5, 1.22, 8.4, 0.4,
         size=15, bold=True, color=DARK)
add_rect(slide, 0.5, 1.65, 8.4, 0.03, fill=TEAL)

layers = [
    ('Input',   '224×224×3   RGB CT scan image'),
    ('Conv1',   '7×7 conv, stride=2, 64 filters  →  112×112×64'),
    ('Pool',    'MaxPool 3×3, stride=2  →  56×56×64'),
    ('Layer1',  '3 Bottleneck blocks  →  56×56×256'),
    ('Layer2',  '4 Bottleneck blocks  →  28×28×512'),
    ('Layer3',  '6 Bottleneck blocks  →  14×14×1024'),
    ('Layer4',  '3 Bottleneck blocks  →  7×7×2048   ★ Grad-CAM target'),
    ('AvgPool', 'AdaptiveAvgPool(1×1)  →  2048-dim vector'),
    ('FC Head', 'Linear(2048→512) → ReLU → Dropout(0.3) → Linear(512→1)'),
]
colors_l = [TEAL, MGRAY, MGRAY, BLUE, BLUE, BLUE, RGBColor(0xd9,0x6a,0x00), MGRAY, GREEN]
for i, (name, desc) in enumerate(layers):
    add_rect(slide, 0.5, 1.75+i*0.52, 1.4, 0.42,
             fill=colors_l[i], line=None)
    add_text(slide, name, 0.52, 1.77+i*0.52, 1.38, 0.38,
             size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(slide, desc, 2.0, 1.79+i*0.52, 7.0, 0.38, size=10.5, color=DARK)

# Residual formula
card(slide, 9.35, 1.15, 3.65, 2.7)
add_text(slide, 'Skip Connection', 9.55, 1.25, 3.3, 0.35, size=14, bold=True, color=DARK)
add_rect(slide, 9.55, 1.63, 3.25, 0.03, fill=TEAL)
add_rect(slide, 9.55, 1.72, 3.25, 1.55, fill=RGBColor(0xe8,0xf4,0xff), line=BLUE, line_w=Pt(0.7))
add_text(slide,
    'Standard:\n  y = F(x, {Wi}) + x\n\nDownsample:\n  y = F(x,{Wi}) + Ws·x\n\nReLU applied after addition',
    9.65, 1.75, 3.1, 1.45, size=9.5, color=DARK)

# Bottleneck
card(slide, 9.35, 4.0, 3.65, 3.05)
add_text(slide, 'Bottleneck Block', 9.55, 4.1, 3.3, 0.35, size=14, bold=True, color=DARK)
add_rect(slide, 9.55, 4.48, 3.25, 0.03, fill=BLUE)
steps = ['1×1 Conv (reduce channels)','3×3 Conv (spatial features)','1×1 Conv (expand channels)','BatchNorm after each Conv','Skip connection + ReLU']
for i, s in enumerate(steps):
    add_text(slide, f'{i+1}.  {s}', 9.55, 4.6+i*0.45, 3.3, 0.4, size=10, color=MGRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 5 — TRANSFER LEARNING
# ══════════════════════════════════════════════════════════════════════════════
slide = slide_base('Transfer Learning Strategy', 'Two-Phase Fine-Tuning on Pre-trained ResNet50')

# Phase 1
card(slide, 0.3, 1.15, 6.1, 5.9)
add_rect(slide, 0.3, 1.15, 6.1, 0.55, fill=DARK, line=None)
add_text(slide, 'Phase 1 — Train Head Only', 0.5, 1.18, 5.8, 0.45,
         size=16, bold=True, color=WHITE)
items_p1 = [
    ('Epochs',      '10'),
    ('Trainable',   'Custom FC Head (~1.05M params)'),
    ('Frozen',      'ResNet50 Backbone (25.6M params)'),
    ('LR',          '1e-4'),
    ('Scheduler',   'ReduceLROnPlateau (factor=0.3, patience=3)'),
    ('Logic',       'if no improvement for 3 epochs: lr = lr × 0.3'),
]
for i, (k, v) in enumerate(items_p1):
    add_rect(slide, 0.4, 1.85+i*0.73, 5.9, 0.65,
             fill=LGRAY if i%2==0 else WHITE, line=None)
    add_text(slide, k+':', 0.5, 1.88+i*0.73, 1.8, 0.55, size=11, bold=True, color=BLUE)
    add_text(slide, v, 2.35, 1.88+i*0.73, 3.8, 0.55, size=11, color=DARK)

add_text(slide, '★ Rationale: Protect ImageNet features. Train only head\nto learn lung-cancer-specific patterns safely.',
         0.45, 6.22, 5.7, 0.7, size=10.5, color=MGRAY, italic=True)

# Phase 2
card(slide, 6.7, 1.15, 6.3, 5.9)
add_rect(slide, 6.7, 1.15, 6.3, 0.55, fill=BLUE, line=None)
add_text(slide, 'Phase 2 — Fine-Tune Backbone', 6.9, 1.18, 5.9, 0.45,
         size=16, bold=True, color=WHITE)
items_p2 = [
    ('Epochs',      'Remaining (total − 10)'),
    ('Trainable',   'Layer4 + FC Head (~12M params)'),
    ('Frozen',      'Layers 1–3 remain frozen'),
    ('LR',          '1e-5 (10× smaller than Phase 1)'),
    ('Scheduler',   'CosineAnnealingLR (eta_min=1e-7)'),
    ('Formula',     'lr_t = η_min+(η_max−η_min)/2·(1+cos(π·t/T))'),
]
for i, (k, v) in enumerate(items_p2):
    add_rect(slide, 6.8, 1.85+i*0.73, 6.1, 0.65,
             fill=LGRAY if i%2==0 else WHITE, line=None)
    add_text(slide, k+':', 6.9, 1.88+i*0.73, 1.9, 0.55, size=11, bold=True, color=BLUE)
    add_text(slide, v, 8.85, 1.88+i*0.73, 3.9, 0.55, size=11, color=DARK)

add_text(slide, '★ Rationale: Gently adapt backbone features to CT scans\nwithout overwriting ImageNet knowledge.',
         6.75, 6.22, 6.0, 0.7, size=10.5, color=MGRAY, italic=True)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 6 — LOSS, OPTIMIZER, TRAINING LOOP
# ══════════════════════════════════════════════════════════════════════════════
slide = slide_base('Loss Function & Optimizer', 'BCEWithLogitsLoss + Adam — Formulas & Rationale')

# Loss
card(slide, 0.3, 1.15, 6.3, 3.1)
add_text(slide, 'Binary Cross-Entropy with Logits', 0.5, 1.22, 5.9, 0.4, size=14, bold=True, color=DARK)
add_rect(slide, 0.5, 1.65, 5.9, 0.03, fill=TEAL)
add_rect(slide, 0.5, 1.75, 5.9, 1.9, fill=RGBColor(0xe8,0xf4,0xff), line=BLUE, line_w=Pt(0.7))
add_text(slide,
    'sigmoid(z) = 1 / (1 + exp(−z))\n\n'
    'L(z,y) = −[y·log(σ(z)) + (1−y)·log(1−σ(z))]\n\n'
    'Batch:  L = (1/N) · Σ L(zi, yi)',
    0.62, 1.82, 5.7, 1.75, size=11, color=DARK)

# Optimizer
card(slide, 6.9, 1.15, 6.1, 3.1)
add_text(slide, 'Adam Optimizer', 7.1, 1.22, 5.7, 0.4, size=14, bold=True, color=DARK)
add_rect(slide, 7.1, 1.65, 5.7, 0.03, fill=BLUE)
add_rect(slide, 7.1, 1.75, 5.7, 1.9, fill=RGBColor(0xe8,0xf4,0xff), line=BLUE, line_w=Pt(0.7))
add_text(slide,
    'm_t = β₁·m_{t−1} + (1−β₁)·g_t        β₁=0.9\n'
    'v_t = β₂·v_{t−1} + (1−β₂)·g_t²       β₂=0.999\n'
    'm̂_t = m_t/(1−β₁ᵗ)   v̂_t = v_t/(1−β₂ᵗ)\n'
    'θ_t = θ_{t-1} − α · m̂_t / (√v̂_t + ε)',
    7.22, 1.82, 5.5, 1.75, size=10.5, color=DARK)

# Pros/Cons
card(slide, 0.3, 4.4, 6.3, 2.65)
add_text(slide, 'Pros', 0.5, 4.48, 2.8, 0.35, size=13, bold=True, color=GREEN)
add_text(slide, 'Cons', 3.5, 4.48, 3.0, 0.35, size=13, bold=True, color=RED)
add_rect(slide, 3.4, 4.48, 0.03, 2.4, fill=MGRAY)
pros = ['Numerically stable (fused sigmoid+log)','Works directly on logits','Standard for binary classification']
cons = ['Assumes equal class weight','Sensitive to imbalanced classes','No focal loss mechanism']
for i, t in enumerate(pros):
    add_text(slide, f'+  {t}', 0.5, 4.88+i*0.55, 2.8, 0.5, size=10.5, color=GREEN)
for i, t in enumerate(cons):
    add_text(slide, f'−  {t}', 3.55, 4.88+i*0.55, 2.9, 0.5, size=10.5, color=RED)

# Adam pros/cons
card(slide, 6.9, 4.4, 6.1, 2.65)
add_text(slide, 'Pros', 7.1, 4.48, 2.7, 0.35, size=13, bold=True, color=GREEN)
add_text(slide, 'Cons', 10.0, 4.48, 2.8, 0.35, size=13, bold=True, color=RED)
add_rect(slide, 9.9, 4.48, 0.03, 2.4, fill=MGRAY)
pros_a = ['Adaptive per-parameter LR','Fast convergence','Little manual tuning needed']
cons_a = ['Higher memory (stores m_t, v_t)','Can overfit small datasets','LR warmup sometimes needed']
for i, t in enumerate(pros_a):
    add_text(slide, f'+  {t}', 7.1, 4.88+i*0.55, 2.7, 0.5, size=10.5, color=GREEN)
for i, t in enumerate(cons_a):
    add_text(slide, f'−  {t}', 10.05, 4.88+i*0.55, 2.75, 0.5, size=10.5, color=RED)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 7 — TRAINING PIPELINE
# ══════════════════════════════════════════════════════════════════════════════
slide = slide_base('Training Pipeline', 'Forward Pass → Loss → Backprop → Update → Early Stopping')

card(slide, 0.3, 1.15, 8.4, 5.9)
add_text(slide, 'Training Loop — Step by Step', 0.5, 1.22, 8.0, 0.4, size=15, bold=True, color=DARK)
add_rect(slide, 0.5, 1.65, 8.0, 0.03, fill=TEAL)

steps = [
    ('1', 'Forward Pass',    'images → ResNet50 backbone → FC head → logit z  [shape: B×1]'),
    ('2', 'Compute Loss',    'L = BCEWithLogitsLoss(z, y_true)   — scalar value'),
    ('3', 'Backward Pass',   'loss.backward()  →  dL/dz = sigmoid(z) − y  →  chain rule through layers'),
    ('4', 'Update Weights',  'Adam.step()  →  θ_t = θ_{t-1} − α · m̂_t / (√v̂_t + ε)'),
    ('5', 'Scheduler Step',  'Phase1: ReduceLROnPlateau(val_loss)   Phase2: CosineAnnealingLR.step()'),
    ('6', 'Checkpoint',      'if val_loss < best → save model weights, reset patience counter'),
    ('7', 'Early Stop',      'if no_improve ≥ 7 → stop training, restore best weights'),
]
step_colors = [TEAL, BLUE, RGBColor(0x7c,0x3a,0xed), RGBColor(0xd9,0x6a,0x00), BLUE, GREEN, RED]
for i, (num, name, desc) in enumerate(steps):
    add_rect(slide, 0.4, 1.78+i*0.72, 0.55, 0.55, fill=step_colors[i], line=None)
    add_text(slide, num, 0.4, 1.78+i*0.72, 0.55, 0.55,
             size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(slide, name, 1.05, 1.82+i*0.72, 2.5, 0.45, size=12, bold=True, color=DARK)
    add_text(slide, desc, 3.65, 1.82+i*0.72, 5.0, 0.45, size=10.5, color=MGRAY)
    if i < len(steps)-1:
        add_rect(slide, 0.63, 2.33+i*0.72, 0.03, 0.19, fill=MGRAY)

card(slide, 9.0, 1.15, 4.0, 5.9)
add_text(slide, 'Early Stopping Logic', 9.2, 1.22, 3.6, 0.4, size=14, bold=True, color=DARK)
add_rect(slide, 9.2, 1.65, 3.6, 0.03, fill=RED)
add_rect(slide, 9.2, 1.75, 3.6, 2.8, fill=RGBColor(0xfe,0xf2,0xf2), line=RED, line_w=Pt(0.7))
add_text(slide,
    'no_improve = 0\npatience = 7\n\nEach epoch:\n  if val_loss < best:\n    save weights\n    no_improve = 0\n  else:\n    no_improve += 1\n    if >= 7: STOP\n    restore best',
    9.3, 1.82, 3.4, 2.65, size=10, color=DARK)
add_text(slide, 'Per-Epoch Metrics', 9.2, 4.68, 3.6, 0.35, size=13, bold=True, color=DARK)
add_rect(slide, 9.2, 5.05, 3.6, 0.03, fill=TEAL)
add_rect(slide, 9.2, 5.15, 3.6, 1.55, fill=RGBColor(0xe8,0xf8,0xf4), line=TEAL, line_w=Pt(0.7))
add_text(slide,
    'Loss = Σ(L_i × N_i) / N_total\n\nAcc  = correct / N_total\ncorrect = (σ(z)>0.5) == y',
    9.3, 5.22, 3.4, 1.38, size=10.5, color=DARK)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 8 — EVALUATION METRICS
# ══════════════════════════════════════════════════════════════════════════════
slide = slide_base('Evaluation Metrics', 'Analytical Results — Confusion Matrix, ROC-AUC, F1')

# Confusion matrix diagram
card(slide, 0.3, 1.15, 5.0, 3.1)
add_text(slide, 'Confusion Matrix', 0.5, 1.22, 4.6, 0.4, size=14, bold=True, color=DARK)
add_rect(slide, 0.5, 1.65, 4.6, 0.03, fill=TEAL)
cm_labels = [('', 'Pred Normal', 'Pred Abnormal'),
             ('Act Normal',  'TN', 'FP'),
             ('Act Abnormal','FN', 'TP')]
cm_fills = [[None,None,None],[None,RGBColor(0xd1,0xfa,0xe5),RGBColor(0xfe,0xe2,0xe2)],
            [None,RGBColor(0xfe,0xe2,0xe2),RGBColor(0xd1,0xfa,0xe5)]]
cm_tc    = [[DARK,DARK,DARK],[DARK,GREEN,RED],[DARK,RED,GREEN]]
for r, row in enumerate(cm_labels):
    for c_, val in enumerate(row):
        l = 0.5 + c_*1.5
        t = 1.78 + r*0.78
        if cm_fills[r][c_]:
            add_rect(slide, l, t, 1.45, 0.72, fill=cm_fills[r][c_], line=None)
        add_text(slide, val, l, t, 1.45, 0.72,
                 size=11 if r>0 and c_>0 else 10,
                 bold=(r>0 and c_>0), color=cm_tc[r][c_], align=PP_ALIGN.CENTER)

# Metrics formulas
card(slide, 5.6, 1.15, 7.4, 5.9)
add_text(slide, 'All Metric Formulas', 5.8, 1.22, 7.0, 0.4, size=14, bold=True, color=DARK)
add_rect(slide, 5.8, 1.65, 7.0, 0.03, fill=BLUE)
metrics = [
    ('Accuracy',  '(TP + TN) / (TP + TN + FP + FN)', 'Overall correct predictions'),
    ('Precision', 'TP / (TP + FP)',                   'Of predicted cancer, truly cancer?'),
    ('Recall',    'TP / (TP + FN)',                   '★ CRITICAL — missed cancers = FN'),
    ('F1 Score',  '2·(P·R) / (P + R)',               'Harmonic mean of P and R'),
    ('ROC-AUC',   '∫ TPR d(FPR)  over all thresholds','Threshold-independent ranking'),
]
m_colors = [MGRAY, MGRAY, RED, MGRAY, BLUE]
for i, (name, formula, note_) in enumerate(metrics):
    bg = RGBColor(0xfe,0xf2,0xf2) if i==2 else (LGRAY if i%2==0 else WHITE)
    add_rect(slide, 5.75, 1.78+i*0.88, 7.2, 0.82, fill=bg, line=None)
    add_text(slide, name, 5.85, 1.82+i*0.88, 2.0, 0.38, size=11.5, bold=True, color=m_colors[i])
    add_rect(slide, 5.85, 2.19+i*0.88, 7.1, 0.03, fill=RGBColor(0xdd,0xdd,0xdd))
    add_text(slide, formula, 5.85, 2.22+i*0.88, 3.5, 0.34, size=10, color=DARK, italic=True)
    add_text(slide, note_, 9.4, 2.22+i*0.88, 3.7, 0.34, size=9.5, color=MGRAY)

# ROC note
card(slide, 0.3, 4.4, 5.0, 2.65)
add_text(slide, 'ROC Curve Construction', 0.5, 4.48, 4.6, 0.35, size=13, bold=True, color=DARK)
add_rect(slide, 0.5, 4.85, 4.6, 0.03, fill=BLUE)
add_rect(slide, 0.5, 4.95, 4.6, 1.7, fill=RGBColor(0xe8,0xf4,0xff), line=BLUE, line_w=Pt(0.7))
add_text(slide,
    'For each threshold θ ∈ [0,1]:\n'
    '  TPR(θ) = TP / (TP + FN)\n'
    '  FPR(θ) = FP / (FP + TN)\n\n'
    'AUC=1.0: perfect  |  AUC=0.5: random',
    0.6, 5.02, 4.4, 1.55, size=10.5, color=DARK)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 9 — GRAD-CAM
# ══════════════════════════════════════════════════════════════════════════════
slide = slide_base('Grad-CAM Explainability', 'Technique: Gradient-weighted Class Activation Mapping')

card(slide, 0.3, 1.15, 7.8, 5.9)
add_text(slide, 'How Grad-CAM Works — 6 Steps', 0.5, 1.22, 7.4, 0.4, size=15, bold=True, color=DARK)
add_rect(slide, 0.5, 1.65, 7.4, 0.03, fill=TEAL)

gcam_steps = [
    ('1', TEAL,   'Register Hooks',      'Forward hook saves activations A^k  [1×2048×7×7] at layer4[-1]'),
    ('2', BLUE,   'Forward Pass',        'Run input through model → get prediction score'),
    ('3', RGBColor(0x7c,0x3a,0xed), 'Backward Pass', 'score.backward() → hook saves gradients dL/dA^k  [1×2048×7×7]'),
    ('4', RGBColor(0xd9,0x6a,0x00), 'Importance Weights', 'α^k = (1/49) · Σ_{i,j} dL/dA^k_{ij}   (global avg pool on grads)'),
    ('5', GREEN,  'Weighted Activation', 'L_GradCAM = ReLU( Σ_k  α^k · A^k )   [7×7 heatmap]'),
    ('6', RED,    'Normalize & Overlay', 'L̂ = L/max(L)  →  resize 7×7→224×224  →  JET colormap  →  blend α=0.5'),
]
for i, (num, col, name, desc) in enumerate(gcam_steps):
    add_rect(slide, 0.45, 1.78+i*0.77, 0.55, 0.6, fill=col, line=None)
    add_text(slide, num, 0.45, 1.78+i*0.77, 0.55, 0.6,
             size=15, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(slide, name, 1.1, 1.82+i*0.77, 2.2, 0.45, size=11.5, bold=True, color=DARK)
    add_text(slide, desc, 3.4, 1.82+i*0.77, 4.6, 0.45, size=10, color=MGRAY)
    if i < 5:
        add_rect(slide, 0.72, 2.38+i*0.77, 0.03, 0.17, fill=MGRAY)

# Pros/Cons
card(slide, 8.4, 1.15, 4.6, 2.95)
add_text(slide, 'Pros & Cons', 8.6, 1.22, 4.2, 0.35, size=14, bold=True, color=DARK)
add_rect(slide, 8.6, 1.6, 4.2, 0.03, fill=TEAL)
add_text(slide, 'PROS', 8.6, 1.7, 4.2, 0.3, size=11, bold=True, color=GREEN)
for i, t in enumerate(['No architectural change needed','Real-time (hooks at startup)','Clinically interpretable output']):
    add_text(slide, f'+  {t}', 8.6, 2.02+i*0.42, 4.1, 0.38, size=10, color=GREEN)
add_text(slide, 'CONS', 8.6, 3.38, 4.2, 0.3, size=11, bold=True, color=RED)
for i, t in enumerate(['Low resolution (7×7 → upscaled)','Saliency can be noisy','backward() not thread-safe']):
    add_text(slide, f'−  {t}', 8.6, 3.72+i*0.4, 4.1, 0.36, size=10, color=RED)

# Description box
card(slide, 8.4, 4.25, 4.6, 2.8)
add_text(slide, 'What the Output Shows', 8.6, 4.32, 4.2, 0.35, size=13, bold=True, color=DARK)
add_rect(slide, 8.6, 4.7, 4.2, 0.03, fill=BLUE)
add_text(slide,
    'Red / Yellow regions = most influential\n(model focused here for decision)\n\n'
    'Blue regions = least influential\n\n'
    'Target layer: model.layer4[-1]\n(last residual block, 7×7 spatial map)',
    8.6, 4.82, 4.3, 2.1, size=11, color=MGRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 10 — WEB APPLICATION
# ══════════════════════════════════════════════════════════════════════════════
slide = slide_base('Web Application', 'Flask REST API with real-time inference & Grad-CAM')

card(slide, 0.3, 1.15, 5.8, 5.9)
add_text(slide, 'Startup Sequence', 0.5, 1.22, 5.4, 0.4, size=15, bold=True, color=DARK)
add_rect(slide, 0.5, 1.65, 5.4, 0.03, fill=TEAL)
startup = [
    '1. Select device (CUDA if available, else CPU)',
    '2. Load best_model.pth weights → ResNet50',
    '3. model.eval() — disables Dropout, uses BN running stats',
    '4. Register Grad-CAM hooks on model.layer4[-1]',
    '5. Create threading.Lock() for inference safety',
    '6. Flask starts on 0.0.0.0:5000 (threaded=False)',
]
for i, s in enumerate(startup):
    add_rect(slide, 0.4, 1.78+i*0.78, 5.6, 0.72,
             fill=LGRAY if i%2==0 else WHITE, line=None)
    add_text(slide, s, 0.5, 1.82+i*0.78, 5.4, 0.65, size=11.5, color=DARK)

card(slide, 6.4, 1.15, 6.6, 5.9)
add_text(slide, 'POST /predict — Request Flow', 6.6, 1.22, 6.2, 0.4, size=15, bold=True, color=DARK)
add_rect(slide, 6.6, 1.65, 6.2, 0.03, fill=BLUE)
steps_ = [
    ('Validate', 'File extension check, max 16MB'),
    ('Open',     'PIL.open() → convert RGB'),
    ('Transform','Resize→ToTensor→Normalize'),
    ('Lock',     'Acquire inference_lock (thread safe)'),
    ('Grad-CAM', 'Forward+backward → heatmap [7×7]'),
    ('Predict',  'torch.no_grad() → sigmoid → prob p'),
    ('Unlock',   'Release inference_lock'),
    ('Overlay',  'Resize mask, blend JET heatmap α=0.5'),
    ('Encode',   'Both images → base64 PNG'),
    ('Return',   'JSON: prediction, confidence, cam_image'),
]
for i, (name, desc) in enumerate(steps_):
    col = TEAL if i%3==0 else (BLUE if i%3==1 else RGBColor(0x7c,0x3a,0xed))
    add_rect(slide, 6.5, 1.78+i*0.51, 0.1, 0.44, fill=col, line=None)
    add_text(slide, name+':', 6.68, 1.8+i*0.51, 1.6, 0.4, size=10.5, bold=True, color=col)
    add_text(slide, desc, 8.35, 1.8+i*0.51, 4.5, 0.4, size=10.5, color=MGRAY)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 11 — PROS, CONS & EXPERIMENTAL ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
slide = slide_base('Analytical & Experimental Summary', 'Pros, Cons, and System-wide Observations')

card(slide, 0.3, 1.15, 4.0, 5.9)
add_rect(slide, 0.3, 1.15, 4.0, 0.5, fill=GREEN, line=None)
add_text(slide, '✔ System Strengths', 0.5, 1.19, 3.7, 0.4, size=14, bold=True, color=WHITE)
pros_sys = [
    'Transfer learning from 1.2M ImageNet images',
    'Two-phase training prevents catastrophic forgetting',
    'CosineAnnealingLR = smooth fine-tuning decay',
    'Early stopping prevents overfitting automatically',
    'Grad-CAM = clinically interpretable output',
    'Thread-safe inference with mutex lock',
    'Dual forward pass for accurate probability',
    'Train/Val/Test isolation (no leakage)',
    'Reproducible split with fixed random seed',
]
for i, p in enumerate(pros_sys):
    add_text(slide, f'✓  {p}', 0.42, 1.72+i*0.52, 3.75, 0.46, size=10, color=GREEN)

card(slide, 4.6, 1.15, 4.0, 5.9)
add_rect(slide, 4.6, 1.15, 4.0, 0.5, fill=RED, line=None)
add_text(slide, '✘ Limitations', 4.8, 1.19, 3.7, 0.4, size=14, bold=True, color=WHITE)
cons_sys = [
    'No class-weight balancing for imbalanced data',
    'Single train/val/test split (no k-fold CV)',
    'Grad-CAM resolution only 7×7 (coarse)',
    'No TTA (test-time augmentation)',
    'No ensemble methods used',
    'CT slices treated as 2D (no 3D volumetric context)',
    'Max upload 16MB (limits very high-res CT)',
    'threaded=False limits concurrent web users',
    'BCELoss assumes balanced classes',
]
for i, c_ in enumerate(cons_sys):
    add_text(slide, f'✗  {c_}', 4.72, 1.72+i*0.52, 3.75, 0.46, size=10, color=RED)

card(slide, 8.9, 1.15, 4.1, 5.9)
add_rect(slide, 8.9, 1.15, 4.1, 0.5, fill=BLUE, line=None)
add_text(slide, '⚗ Experimental Notes', 9.05, 1.19, 3.8, 0.4, size=14, bold=True, color=WHITE)
exp = [
    'Phase 1 LR 1e-4 → fast head convergence',
    'Phase 2 LR 1e-5 → fine backbone tuning',
    'ReduceLROnPlateau × 0.3 on plateau = aggressive but effective',
    'Cosine schedule → smoother loss curves than step decay',
    'Dropout 0.3 chosen to balance regularization',
    'Early stopping at patience=7 avoids epoch over-specification',
    'ImageNet normalization critical — performance drops without it',
    'Grad-CAM on layer4 (deepest): semantic vs spatial trade-off',
    'Threshold 0.5 → adjust for higher recall in clinical use',
]
for i, e in enumerate(exp):
    add_rect(slide, 9.0, 1.72+i*0.52, 3.8, 0.46,
             fill=LGRAY if i%2==0 else WHITE, line=None)
    add_text(slide, f'▸  {e}', 9.05, 1.75+i*0.52, 3.75, 0.42, size=9.5, color=DARK)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 12 — COMPLETE PIPELINE SUMMARY
# ══════════════════════════════════════════════════════════════════════════════
slide = slide_base('End-to-End Pipeline Summary', 'Complete flow from CT scan to prediction')

add_rect(slide, 0.3, 1.15, 12.73, 5.9, fill=WHITE, line=BLUE, line_w=Pt(0.8))

pipeline = [
    (TEAL,  'Raw CT Scan',       'JPEG / PNG / BMP / TIFF\n(any resolution, RGB)'),
    (BLUE,  'Preprocessing',     'Resize → Augment (train)\n→ ToTensor → Normalize'),
    (RGBColor(0x7c,0x3a,0xed), 'ResNet50 Backbone', 'Conv1→Layer1→2→3→Layer4\n→ AvgPool → 2048-dim vec'),
    (RGBColor(0xd9,0x6a,0x00), 'Custom FC Head',   'Linear(2048→512)→ReLU\n→Dropout→Linear(512→1)'),
    (GREEN, 'Sigmoid + Label',   'p=σ(z) → Normal/Abnormal\n+ Confidence score'),
    (RED,   'Grad-CAM',          'Heatmap 7×7 → 224×224\n→ JET overlay on image'),
]
box_w = 1.9
gap   = 0.15
start = 0.4
for i, (col, name, desc) in enumerate(pipeline):
    lx = start + i*(box_w+gap)
    add_rect(slide, lx, 1.3, box_w, 0.55, fill=col, line=None)
    add_text(slide, name, lx, 1.3, box_w, 0.55,
             size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_rect(slide, lx, 1.85, box_w, 2.2, fill=LGRAY, line=col, line_w=Pt(0.8))
    add_text(slide, desc, lx+0.05, 1.95, box_w-0.1, 2.0,
             size=10, color=DARK, align=PP_ALIGN.CENTER)
    if i < len(pipeline)-1:
        ax = lx + box_w + 0.01
        add_text(slide, '▶', ax, 2.65, gap+0.05, 0.4,
                 size=14, bold=True, color=MGRAY, align=PP_ALIGN.CENTER)

# Hyperparams row
add_rect(slide, 0.3, 4.25, 12.73, 0.03, fill=TEAL)
add_text(slide, 'Key Hyperparameters', 0.5, 4.35, 12.3, 0.35, size=13, bold=True, color=DARK)
params = [
    ('Batch',   '32'), ('Phase1 LR','1e-4'), ('Phase2 LR','1e-5'),
    ('Dropout', '0.3'), ('Patience','7'), ('Input','224×224'),
    ('Threshold','0.5'), ('Optimizer','Adam'), ('Loss','BCELogits'),
]
for i, (k, v) in enumerate(params):
    lx = 0.4 + i*1.4
    add_rect(slide, lx, 4.8, 1.35, 0.65,
             fill=DARK if i%2==0 else BLUE, line=None)
    add_text(slide, k, lx, 4.82, 1.35, 0.3, size=8.5, color=TEAL, align=PP_ALIGN.CENTER)
    add_text(slide, v, lx, 5.12, 1.35, 0.3, size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

# Results note
add_rect(slide, 0.3, 5.6, 12.73, 1.4, fill=RGBColor(0xe8,0xf8,0xf4), line=GREEN, line_w=Pt(0.8))
add_text(slide, 'Evaluation Output:', 0.5, 5.68, 3, 0.35, size=12, bold=True, color=GREEN)
add_text(slide,
    'Accuracy  ·  Precision  ·  Recall (★ critical for cancer)  ·  F1 Score  ·  ROC-AUC  ·  Confusion Matrix  ·  ROC Curve Plot  ·  Grad-CAM Heatmap',
    0.5, 6.05, 12.3, 0.7, size=11, color=DARK)

# ══════════════════════════════════════════════════════════════════════════════
# SLIDE 13 — THANK YOU
# ══════════════════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_rect(slide, 0, 0, 13.33, 7.5, fill=DARK)
add_rect(slide, 0, 0, 13.33, 0.08, fill=TEAL)
add_rect(slide, 0, 7.42, 13.33, 0.08, fill=TEAL)
add_rect(slide, 4.5, 3.55, 4.33, 0.06, fill=BLUE)

add_text(slide, 'Thank You', 1, 1.8, 11.33, 1.2,
         size=64, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text(slide, 'LungAI — Lung Cancer Detection from CT Scans',
         1, 3.1, 11.33, 0.6, size=20, color=TEAL, align=PP_ALIGN.CENTER)
add_text(slide,
    'ResNet50  ·  Transfer Learning  ·  BCEWithLogitsLoss  ·  Adam  ·  Grad-CAM  ·  Flask',
    1, 4.1, 11.33, 0.5, size=14, color=RGBColor(0xaa,0xbb,0xcc), align=PP_ALIGN.CENTER)

prs.save(r'C:\Users\Ranjit Exelligent\Desktop\ML PROJECT\LungAI_Presentation.pptx')
print("PPT saved successfully.")
