from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, Preformatted
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT

OUTPUT = r"C:\Users\Ranjit Exelligent\Desktop\ML PROJECT\LungAI_Technical_Explanation.pdf"

doc = SimpleDocTemplate(
    OUTPUT, pagesize=A4,
    leftMargin=2*cm, rightMargin=2*cm,
    topMargin=2*cm, bottomMargin=2*cm
)

styles = getSampleStyleSheet()

# Custom styles
title_style = ParagraphStyle('Title2', parent=styles['Title'],
    fontSize=22, textColor=colors.HexColor('#1a1a2e'), spaceAfter=6)

subtitle_style = ParagraphStyle('Subtitle', parent=styles['Normal'],
    fontSize=11, textColor=colors.HexColor('#555555'),
    alignment=TA_CENTER, spaceAfter=20)

h1 = ParagraphStyle('H1', parent=styles['Heading1'],
    fontSize=14, textColor=colors.HexColor('#1a1a2e'),
    spaceBefore=18, spaceAfter=6,
    borderPad=4)

h2 = ParagraphStyle('H2', parent=styles['Heading2'],
    fontSize=12, textColor=colors.HexColor('#0066cc'),
    spaceBefore=12, spaceAfter=4)

body = ParagraphStyle('Body', parent=styles['Normal'],
    fontSize=9.5, leading=14, spaceAfter=6)

formula = ParagraphStyle('Formula', parent=styles['Normal'],
    fontSize=9, leading=13, fontName='Courier',
    backColor=colors.HexColor('#f4f4f4'),
    borderPad=6, leftIndent=12, spaceAfter=8)

bullet = ParagraphStyle('Bullet', parent=styles['Normal'],
    fontSize=9.5, leading=14, leftIndent=16, spaceAfter=3,
    bulletIndent=6)

def h(text): return Paragraph(text, h1)
def h2p(text): return Paragraph(text, h2)
def p(text): return Paragraph(text, body)
def f(text): return Paragraph(text.replace('\n', '<br/>'), formula)
def b(text): return Paragraph(f'&#8226; {text}', bullet)
def sp(n=8): return Spacer(1, n)
def hr(): return HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#cccccc'), spaceAfter=4)

