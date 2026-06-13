"""
Creates three block diagram PNG images for the IEEE report:
  1. System Architecture (end-to-end pipeline)
  2. Two-Phase Training Pipeline
  3. ResNet-50 Model Architecture
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import os

os.makedirs('report_assets', exist_ok=True)

# ── Shared helpers ─────────────────────────────────────────────────────────
def box(ax, x, y, w, h, label, sublabel='', facecolor='#2E4057', textcolor='white',
        fontsize=9, sublabelsize=7.5, radius=0.04):
    fancy = FancyBboxPatch((x - w/2, y - h/2), w, h,
                           boxstyle=f"round,pad=0",
                           linewidth=1.2, edgecolor='white',
                           facecolor=facecolor)
    ax.add_patch(fancy)
    if sublabel:
        ax.text(x, y + 0.055, label, ha='center', va='center',
                fontsize=fontsize, color=textcolor, fontweight='bold', wrap=True)
        ax.text(x, y - 0.075, sublabel, ha='center', va='center',
                fontsize=sublabelsize, color=textcolor, alpha=0.85, style='italic')
    else:
        ax.text(x, y, label, ha='center', va='center',
                fontsize=fontsize, color=textcolor, fontweight='bold',
                multialignment='center')

def arrow(ax, x1, y1, x2, y2, color='#AAB7C4', lw=1.5):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='->', color=color, lw=lw,
                                connectionstyle='arc3,rad=0.0'))

# ─────────────────────────────────────────────────────────────────────────────
# DIAGRAM 1 — System Architecture (End-to-End Pipeline)
# ─────────────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(11, 3.4))
fig.patch.set_facecolor('#1A2635')
ax.set_facecolor('#1A2635')
ax.set_xlim(0, 11)
ax.set_ylim(0, 3.4)
ax.axis('off')

ax.text(5.5, 3.15, 'LungAI — End-to-End System Architecture',
        ha='center', va='center', fontsize=11, color='white', fontweight='bold')

# Row 1: Input pipeline (y=2.3)
Y1 = 2.25
nodes1 = [
    (0.85, Y1, 1.35, 0.55, 'CT Scan\nInput',      'DICOM / PNG / JPG',   '#1565C0'),
    (2.55, Y1, 1.35, 0.55, 'Preprocessing',       'Resize · Normalize',   '#1976D2'),
    (4.25, Y1, 1.35, 0.55, 'ResNet-50\nBackbone', 'ImageNet Pretrained',  '#0288D1'),
    (5.95, Y1, 1.35, 0.55, 'Custom\nHead',        'FC-512 · Dropout',     '#0097A7'),
    (7.65, Y1, 1.35, 0.55, 'Sigmoid\nOutput',     'P(Normal) ∈ [0,1]',   '#00796B'),
    (9.35, Y1, 1.35, 0.55, 'Prediction\n+ Confidence', 'Normal / Abnormal', '#2E7D32'),
]
for x, y, w, h, label, sub, col in nodes1:
    box(ax, x, y, w, h, label, sub, facecolor=col, fontsize=8, sublabelsize=6.8)

# Arrows row 1
for i in range(len(nodes1)-1):
    x1 = nodes1[i][0] + nodes1[i][2]/2
    x2 = nodes1[i+1][0] - nodes1[i+1][2]/2
    arrow(ax, x1, Y1, x2, Y1)

# Row 2: Grad-CAM branch (y=1.15)
Y2 = 1.15
nodes2 = [
    (2.55, Y2, 1.35, 0.55, 'Forward\nHook',       'Save Activations',     '#4527A0'),
    (4.25, Y2, 1.35, 0.55, 'Backward\nHook',      'Save Gradients',       '#6A1B9A'),
    (5.95, Y2, 1.35, 0.55, 'GAP\nWeighting',      'Weight Channels',      '#AD1457'),
    (7.65, Y2, 1.35, 0.55, 'Heatmap\nGeneration', 'ReLU + Normalize',     '#C62828'),
    (9.35, Y2, 1.35, 0.55, 'Overlay\nVisualization','JET Colormap α=0.5', '#E65100'),
]
for x, y, w, h, label, sub, col in nodes2:
    box(ax, x, y, w, h, label, sub, facecolor=col, fontsize=8, sublabelsize=6.8)

for i in range(len(nodes2)-1):
    x1 = nodes2[i][0] + nodes2[i][2]/2
    x2 = nodes2[i+1][0] - nodes2[i+1][2]/2
    arrow(ax, x1, Y2, x2, Y2)

# Vertical connectors (backbone -> hooks)
arrow(ax, nodes1[2][0], Y1-0.275, nodes2[0][0], Y2+0.275, color='#90CAF9')
arrow(ax, nodes1[3][0], Y1-0.275, nodes2[1][0], Y2+0.275, color='#90CAF9')

# Row 3: Web layer (y=0.25)
Y3 = 0.38
web_nodes = [
    (1.8,  Y3, 1.8, 0.42, 'Flask Backend  /predict endpoint',  '',  '#37474F'),
    (4.7,  Y3, 1.8, 0.42, 'Base64 JSON Response',              '',  '#37474F'),
    (7.6,  Y3, 1.8, 0.42, 'Browser UI  (Vanilla JS + CSS)',    '',  '#37474F'),
    (10.1, Y3, 1.2, 0.42, 'Doctor\nReview',                    '',  '#1B5E20'),
]
for x, y, w, h, label, sub, col in web_nodes:
    box(ax, x, y, w, h, label, sub, facecolor=col, fontsize=7.8)
for i in range(len(web_nodes)-1):
    x1 = web_nodes[i][0] + web_nodes[i][2]/2
    x2 = web_nodes[i+1][0] - web_nodes[i+1][2]/2
    arrow(ax, x1, Y3, x2, Y3)

# Connect predictions + overlay to Flask
arrow(ax, nodes1[-1][0], Y1-0.275, web_nodes[0][0], Y3+0.21, color='#A5D6A7')
arrow(ax, nodes2[-1][0], Y2-0.275, web_nodes[0][0]+0.4, Y3+0.21, color='#FFCC80')

# Legend
legend_items = [
    mpatches.Patch(color='#1565C0', label='Inference Pipeline'),
    mpatches.Patch(color='#4527A0', label='Grad-CAM Branch'),
    mpatches.Patch(color='#37474F', label='Web Layer'),
]
ax.legend(handles=legend_items, loc='lower left', fontsize=7,
          facecolor='#263548', edgecolor='#AAB7C4', labelcolor='white',
          framealpha=0.9, ncol=3, bbox_to_anchor=(0.0, -0.02))

plt.tight_layout(pad=0.3)
plt.savefig('report_assets/diagram_system_arch.png', dpi=150, bbox_inches='tight',
            facecolor=fig.get_facecolor())
plt.close()
print("Saved diagram_system_arch.png")


# ─────────────────────────────────────────────────────────────────────────────
# DIAGRAM 2 — Two-Phase Training Pipeline
# ─────────────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 3.6))
fig.patch.set_facecolor('#1A2635')
ax.set_facecolor('#1A2635')
ax.set_xlim(0, 10)
ax.set_ylim(0, 3.6)
ax.axis('off')

ax.text(5, 3.38, 'Two-Phase Transfer Learning Training Pipeline',
        ha='center', fontsize=11, color='white', fontweight='bold')

# Phase 1 background
p1_bg = FancyBboxPatch((0.1, 1.6), 4.6, 1.55, boxstyle="round,pad=0.05",
                        facecolor='#0D2137', edgecolor='#1976D2', linewidth=1.5, linestyle='--')
ax.add_patch(p1_bg)
ax.text(2.4, 3.08, 'PHASE 1 — Head Training (Backbone Frozen)',
        ha='center', fontsize=8.5, color='#64B5F6', fontweight='bold')

# Phase 2 background
p2_bg = FancyBboxPatch((5.3, 1.6), 4.6, 1.55, boxstyle="round,pad=0.05",
                        facecolor='#1A0D37', edgecolor='#7B1FA2', linewidth=1.5, linestyle='--')
ax.add_patch(p2_bg)
ax.text(7.6, 3.08, 'PHASE 2 — Fine-Tuning (layer4 + head)',
        ha='center', fontsize=8.5, color='#CE93D8', fontweight='bold')

# Phase 1 nodes
p1 = [
    (0.85, 2.35, 1.3, 0.5, 'CT Scan\nDataset',     '1097 images',      '#1565C0'),
    (2.4,  2.35, 1.3, 0.5, 'Adam Optimizer\nlr=1e-4', '10 epochs max', '#0277BD'),
    (3.95, 2.35, 1.3, 0.5, 'ReduceLROnPlateau\nPatience=3', 'factor=0.3', '#00838F'),
]
for x, y, w, h, l, s, c in p1:
    box(ax, x, y, w, h, l, s, facecolor=c, fontsize=8, sublabelsize=6.8)
for i in range(len(p1)-1):
    arrow(ax, p1[i][0]+p1[i][2]/2, p1[i][1], p1[i+1][0]-p1[i+1][2]/2, p1[i+1][1])

# Phase 2 nodes
p2 = [
    (5.55, 2.35, 1.3, 0.5, 'Best P1\nWeights',     'Checkpoint',           '#4527A0'),
    (7.1,  2.35, 1.3, 0.5, 'Adam Optimizer\nlr=1e-5', '20 epochs max',     '#6A1B9A'),
    (8.65, 2.35, 1.3, 0.5, 'CosineAnnealing\nT_max=20', 'eta_min=1e-7',   '#880E4F'),
]
for x, y, w, h, l, s, c in p2:
    box(ax, x, y, w, h, l, s, facecolor=c, fontsize=8, sublabelsize=6.8)
for i in range(len(p2)-1):
    arrow(ax, p2[i][0]+p2[i][2]/2, p2[i][1], p2[i+1][0]-p2[i+1][2]/2, p2[i+1][1])

# Bridge arrow P1->P2
arrow(ax, p1[-1][0]+p1[-1][2]/2+0.05, p1[-1][1],
         p2[0][0]-p2[0][2]/2-0.05,   p2[0][1], color='#F9A825')
ax.text(4.95, 2.42, 'Unfreeze\nlayer4', ha='center', fontsize=7, color='#F9A825', fontweight='bold')

# Bottom row: shared components
Y_bot = 1.15
bots = [
    (1.5,  Y_bot, 1.8, 0.45, 'BCEWithLogitsLoss',    'Numerically stable',   '#2E7D32'),
    (3.9,  Y_bot, 1.8, 0.45, 'Early Stopping\nPatience=5', 'val_loss monitor','#1B5E20'),
    (6.3,  Y_bot, 1.8, 0.45, 'Best Checkpoint\nSave', 'best_model.pth',      '#004D40'),
    (8.7,  Y_bot, 1.8, 0.45, 'Final Model\nEvaluation', 'Test set metrics',  '#1A237E'),
]
for x, y, w, h, l, s, c in bots:
    box(ax, x, y, w, h, l, s, facecolor=c, fontsize=8, sublabelsize=6.8)
for i in range(len(bots)-1):
    arrow(ax, bots[i][0]+bots[i][2]/2, bots[i][1],
              bots[i+1][0]-bots[i+1][2]/2, bots[i+1][1])

# Connect phases to bottom
arrow(ax, 2.4, 1.6, 2.4, Y_bot+0.225, color='#90CAF9')
arrow(ax, 7.1, 1.6, 6.3, Y_bot+0.225, color='#CE93D8')

# Data augmentation callout
aug_bg = FancyBboxPatch((0.1, 0.05), 9.8, 0.62, boxstyle="round,pad=0.04",
                          facecolor='#263548', edgecolor='#546E7A', linewidth=1)
ax.add_patch(aug_bg)
ax.text(5, 0.365, 'Augmentation (Train only):  RandomCrop · HorizontalFlip · Rotation±15° · ColorJitter · Normalize(ImageNet)',
        ha='center', va='center', fontsize=7.8, color='#B0BEC5')

plt.tight_layout(pad=0.3)
plt.savefig('report_assets/diagram_training.png', dpi=150, bbox_inches='tight',
            facecolor=fig.get_facecolor())
plt.close()
print("Saved diagram_training.png")


# ─────────────────────────────────────────────────────────────────────────────
# DIAGRAM 3 — ResNet-50 + Custom Head Architecture
# ─────────────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(11, 2.8))
fig.patch.set_facecolor('#1A2635')
ax.set_facecolor('#1A2635')
ax.set_xlim(0, 11)
ax.set_ylim(0, 2.8)
ax.axis('off')

ax.text(5.5, 2.58, 'ResNet-50 Architecture with Custom Classification Head',
        ha='center', fontsize=11, color='white', fontweight='bold')

Y = 1.55
blocks = [
    (0.7,  Y, 1.0, 0.52, 'Input\n224×224×3', '',                    '#1565C0'),
    (2.0,  Y, 1.0, 0.52, 'Conv1\n7×7, s=2',  '64 ch → 112×112',    '#1976D2'),
    (3.1,  Y, 1.0, 0.52, 'MaxPool\n3×3, s=2','56×56',               '#1976D2'),
    (4.2,  Y, 1.0, 0.52, 'Layer1\n×3 blocks','64 ch',               '#0288D1'),
    (5.3,  Y, 1.0, 0.52, 'Layer2\n×4 blocks','128 ch',              '#0097A7'),
    (6.4,  Y, 1.0, 0.52, 'Layer3\n×6 blocks','256 ch',              '#00796B'),
    (7.5,  Y, 1.0, 0.52, 'Layer4\n×3 blocks','512 ch  ★',           '#558B2F'),
    (8.6,  Y, 1.0, 0.52, 'AvgPool\nGlobal',  '2048-d',              '#F57F17'),
    (9.75, Y, 1.1, 0.52, 'Custom\nHead',      'FC512·ReLU·Drop·FC1','#E65100'),
]

for x, y, w, h, label, sub, col in blocks:
    box(ax, x, y, w, h, label, sub, facecolor=col, fontsize=7.8, sublabelsize=6.3)

for i in range(len(blocks)-1):
    x1 = blocks[i][0] + blocks[i][2]/2
    x2 = blocks[i+1][0] - blocks[i+1][2]/2
    arrow(ax, x1, Y, x2, Y)

# Frozen bracket
brk_x1, brk_x2 = 1.5, 7.0
brk_y = 1.28
ax.annotate('', xy=(brk_x2, brk_y), xytext=(brk_x1, brk_y),
            arrowprops=dict(arrowstyle='<->', color='#90CAF9', lw=1.4))
ax.text((brk_x1+brk_x2)/2, brk_y-0.16,
        'Frozen in Phase 1  (ImageNet pretrained weights)',
        ha='center', fontsize=7.5, color='#90CAF9', style='italic')

# Unfrozen bracket
unfrk_x1, unfrk_x2 = 7.0, 10.3
ax.annotate('', xy=(unfrk_x2, brk_y), xytext=(unfrk_x1, brk_y),
            arrowprops=dict(arrowstyle='<->', color='#FFCC80', lw=1.4))
ax.text((unfrk_x1+unfrk_x2)/2, brk_y-0.16,
        'Unfrozen in Phase 2  (fine-tuned)',
        ha='center', fontsize=7.5, color='#FFCC80', style='italic')

# Grad-CAM target marker
ax.text(7.5, 2.38, '★ Grad-CAM Target Layer', ha='center', fontsize=7.8,
        color='#A5D6A7', fontweight='bold')
ax.annotate('', xy=(7.5, 1.82), xytext=(7.5, 2.28),
            arrowprops=dict(arrowstyle='->', color='#A5D6A7', lw=1.4))

# Sigmoid note
ax.text(9.75, 0.72, 'σ(logit) → P(Normal)', ha='center', fontsize=7,
        color='#FFAB40', style='italic')
ax.annotate('', xy=(9.75, 1.29), xytext=(9.75, 0.82),
            arrowprops=dict(arrowstyle='->', color='#FFAB40', lw=1.2))

plt.tight_layout(pad=0.3)
plt.savefig('report_assets/diagram_model_arch.png', dpi=150, bbox_inches='tight',
            facecolor=fig.get_facecolor())
plt.close()
print("Saved diagram_model_arch.png")
print("\nAll diagrams created in report_assets/")