def table(data, col_widths=None, header=True):
    t = Table(data, colWidths=col_widths, repeatRows=1 if header else 0)
    style = [
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
        ('FONTSIZE', (0,0), (-1,-1), 8.5),
        ('LEADING', (0,0), (-1,-1), 12),
        ('GRID', (0,0), (-1,-1), 0.4, colors.HexColor('#cccccc')),
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [colors.white, colors.HexColor('#f7f9fc')]),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
    ]
    if header:
        style += [
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1a1a2e')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ]
    t.setStyle(TableStyle(style))
    return t

story = []

# ── COVER ──────────────────────────────────────────────────────────────────────
story.append(sp(40))
story.append(Paragraph("LungAI", title_style))
story.append(Paragraph("Complete Technical Deep Dive", subtitle_style))
story.append(sp(4))
story.append(hr())
story.append(sp(4))
story.append(Paragraph("Lung Cancer Detection from CT Scans using Deep Learning", subtitle_style))
story.append(sp(8))
story.append(Paragraph(
    "This document covers every technical component of the LungAI system — "
    "from raw CT scan input to final prediction — including all mathematical "
    "formulas, model architecture, training strategy, evaluation metrics, and "
    "explainability via Grad-CAM.",
    ParagraphStyle('IntroBody', parent=body, alignment=TA_CENTER, textColor=colors.HexColor('#444444'))
))
story.append(PageBreak())

# ── 1. PROBLEM DEFINITION ──────────────────────────────────────────────────────
story.append(h("1. Problem Definition"))
story.append(hr())
story.append(p("LungAI performs <b>binary image classification</b> on CT scan slices to detect lung cancer."))
story.append(table([
    ["Property", "Detail"],
    ["Task", "Binary Classification (Normal vs Abnormal)"],
    ["Input", "CT scan image — H \u00d7 W \u00d7 3 (RGB)"],
    ["Output", "Probability score p \u2208 [0, 1]"],
    ["Classes", "Abnormal (Benign + Malignant) = 0 \u2502 Normal = 1"],
    ["Decision Rule", "p > 0.5 \u2192 Normal \u2502 p \u2264 0.5 \u2192 Abnormal/Cancer"],
], col_widths=[5*cm, 11*cm]))
story.append(sp())
story.append(p("<b>Label encoding note:</b> ImageFolder sorts folders alphabetically — 'Abnormal' comes before 'Normal', so Abnormal=0 and Normal=1. This means the sigmoid output p = P(Normal). A high p means Normal; a low p means Abnormal."))

# ── 2. DATASET ─────────────────────────────────────────────────────────────────
story.append(sp())
story.append(h("2. Dataset & Splitting"))
story.append(hr())
story.append(p("<b>Source:</b> IQ-OTH/NCCD Lung Cancer Dataset (Kaggle) — real CT scan slices labelled Normal, Benign, and Malignant. Benign and Malignant are merged into a single 'Abnormal' class."))
story.append(sp(4))
story.append(h2p("Split Formula"))
story.append(f(
    "Total N samples, shuffled with seed=42\n\n"
    "test_split  = floor(0.10 x N)          <- 10% Test\n"
    "valid_split = floor(0.15 x N)          <- 15% Validation\n"
    "train_split = N - test_split - valid_split  <- 75% Train\n\n"
    "Train indices: [0               -> train_split)\n"
    "Val   indices: [train_split     -> train_split + valid_split)\n"
    "Test  indices: [train_split + valid_split -> N)"
))
story.append(p("A custom <b>SubsetWithTransform</b> class wraps the ImageFolder so each split receives its own transform (augmented for train, deterministic for val/test)."))

# ── 3. PREPROCESSING ──────────────────────────────────────────────────────────
story.append(sp())
story.append(h("3. Data Preprocessing & Augmentation"))
story.append(hr())
story.append(h2p("3.1 Normalization"))
story.append(p("ResNet50 was pre-trained on ImageNet. To reuse its learned features, input pixels must match ImageNet's statistical distribution:"))
story.append(f(
    "x_normalized = (x_raw - mean) / std\n\n"
    "mean = [0.485, 0.456, 0.406]   (RGB channel means of ImageNet)\n"
    "std  = [0.229, 0.224, 0.225]   (RGB channel std devs of ImageNet)"
))
story.append(h2p("3.2 Training Augmentations (applied in order)"))
story.append(table([
    ["Step", "Operation", "Purpose"],
    ["1", "Resize(244\u00d7244)", "Pad slightly before random crop"],
    ["2", "RandomCrop(224\u00d7224)", "Random spatial offset \u00b110px"],
    ["3", "RandomHorizontalFlip(p=0.5)", "Mirror symmetry"],
    ["4", "RandomVerticalFlip(p=0.1)", "Rare flips for variety"],
    ["5", "RandomRotation(\u00b115\u00b0)", "Orientation variance"],
    ["6", "RandomAffine(translate=(0.1,0.1))", "Shift \u00b110% of image dimensions"],
    ["7", "ColorJitter(brightness=0.3, contrast=0.3, saturation=0.1)", "Simulate scanner variation"],
    ["8", "RandomGrayscale(p=0.1)", "10% chance: convert to grayscale (replicated to 3ch)"],
    ["9", "ToTensor()", "PIL [0,255] \u2192 float [0,1], HWC \u2192 CHW"],
    ["10", "Normalize(mean, std)", "ImageNet normalization as above"],
], col_widths=[1*cm, 7.5*cm, 7.5*cm]))
story.append(sp(4))
story.append(p("<b>Val/Test:</b> Only Resize(224\u00d7224) + ToTensor + Normalize — fully deterministic, no randomness."))

# ── 4. MODEL ARCHITECTURE ─────────────────────────────────────────────────────
story.append(PageBreak())
story.append(h("4. Model Architecture — ResNet50 Deep Dive"))
story.append(hr())

story.append(h2p("4.1 Why ResNet50?"))
story.append(p("ResNet50 solves the <b>vanishing gradient problem</b> in deep networks. Without skip connections, gradients shrink exponentially during backpropagation, making very deep networks untrainable. ResNet adds identity shortcuts that let gradients flow directly."))

story.append(h2p("4.2 Residual Block — Core Formula"))
story.append(f(
    "Standard block:\n"
    "    y = F(x, {Wi}) + x\n\n"
    "If dimensions differ (downsampling), a 1x1 projection Ws is used:\n"
    "    y = F(x, {Wi}) + Ws * x\n\n"
    "x         = input to the block\n"
    "F(x,{Wi}) = learned residual (what to ADD to the identity)\n"
    "y         = block output"
))
story.append(p("The network only needs to learn the <b>difference</b> from the identity — far easier than learning the full transformation from scratch."))

story.append(h2p("4.3 Full ResNet50 Architecture"))
story.append(f(
    "INPUT: 224 x 224 x 3\n"
    "|\n"
    "+-- Conv1: 7x7, stride=2, 64 filters   -> 112x112x64\n"
    "+-- BatchNorm + ReLU\n"
    "+-- MaxPool: 3x3, stride=2             -> 56x56x64\n"
    "|\n"
    "+-- Layer1 (conv2_x): 3 Bottleneck blocks  -> 56x56x256\n"
    "+-- Layer2 (conv3_x): 4 Bottleneck blocks  -> 28x28x512\n"
    "+-- Layer3 (conv4_x): 6 Bottleneck blocks  -> 14x14x1024\n"
    "+-- Layer4 (conv5_x): 3 Bottleneck blocks  -> 7x7x2048\n"
    "|\n"
    "+-- AdaptiveAvgPool(1x1)               -> 2048-dim vector\n"
    "|\n"
    "+-- [REPLACED] Custom FC Head:\n"
    "       Linear(2048 -> 512)\n"
    "       ReLU\n"
    "       Dropout(p=0.3)\n"
    "       Linear(512 -> 1)               -> single logit z"
))
story.append(p("Total original ResNet50 parameters: ~25.6 million. Custom head adds ~1.05 million (2048\u00d7512 + 512 + 512\u00d71 + 1)."))

story.append(h2p("4.4 Bottleneck Block Detail (used in Layer4 — Grad-CAM target)"))
story.append(f(
    "Input x: H x W x C_in\n"
    "    |\n"
    "    +-- 1x1 Conv (C_in -> C_mid, reduce channels) -> BatchNorm -> ReLU\n"
    "    +-- 3x3 Conv (C_mid -> C_mid, spatial feats)  -> BatchNorm -> ReLU\n"
    "    +-- 1x1 Conv (C_mid -> C_out, expand channels) -> BatchNorm\n"
    "    +-- Skip connection: x + above -> ReLU\n\n"
    "For Layer4: C_in=1024, C_mid=512, C_out=2048"
))

story.append(h2p("4.5 Batch Normalization Formula"))
story.append(f(
    "         x - mu_B\n"
    "x_hat = --------- * gamma + beta\n"
    "        sqrt(sigma^2_B + eps)\n\n"
    "mu_B    = mean of current batch\n"
    "sigma_B = std dev of current batch\n"
    "gamma, beta = learned scale and shift parameters\n"
    "eps     = 1e-5 (numerical stability)"
))

story.append(h2p("4.6 ReLU Formula"))
story.append(f("ReLU(x) = max(0, x)\n\nKills negative activations to zero; introduces non-linearity."))

story.append(h2p("4.7 Dropout Formula"))
story.append(f(
    "           0              with probability p=0.3   (training)\n"
    "output = {\n"
    "           x / (1-p)     with probability (1-p)    (training)\n\n"
    "During inference: dropout is DISABLED (model.eval() mode)"
))
story.append(p("Division by (1-p) keeps the expected output magnitude the same at train and test time."))

# ── 5. TRANSFER LEARNING ──────────────────────────────────────────────────────
story.append(PageBreak())
story.append(h("5. Transfer Learning Strategy"))
story.append(hr())
story.append(h2p("Phase 1 — Head Only Training (Backbone Frozen)"))
story.append(p("All 25.6M ResNet50 backbone parameters have <b>requires_grad=False</b>. Only the ~1.05M custom head parameters are trained. This protects ImageNet features from being destroyed by large early gradients."))
story.append(f(
    "# Freeze ALL backbone parameters\n"
    "for param in model.parameters():\n"
    "    param.requires_grad = False\n\n"
    "# New head is unfrozen by default:\n"
    "model.fc = Sequential(\n"
    "    Linear(2048, 512), ReLU(), Dropout(0.3), Linear(512, 1)\n"
    ")"
))
story.append(h2p("Phase 2 — Fine-Tuning (Unfreeze Last 2 Layer Groups)"))
story.append(p("After 10 epochs, the last 2 children of the model (Layer4 + FC head) are unfrozen. Phase 2 LR is 10\u00d7 smaller to make careful, small adjustments to pretrained features."))
story.append(f(
    "children = list(model.children())\n"
    "# Unfreeze last 2: [layer4, custom fc head]\n"
    "for i, child in enumerate(reversed(children)):\n"
    "    if i < 2:\n"
    "        for param in child.parameters():\n"
    "            param.requires_grad = True\n\n"
    "Phase 1 LR: 1e-4\n"
    "Phase 2 LR: 1e-4 * 0.1 = 1e-5"
))

# ── 6. LOSS FUNCTION ──────────────────────────────────────────────────────────
story.append(sp())
story.append(h("6. Loss Function — Binary Cross-Entropy with Logits"))
story.append(hr())
story.append(p("The model outputs a raw <b>logit</b> z (unbounded real number). BCEWithLogitsLoss fuses sigmoid + binary cross-entropy in one numerically stable operation:"))
story.append(f(
    "BCEWithLogitsLoss(z, y) = -[ y * log(sigmoid(z)) + (1-y) * log(1 - sigmoid(z)) ]\n\n"
    "where sigmoid(z) = 1 / (1 + exp(-z))\n"
    "      y           = true label (0 or 1)\n"
    "      z           = raw model output logit\n\n"
    "Averaged over batch of N samples:\n"
    "L = (1/N) * SUM_i { -[ yi * log(sigmoid(zi)) + (1-yi) * log(1-sigmoid(zi)) ] }"
))
story.append(table([
    ["Scenario", "Loss value"],
    ["y=1 (Abnormal), sigmoid(z)\u22480 (model says Normal)", "Very HIGH \u2192 large penalty"],
    ["y=1 (Abnormal), sigmoid(z)\u22481 (model says Abnormal)", "\u22480 \u2192 near-zero loss"],
    ["y=0 (Normal), sigmoid(z)\u22481 (model says Abnormal)", "Very HIGH \u2192 large penalty"],
    ["y=0 (Normal), sigmoid(z)\u22480 (model says Normal)", "\u22480 \u2192 near-zero loss"],
], col_widths=[10*cm, 6*cm]))

# ── 7. OPTIMIZER ──────────────────────────────────────────────────────────────
story.append(PageBreak())
story.append(h("7. Optimizer — Adam"))
story.append(hr())
story.append(p("Adam (Adaptive Moment Estimation) maintains per-parameter learning rates using first and second moment estimates of gradients:"))
story.append(f(
    "g_t  = gradient of loss w.r.t. parameters at step t\n\n"
    "m_t  = beta1 * m_{t-1} + (1 - beta1) * g_t        <- 1st moment (momentum)\n"
    "v_t  = beta2 * v_{t-1} + (1 - beta2) * g_t^2      <- 2nd moment (RMSProp)\n\n"
    "m_hat = m_t / (1 - beta1^t)                        <- bias correction\n"
    "v_hat = v_t / (1 - beta2^t)                        <- bias correction\n\n"
    "theta_t = theta_{t-1} - alpha * m_hat / (sqrt(v_hat) + eps)\n\n"
    "Defaults used:\n"
    "  beta1 = 0.9      (momentum decay)\n"
    "  beta2 = 0.999    (RMS decay)\n"
    "  eps   = 1e-8     (numerical stability)\n"
    "  alpha = 1e-4     (Phase 1) or 1e-5 (Phase 2)"
))
story.append(p("<b>Why Adam over SGD?</b> Adam adapts the LR per parameter. Rarely-updated params get larger effective steps; frequently-updated params get smaller steps. Converges faster with less manual LR tuning."))

# ── 8. LR SCHEDULERS ─────────────────────────────────────────────────────────
story.append(sp())
story.append(h("8. Learning Rate Schedulers"))
story.append(hr())
story.append(h2p("Phase 1 — ReduceLROnPlateau"))
story.append(p("Monitors validation loss. If no improvement for <b>patience=3</b> epochs, multiply LR by <b>factor=0.3</b>:"))
story.append(f(
    "if val_loss has not improved for 3 consecutive epochs:\n"
    "    lr_new = lr_current * 0.3\n\n"
    "Gives the optimizer a 'kick' when stuck in a plateau."
))
story.append(h2p("Phase 2 — CosineAnnealingLR"))
story.append(p("Smoothly decays LR following a cosine curve over <b>T_max = remaining epochs</b>:"))
story.append(f(
    "lr_t = eta_min + (eta_max - eta_min) / 2 * (1 + cos(pi * t / T_max))\n\n"
    "eta_max = 1e-5   (Phase 2 starting LR)\n"
    "eta_min = 1e-7   (floor LR)\n"
    "t       = current epoch within Phase 2\n\n"
    "At t=0:       lr = eta_max   (starts high)\n"
    "At t=T_max/2: lr = (eta_max + eta_min) / 2\n"
    "At t=T_max:   lr = eta_min   (ends at minimum)"
))
story.append(p("<b>Why cosine?</b> The smooth decay avoids overshooting near convergence. Large updates early, tiny updates at the end — ideal for fine-tuning pretrained layers."))

# ── 9. TRAINING LOOP ──────────────────────────────────────────────────────────
story.append(PageBreak())
story.append(h("9. Training Loop — Forward & Backward Pass"))
story.append(hr())
story.append(h2p("Forward Pass"))
story.append(f(
    "images  -> ResNet50 backbone -> 2048-dim vector\n"
    "        -> Linear(2048->512) -> ReLU -> Dropout\n"
    "        -> Linear(512->1)\n"
    "        -> logit z   (single unbounded number)\n\n"
    "loss = BCEWithLogitsLoss(z, y_true)"
))
story.append(h2p("Backward Pass (Backpropagation via Chain Rule)"))
story.append(f(
    "dL/dz = sigmoid(z) - y             <- gradient of BCE w.r.t. logit\n\n"
    "Chain rule propagates through each layer:\n"
    "  dL/dW2 = dL/dz  * dz/dW2\n"
    "  dL/dh1 = dL/dz  * dz/dh1\n"
    "  dL/dW1 = dL/dh1 * dh1/dW1\n"
    "  ... back through Dropout, Layer4, Layer3, etc.\n\n"
    "Then Adam updates: theta <- theta - Adam_step(dL/dtheta)"
))
story.append(h2p("Per-Epoch Metrics"))
story.append(f(
    "Epoch Loss     = SUM(loss_i * batch_size_i) / N_total\n\n"
    "Epoch Accuracy = correct_predictions / N_total\n"
    "                 where correct = (sigmoid(z) > 0.5) == y_true"
))

# ── 10. EARLY STOPPING ────────────────────────────────────────────────────────
story.append(sp())
story.append(h("10. Early Stopping"))
story.append(hr())
story.append(f(
    "no_improve = 0   (counter)\n\n"
    "Each epoch:\n"
    "  if val_loss < best_loss:\n"
    "      best_loss = val_loss\n"
    "      save model weights\n"
    "      no_improve = 0\n"
    "  else:\n"
    "      no_improve += 1\n"
    "      if no_improve >= patience (7):\n"
    "          STOP training\n"
    "          restore best saved weights"
))
story.append(p("<b>Why:</b> Prevents overfitting. The model may keep improving on the training set while degrading on unseen validation data. Restoring best weights ensures the saved model is the most generalizable one, not the most overfit one."))

# ── 11. INFERENCE ─────────────────────────────────────────────────────────────
story.append(sp())
story.append(h("11. Inference Pipeline"))
story.append(hr())
story.append(f(
    "1. Load image -> PIL RGB\n"
    "2. Resize to 224x224\n"
    "3. ToTensor(): divide by 255, shape [3, 224, 224]\n"
    "4. Normalize with ImageNet mean/std\n"
    "5. unsqueeze(0): add batch dim -> shape [1, 3, 224, 224]\n"
    "6. Forward pass -> logit z\n"
    "7. p = sigmoid(z) = 1 / (1 + exp(-z))\n\n"
    "8. if p > 0.5 -> 'Normal',           confidence = p\n"
    "   else       -> 'Abnormal/Cancer',  confidence = 1 - p"
))

# ── 12. EVALUATION METRICS ────────────────────────────────────────────────────
story.append(PageBreak())
story.append(h("12. Evaluation Metrics — All Formulas"))
story.append(hr())
story.append(p("All metrics are computed on the <b>held-out test set only</b>, using threshold 0.5 on sigmoid probability."))
story.append(h2p("Confusion Matrix"))
story.append(table([
    ["", "Predicted Normal", "Predicted Abnormal"],
    ["Actual Normal", "TN (True Negative)", "FP (False Positive)"],
    ["Actual Abnormal", "FN (False Negative)", "TP (True Positive)"],
], col_widths=[5*cm, 6*cm, 5*cm], header=False))
story.append(sp(8))
story.append(h2p("Formulas"))
story.append(table([
    ["Metric", "Formula", "What it measures"],
    ["Accuracy", "(TP+TN)/(TP+TN+FP+FN)", "Overall fraction correct"],
    ["Precision", "TP / (TP+FP)", "Of predicted cancer, how many are real?"],
    ["Recall", "TP / (TP+FN)", "Of actual cancer, how many were caught?"],
    ["F1 Score", "2*(P*R)/(P+R)", "Harmonic mean of Precision & Recall"],
    ["ROC-AUC", "Area under TPR vs FPR curve", "Threshold-independent ranking ability"],
], col_widths=[3.5*cm, 5.5*cm, 7*cm]))
story.append(sp(6))
story.append(h2p("ROC Curve Detail"))
story.append(f(
    "For each threshold theta in [0,1]:\n"
    "  TPR(theta) = TP(theta) / (TP(theta) + FN(theta))   <- Recall / Sensitivity\n"
    "  FPR(theta) = FP(theta) / (FP(theta) + TN(theta))   <- 1 - Specificity\n\n"
    "AUC = integral from 0 to 1 of TPR(FPR) d(FPR)\n\n"
    "AUC = 1.0  -> perfect classifier\n"
    "AUC = 0.5  -> random classifier (diagonal line)\n"
    "AUC = 0.0  -> perfectly wrong"
))
story.append(p("<b>Recall is the most critical metric</b> for cancer detection — a missed cancer (False Negative) is life-threatening, so maximising recall is prioritised over precision."))

# ── 13. GRAD-CAM ──────────────────────────────────────────────────────────────
story.append(PageBreak())
story.append(h("13. Grad-CAM — Explainability"))
story.append(hr())
story.append(p("Gradient-weighted Class Activation Mapping answers: <b>'Which pixels influenced this prediction?'</b>"))
story.append(p("<b>Target layer:</b> model.layer4[-1] — the final residual block, outputting feature maps of shape [1, 2048, 7, 7]."))
story.append(sp(4))
story.append(h2p("Step 1 — Forward Pass with Hook (Save Activations)"))
story.append(f(
    "A forward hook is registered on layer4[-1].\n"
    "It saves the activation maps A^k during the forward pass:\n\n"
    "  A^k in R^(7x7),  k = 1...2048  (one feature map per filter)"
))
story.append(h2p("Step 2 — Backward Pass with Hook (Save Gradients)"))
story.append(f(
    "score.backward()  ->  computes dL/dA^k_{ij} for every spatial position (i,j)\n\n"
    "A backward hook saves: G^k in R^(7x7) for each filter k"
))
story.append(h2p("Step 3 — Global Average Pool the Gradients (Importance Weights)"))
story.append(f(
    "alpha^k = (1/Z) * SUM_i SUM_j  dL/dA^k_{ij}\n\n"
    "where Z = 7*7 = 49  (spatial size)\n"
    "alpha^k = scalar importance weight for filter k"
))
story.append(h2p("Step 4 — Weighted Sum of Activation Maps"))
story.append(f(
    "L_GradCAM = ReLU( SUM_k  alpha^k * A^k )\n\n"
    "L_GradCAM in R^(7x7)\n"
    "ReLU keeps only POSITIVE contributions (regions that increase the score)"
))
story.append(h2p("Step 5 — Normalize to [0,1]"))
story.append(f("L_hat = L_GradCAM / max(L_GradCAM)"))
story.append(h2p("Step 6 — Upscale and Overlay on Image"))
story.append(f(
    "L_hat resized from 7x7 -> 224x224 (bilinear interpolation)\n\n"
    "heatmap = cv2.applyColorMap(255 * L_hat, COLORMAP_JET)\n"
    "          Blue=low influence, Red/Yellow=high influence\n\n"
    "cam_overlay = heatmap * alpha + original_image * (1 - alpha),  alpha=0.5"
))
story.append(p("The result shows which regions of the CT scan the model 'looked at' most when making its decision. Red/yellow = most influential, blue = least influential."))

# ── 14. WEB APPLICATION ───────────────────────────────────────────────────────
story.append(PageBreak())
story.append(h("14. Web Application Pipeline"))
story.append(hr())
story.append(h2p("Startup (app.py)"))
story.append(f(
    "1. Load best_model.pth weights -> ResNet50 model\n"
    "2. model.eval()  (disables Dropout; BatchNorm uses running stats not batch stats)\n"
    "3. Register Grad-CAM hooks on model.layer4[-1]   (done ONCE at startup)\n"
    "4. Create threading.Lock()  (backward() is not thread-safe)\n"
    "5. Flask app starts on port 5000"
))
story.append(h2p("POST /predict Endpoint Flow"))
story.append(f(
    "1.  Validate file extension (.png/.jpg/.bmp/.tiff/.webp, max 16MB)\n"
    "2.  PIL.open() -> convert to RGB\n"
    "3.  Transform: Resize(224) -> ToTensor -> Normalize\n"
    "4.  Acquire inference_lock  (blocks concurrent requests)\n"
    "5.  Grad-CAM: forward+backward -> heatmap mask float32 [7x7]\n"
    "6.  Second forward (torch.no_grad()) -> clean probability p\n"
    "7.  Release lock\n"
    "8.  Resize mask 7x7 -> 224x224\n"
    "9.  Blend heatmap onto image (alpha=0.5)\n"
    "10. Encode both original + CAM overlay as base64 PNG data URIs\n"
    "11. Return JSON:\n"
    "    { prediction, confidence, raw_score, cam_image, orig_image }"
))
story.append(p("<b>Why two forward passes?</b> The first (with gradients) is for Grad-CAM. A second clean pass (no_grad) gives an unaffected probability score — gradient bookkeeping can slightly alter numerical results."))

# ── 15. COMPLETE DATA FLOW ────────────────────────────────────────────────────
story.append(sp())
story.append(h("15. Complete End-to-End Data Flow"))
story.append(hr())
story.append(f(
    "Raw CT scan JPEG/PNG on disk\n"
    "    |\n"
    "    v\n"
    "PIL.Image.open() -> convert('RGB')   [H x W x 3, uint8 0-255]\n"
    "    |\n"
    "    v\n"
    "Resize(244x244) -> RandomCrop(224x224) + augmentations  [train only]\n"
    "    |\n"
    "    v\n"
    "ToTensor(): divide by 255, permute HWC->CHW  [3 x 224 x 224, float32 0-1]\n"
    "    |\n"
    "    v\n"
    "Normalize(mean=[.485,.456,.406], std=[.229,.224,.225])\n"
    "    |\n"
    "    v\n"
    "Stack into batch [B x 3 x 224 x 224]\n"
    "    |\n"
    "    v\n"
    "ResNet50 backbone:\n"
    "  Conv1 -> BN -> ReLU -> MaxPool\n"
    "  -> Layer1 (3 bottlenecks) -> Layer2 (4) -> Layer3 (6) -> Layer4 (3)\n"
    "  -> AdaptiveAvgPool -> [B x 2048]\n"
    "    |\n"
    "    v\n"
    "Custom head:\n"
    "  Linear(2048->512) -> ReLU -> Dropout(0.3) -> Linear(512->1)\n"
    "  -> [B x 1] raw logit z\n"
    "    |\n"
    "    v\n"
    "BCEWithLogitsLoss(z, y) -> scalar loss L\n"
    "    |\n"
    "    v\n"
    "loss.backward() -> gradients through all unfrozen layers\n"
    "    |\n"
    "    v\n"
    "Adam.step() -> update weights\n"
    "    |\n"
    "    v\n"
    "[Inference] sigmoid(z) -> p in [0,1]\n"
    "  p > 0.5 -> Normal\n"
    "  p <= 0.5 -> Abnormal/Cancer\n"
    "    |\n"
    "    v\n"
    "Grad-CAM heatmap overlaid -> visual explanation of decision"
))

# ── 16. HYPERPARAMETERS TABLE ─────────────────────────────────────────────────
story.append(PageBreak())
story.append(h("16. Hyperparameters Summary"))
story.append(hr())
story.append(table([
    ["Parameter", "Phase 1", "Phase 2"],
    ["Epochs", "10", "up to 20 (remaining)"],
    ["Learning Rate", "1e-4", "1e-5"],
    ["Optimizer", "Adam", "Adam"],
    ["beta1 / beta2", "0.9 / 0.999", "0.9 / 0.999"],
    ["LR Scheduler", "ReduceLROnPlateau\n(factor=0.3, patience=3)", "CosineAnnealingLR\n(T_max=remaining, eta_min=1e-7)"],
    ["Early Stopping", "patience=7", "patience=7"],
    ["Batch Size", "32", "32"],
    ["Loss Function", "BCEWithLogitsLoss", "BCEWithLogitsLoss"],
    ["Dropout", "0.3", "0.3"],
    ["Input Size", "224 \u00d7 224", "224 \u00d7 224"],
    ["Decision Threshold", "0.5", "0.5"],
    ["Trainable Layers", "Head only (~1.05M params)", "Head + Layer4 (~12M params)"],
    ["Grad-CAM Target", "model.layer4[-1]", "model.layer4[-1]"],
], col_widths=[5.5*cm, 6*cm, 5.5*cm]))

story.append(sp(20))
story.append(hr())
story.append(Paragraph(
    "Generated by LungAI Technical Documentation — 2026",
    ParagraphStyle('Footer', parent=styles['Normal'],
        fontSize=8, textColor=colors.HexColor('#888888'), alignment=TA_CENTER)
))

doc.build(story)
print("PDF saved successfully.")
