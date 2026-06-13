from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY

OUTPUT = r"C:\Users\Ranjit Exelligent\Desktop\ML PROJECT\LungAI_Implementation_Details.pdf"

doc = SimpleDocTemplate(
    OUTPUT, pagesize=A4,
    leftMargin=2*cm, rightMargin=2*cm,
    topMargin=2*cm, bottomMargin=2*cm
)

styles = getSampleStyleSheet()

title_style = ParagraphStyle('MyTitle', parent=styles['Title'],
    fontSize=24, textColor=colors.HexColor('#0d1b2a'), spaceAfter=4, alignment=TA_CENTER)
subtitle_style = ParagraphStyle('Sub', parent=styles['Normal'],
    fontSize=11, textColor=colors.HexColor('#555'), alignment=TA_CENTER, spaceAfter=20)
h1 = ParagraphStyle('H1', parent=styles['Heading1'],
    fontSize=13, textColor=colors.white,
    backColor=colors.HexColor('#0d1b2a'),
    spaceBefore=14, spaceAfter=6, leftIndent=-4, borderPad=5)
h2 = ParagraphStyle('H2', parent=styles['Heading2'],
    fontSize=11, textColor=colors.HexColor('#0055aa'),
    spaceBefore=10, spaceAfter=4)
h3 = ParagraphStyle('H3', parent=styles['Heading3'],
    fontSize=10, textColor=colors.HexColor('#333'),
    spaceBefore=7, spaceAfter=3, fontName='Helvetica-Bold')
body = ParagraphStyle('Body', parent=styles['Normal'],
    fontSize=9.5, leading=15, spaceAfter=5, alignment=TA_JUSTIFY)
code = ParagraphStyle('Code', parent=styles['Normal'],
    fontSize=8.5, leading=13, fontName='Courier',
    backColor=colors.HexColor('#f0f0f0'),
    borderPad=7, leftIndent=10, spaceAfter=8, textColor=colors.HexColor('#1a1a1a'))
bullet = ParagraphStyle('Bullet', parent=styles['Normal'],
    fontSize=9.5, leading=14, leftIndent=14, spaceAfter=3)
note = ParagraphStyle('Note', parent=styles['Normal'],
    fontSize=9, leading=13, textColor=colors.HexColor('#555'),
    backColor=colors.HexColor('#fffbe6'), borderPad=6,
    leftIndent=8, spaceAfter=6)

def h(t): return Paragraph(f'&nbsp; {t}', h1)
def h2p(t): return Paragraph(t, h2)
def h3p(t): return Paragraph(t, h3)
def p(t): return Paragraph(t, body)
def c(t): return Paragraph(t.replace('\n','<br/>'), code)
def b(t): return Paragraph(f'&#8226;&nbsp; {t}', bullet)
def n(t): return Paragraph(f'<i>Note:</i> {t}', note)
def sp(v=8): return Spacer(1, v)
def hr(): return HRFlowable(width="100%", thickness=0.5,
    color=colors.HexColor('#aaaaaa'), spaceAfter=4, spaceBefore=2)

def tbl(data, widths=None, hdr=True):
    t = Table(data, colWidths=widths, repeatRows=1 if hdr else 0)
    s = [
        ('FONTNAME',(0,0),(-1,-1),'Helvetica'),
        ('FONTSIZE',(0,0),(-1,-1),8.5),
        ('LEADING',(0,0),(-1,-1),12),
        ('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#cccccc')),
        ('ROWBACKGROUNDS',(0,0),(-1,-1),[colors.white,colors.HexColor('#f5f8ff')]),
        ('VALIGN',(0,0),(-1,-1),'TOP'),
        ('TOPPADDING',(0,0),(-1,-1),5),
        ('BOTTOMPADDING',(0,0),(-1,-1),5),
        ('LEFTPADDING',(0,0),(-1,-1),6),
    ]
    if hdr:
        s += [
            ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#0d1b2a')),
            ('TEXTCOLOR',(0,0),(-1,0),colors.white),
            ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),
            ('FONTSIZE',(0,0),(-1,0),9),
        ]
    t.setStyle(TableStyle(s))
    return t

story = []

# ── COVER PAGE ────────────────────────────────────────────────────────────────
story += [sp(50),
    Paragraph('LungAI', title_style),
    Paragraph('Complete Implementation Details', subtitle_style),
    sp(4), hr(), sp(4),
    Paragraph('Lung Cancer Detection from CT Scans', subtitle_style),
    sp(10),
    Paragraph(
        'This document provides a full implementation-level walkthrough of the LungAI '
        'deep learning system — covering every file, every function, every formula, '
        'data pipeline decisions, model construction, training strategy, '
        'evaluation methodology, explainability, and deployment.',
        ParagraphStyle('CI', parent=body, alignment=TA_CENTER, textColor=colors.HexColor('#444'))),
    PageBreak()]

# ════════════════════════════════════════════════════════════════════
# SECTION 1 — PROJECT OVERVIEW
# ════════════════════════════════════════════════════════════════════
story += [h('1. Project Overview'), hr(),
    p('LungAI is a medical imaging deep-learning system designed to assist radiologists in '
      'detecting lung cancer from CT scan slices. It accepts a CT scan image, runs it through '
      'a fine-tuned ResNet50 convolutional neural network, returns a binary prediction '
      '(Normal vs Abnormal/Cancer), a confidence score, and a <b>Grad-CAM heatmap</b> '
      'visualising which regions drove the decision.'),
    sp(6),
    tbl([
        ['Property','Value'],
        ['Task','Binary Image Classification'],
        ['Input','CT scan slice — H x W x 3 (RGB)'],
        ['Output','p in [0,1], Label, Confidence, Grad-CAM overlay'],
        ['Classes','Abnormal (Benign+Malignant)=0  |  Normal=1'],
        ['Base Model','ResNet50 pre-trained on ImageNet'],
        ['Framework','PyTorch 2.0+  |  Flask (web)'],
        ['Dataset','IQ-OTH/NCCD Lung Cancer Dataset (Kaggle)'],
        ['Model File','best_model.pth (~98.5 MB)'],
    ], widths=[5.5*cm, 10.5*cm]),
    sp(8),
    h2p('Project File Structure'),
    c(
        'ML PROJECT/\n'
        '  app.py                <- Flask web server (inference + Grad-CAM)\n'
        '  main.py               <- CLI entry point (train/evaluate/cam/predict)\n'
        '  best_model.pth        <- Saved trained ResNet50 weights\n'
        '  requirements.txt      <- Python dependencies\n'
        '  src/\n'
        '    model.py            <- ResNet50 architecture & unfreeze logic\n'
        '    dataset.py          <- DataLoaders, augmentations, splits\n'
        '    train.py            <- Two-phase training loop\n'
        '    evaluate.py         <- Metrics & plots\n'
        '    grad_cam.py         <- Grad-CAM implementation\n'
        '  templates/index.html  <- Web UI\n'
        '  static/app.js         <- Frontend AJAX logic\n'
        '  static/style.css      <- Styling\n'
        '  results/              <- Training curves, confusion matrix, ROC curve'
    )]

# ════════════════════════════════════════════════════════════════════
# SECTION 2 — DATASET IMPLEMENTATION
# ════════════════════════════════════════════════════════════════════
story += [PageBreak(), h('2. Dataset Implementation  [src/dataset.py]'), hr(),
    h2p('2.1 Dataset Source'),
    p('The <b>IQ-OTH/NCCD Lung Cancer Dataset</b> contains CT scan slices categorised as '
      'Normal, Benign, and Malignant. Benign and Malignant folders are merged into an '
      '"Abnormal" class, reducing the problem to binary classification.'),
    sp(4),
    h2p('2.2 Data Loading — ImageFolder'),
    c(
        'full_dataset = datasets.ImageFolder(root=data_dir, transform=None)\n'
        '# ImageFolder automatically assigns labels based on folder names:\n'
        '# Alphabetical sort: Abnormal=0, Normal=1\n'
        'class_names = full_dataset.classes  # ["Abnormal", "Normal"]'
    ),
    h2p('2.3 Reproducible Train/Val/Test Split'),
    c(
        'np.random.seed(42)           # Fixes randomness for reproducibility\n'
        'np.random.shuffle(indices)\n\n'
        'test_split  = floor(0.10 * N)          # 10% test\n'
        'valid_split = floor(0.15 * N)          # 15% validation\n'
        'train_split = N - test_split - valid_split  # 75% train\n\n'
        'train_idx = indices[:train_split]\n'
        'val_idx   = indices[train_split : train_split + valid_split]\n'
        'test_idx  = indices[train_split + valid_split:]'
    ),
    h2p('2.4 SubsetWithTransform — Custom Dataset Wrapper'),
    p('PyTorch\'s built-in Subset applies the same transform to all splits. This custom class '
      'fixes that by applying split-specific transforms:'),
    c(
        'class SubsetWithTransform(Dataset):\n'
        '    def __init__(self, dataset, indices, transform=None):\n'
        '        self.dataset   = dataset\n'
        '        self.indices   = indices\n'
        '        self.transform = transform\n\n'
        '    def __getitem__(self, idx):\n'
        '        img, label = self.dataset[self.indices[idx]]\n'
        '        if self.transform:\n'
        '            img = self.transform(img)\n'
        '        return img, label\n\n'
        '    def __len__(self):\n'
        '        return len(self.indices)'
    ),
    h2p('2.5 Normalization Formula'),
    c(
        'x_normalized = (x_raw - mean) / std\n\n'
        'mean = [0.485, 0.456, 0.406]   # ImageNet RGB channel means\n'
        'std  = [0.229, 0.224, 0.225]   # ImageNet RGB channel std devs\n\n'
        '# Applied per channel after ToTensor() converts [0,255] -> [0,1]'
    ),
    h2p('2.6 Training Augmentation Pipeline'),
    tbl([
        ['Step','Transform','Parameters','Purpose'],
        ['1','Resize','244x244','Pad before random crop'],
        ['2','RandomCrop','224x224','Spatial jitter +/-10px'],
        ['3','RandomHorizontalFlip','p=0.5','Left-right symmetry'],
        ['4','RandomVerticalFlip','p=0.1','Rare orientation variance'],
        ['5','RandomRotation','+/-15 degrees','Rotation invariance'],
        ['6','RandomAffine','translate=(0.1,0.1)','Shift +/-10% of dims'],
        ['7','ColorJitter','brightness=0.3, contrast=0.3, saturation=0.1','Scanner variation simulation'],
        ['8','RandomGrayscale','p=0.1','Robustness to channel info'],
        ['9','ToTensor','—','PIL -> float tensor CHW'],
        ['10','Normalize','ImageNet mean/std','Match pretrained distribution'],
    ], widths=[1*cm, 4.5*cm, 5*cm, 5.5*cm]),
    sp(6),
    h2p('2.7 DataLoader Configuration'),
    c(
        'DataLoader(train_dataset, batch_size=32, shuffle=True,\n'
        '           num_workers=0,  # 0 on Windows (avoids multiprocessing issues)\n'
        '           pin_memory=False)\n\n'
        'DataLoader(val_dataset,   batch_size=32, shuffle=False, ...)\n'
        'DataLoader(test_dataset,  batch_size=32, shuffle=False, ...)'
    )]

# ════════════════════════════════════════════════════════════════════
# SECTION 3 — MODEL IMPLEMENTATION
# ════════════════════════════════════════════════════════════════════
story += [PageBreak(), h('3. Model Implementation  [src/model.py]'), hr(),
    h2p('3.1 ResNet50 Base Architecture'),
    p('ResNet50 is a 50-layer convolutional neural network using <b>residual (skip) connections</b> '
      'to solve the vanishing gradient problem. It was pre-trained on ImageNet (1.2M images, '
      '1000 classes), giving it powerful general visual features reusable for CT scan analysis.'),
    sp(4),
    h3p('Residual Block Core Formula:'),
    c(
        'Standard:     y = F(x, {Wi}) + x\n'
        'Downsampling: y = F(x, {Wi}) + Ws * x   (1x1 conv projection)\n\n'
        'F(x) = the residual to learn (just the difference from identity)\n'
        'x    = input (skip connection bypasses layers directly)'
    ),
    h3p('Full Architecture Dimensions:'),
    c(
        'Input:   224 x 224 x 3\n'
        'Conv1:   7x7, stride=2, 64 filters   -> 112x112x64\n'
        'MaxPool: 3x3, stride=2               -> 56x56x64\n'
        'Layer1:  3 Bottleneck blocks          -> 56x56x256\n'
        'Layer2:  4 Bottleneck blocks          -> 28x28x512\n'
        'Layer3:  6 Bottleneck blocks          -> 14x14x1024\n'
        'Layer4:  3 Bottleneck blocks          -> 7x7x2048\n'
        'AvgPool: AdaptiveAvgPool(1x1)        -> 2048-dim vector\n'
        'FC Head: [CUSTOM REPLACEMENT]        -> single logit'
    ),
    h3p('Bottleneck Block (used in all 4 layers):'),
    c(
        '# Each bottleneck = three conv layers + skip connection\n'
        'Input x: H x W x C_in\n'
        '  -> 1x1 Conv (C_in -> C_mid)  + BN + ReLU   # channel compression\n'
        '  -> 3x3 Conv (C_mid -> C_mid) + BN + ReLU   # spatial features\n'
        '  -> 1x1 Conv (C_mid -> C_out) + BN           # channel expansion\n'
        '  -> Add skip (x or Ws*x) -> ReLU\n\n'
        'Layer4: C_in=1024, C_mid=512, C_out=2048'
    ),
    h2p('3.2 Batch Normalization'),
    c(
        '           x - mu_B\n'
        'x_hat = -------------- * gamma + beta\n'
        '        sqrt(var_B + eps)\n\n'
        'mu_B  = batch mean       var_B = batch variance\n'
        'gamma, beta = learned scale + shift   eps = 1e-5'
    ),
    h2p('3.3 Custom Classification Head Implementation'),
    c(
        'num_ftrs = model.fc.in_features  # 2048 for ResNet50\n\n'
        'model.fc = nn.Sequential(\n'
        '    nn.Linear(2048, 512),   # 2048*512+512 = 1,049,088 params\n'
        '    nn.ReLU(),\n'
        '    nn.Dropout(p=0.3),      # regularization\n'
        '    nn.Linear(512, 1)       # 512+1 = 513 params -> binary logit\n'
        ')  # Total head params: ~1,049,601'
    ),
    h2p('3.4 Dropout Formula'),
    c(
        'Training:   output = 0         with prob p=0.3\n'
        '            output = x/(1-p)   with prob 0.7\n\n'
        'Inference:  output = x         (dropout disabled in model.eval())'
    ),
    h2p('3.5 Unfreeze Function'),
    c(
        'def unfreeze_model(model, num_layers=2):\n'
        '    children = list(model.children())\n'
        '    # model.children() = [conv1, bn1, relu, maxpool,\n'
        '    #                      layer1, layer2, layer3, layer4, avgpool, fc]\n'
        '    for i, child in enumerate(reversed(children)):\n'
        '        if i < num_layers:  # unfreeze last num_layers children\n'
        '            for param in child.parameters():\n'
        '                param.requires_grad = True\n\n'
        '# With num_layers=2: unfreezes layer4 + custom fc head\n'
        '# Adds ~12M trainable params in Phase 2'
    )]

# ════════════════════════════════════════════════════════════════════
# SECTION 4 — TRAINING IMPLEMENTATION
# ════════════════════════════════════════════════════════════════════
story += [PageBreak(), h('4. Training Implementation  [src/train.py  |  main.py]'), hr(),
    h2p('4.1 Two-Phase Training Strategy'),
    tbl([
        ['','Phase 1','Phase 2'],
        ['Goal','Train head on frozen backbone','Fine-tune backbone + head'],
        ['Epochs','10','Up to 20 (remaining)'],
        ['Trainable','Custom FC head (~1M params)','Layer4 + FC (~12M params)'],
        ['Learning Rate','1e-4','1e-5 (10x smaller)'],
        ['LR Scheduler','ReduceLROnPlateau','CosineAnnealingLR'],
        ['Rationale','Learn task-specific features safely','Adapt backbone to CT scans carefully'],
    ], widths=[4*cm, 6*cm, 6*cm]),
    sp(8),
    h2p('4.2 Loss Function — BCEWithLogitsLoss'),
    c(
        '# Fuses sigmoid + BCE in one numerically stable operation\n'
        'criterion = nn.BCEWithLogitsLoss()\n\n'
        'Formula:\n'
        'L(z,y) = -[y*log(sigmoid(z)) + (1-y)*log(1-sigmoid(z))]\n\n'
        'where sigmoid(z) = 1 / (1 + exp(-z))\n'
        '      z = raw logit from model\n'
        '      y = true label (0=Abnormal, 1=Normal)\n\n'
        'Batch average:\n'
        'L = (1/N) * SUM_i { L(zi, yi) }'
    ),
    h2p('4.3 Adam Optimizer'),
    c(
        'optimizer = optim.Adam(\n'
        '    filter(lambda p: p.requires_grad, model.parameters()),\n'
        '    lr=1e-4   # Phase 1\n'
        ')\n\n'
        'Adam update rule:\n'
        '  g_t  = gradient at step t\n'
        '  m_t  = 0.9*m_{t-1} + 0.1*g_t          # 1st moment\n'
        '  v_t  = 0.999*v_{t-1} + 0.001*g_t^2    # 2nd moment\n'
        '  m_hat = m_t / (1 - 0.9^t)              # bias correction\n'
        '  v_hat = v_t / (1 - 0.999^t)            # bias correction\n'
        '  theta = theta - lr * m_hat/(sqrt(v_hat)+1e-8)'
    ),
    h2p('4.4 Phase 1 Scheduler — ReduceLROnPlateau'),
    c(
        'scheduler_p1 = ReduceLROnPlateau(\n'
        '    optimizer_p1, mode="min", factor=0.3, patience=3\n'
        ')\n\n'
        'Logic:\n'
        '  if val_loss has not improved for 3 epochs:\n'
        '      lr = lr * 0.3\n\n'
        '  e.g. 1e-4 -> 3e-5 -> 9e-6 over successive plateaus'
    ),
    h2p('4.5 Phase 2 Scheduler — CosineAnnealingLR'),
    c(
        'scheduler_p2 = CosineAnnealingLR(\n'
        '    optimizer_p2, T_max=remaining_epochs, eta_min=1e-7\n'
        ')\n\n'
        'Formula:\n'
        'lr_t = eta_min + (eta_max - eta_min)/2 * (1 + cos(pi*t/T_max))\n\n'
        'eta_max = 1e-5  (Phase 2 start LR)\n'
        'eta_min = 1e-7  (floor)\n'
        't       = current epoch index within Phase 2\n\n'
        'Result: smooth decay from 1e-5 down to 1e-7'
    ),
    h2p('4.6 Training Loop Implementation'),
    c(
        'def train_one_epoch(model, loader, criterion, optimizer, device):\n'
        '    model.train()   # enables Dropout + batch BN stats\n'
        '    for images, labels in loader:\n'
        '        images = images.to(device)\n'
        '        labels = labels.float().unsqueeze(1).to(device)\n\n'
        '        optimizer.zero_grad()       # clear previous gradients\n'
        '        outputs = model(images)     # forward pass -> logit z\n'
        '        loss = criterion(outputs, labels)  # BCE loss\n\n'
        '        loss.backward()             # backprop: compute dL/dtheta\n'
        '        optimizer.step()            # Adam parameter update\n\n'
        '        # Accuracy tracking:\n'
        '        preds = torch.sigmoid(outputs) > 0.5\n'
        '        correct += (preds == labels).sum().item()'
    ),
    h2p('4.7 Validation Loop'),
    c(
        'def validate(model, loader, criterion, device):\n'
        '    model.eval()           # disables Dropout; BN uses running stats\n'
        '    with torch.no_grad():  # no gradient computation\n'
        '        for images, labels in loader:\n'
        '            outputs = model(images)\n'
        '            loss = criterion(outputs, labels)\n'
        '            preds = torch.sigmoid(outputs) > 0.5'
    ),
    h2p('4.8 Early Stopping & Model Checkpointing'),
    c(
        'best_loss  = float("inf")\n'
        'no_improve = 0\n'
        'patience   = 7\n\n'
        'for epoch in range(num_epochs):\n'
        '    val_loss, val_acc = validate(...)\n\n'
        '    if val_loss < best_loss:\n'
        '        best_loss = val_loss\n'
        '        torch.save(model.state_dict(), save_path)  # checkpoint\n'
        '        no_improve = 0\n'
        '    else:\n'
        '        no_improve += 1\n'
        '        if no_improve >= patience:\n'
        '            break  # stop training\n\n'
        'model.load_state_dict(best_model_wts)  # restore best weights'
    ),
    h2p('4.9 Backward Pass — Chain Rule'),
    c(
        '# Gradient of BCE w.r.t. logit:\n'
        'dL/dz = sigmoid(z) - y\n\n'
        '# Chain rule through head:\n'
        'dL/dW2 = dL/dz * dz/dW2         # gradients for Linear(512->1)\n'
        'dL/dh  = dL/dz * dz/dh          # through Linear(512->1)\n'
        'dL/dW1 = dL/dh * dh/dW1         # through Linear(2048->512)\n\n'
        '# In Phase 2, further propagates through Layer4 bottlenecks\n'
        '# and their BatchNorm, ReLU, Conv layers via chain rule'
    )]

# ════════════════════════════════════════════════════════════════════
# SECTION 5 — EVALUATION IMPLEMENTATION
# ════════════════════════════════════════════════════════════════════
story += [PageBreak(), h('5. Evaluation Implementation  [src/evaluate.py]'), hr(),
    h2p('5.1 Evaluation Function'),
    c(
        'def evaluate_model(model, loader, device):\n'
        '    model.eval()\n'
        '    with torch.no_grad():\n'
        '        for images, labels in loader:\n'
        '            outputs = model(images)\n'
        '            probs = torch.sigmoid(outputs).cpu().numpy()\n'
        '            preds = (probs > 0.5).astype(int)  # threshold=0.5\n'
        '    return metrics, all_labels, all_probs'
    ),
    h2p('5.2 All Metrics with Formulas'),
    tbl([
        ['Metric','Formula','Implementation'],
        ['Accuracy','(TP+TN)/(TP+TN+FP+FN)','accuracy_score(labels, preds)'],
        ['Precision','TP/(TP+FP)','precision_score(labels, preds)'],
        ['Recall','TP/(TP+FN)','recall_score(labels, preds)'],
        ['F1','2*(P*R)/(P+R)','f1_score(labels, preds)'],
        ['ROC-AUC','Area under TPR vs FPR curve','roc_auc_score(labels, probs)'],
    ], widths=[3.5*cm, 5.5*cm, 7*cm]),
    sp(6),
    h2p('5.3 ROC Curve Construction'),
    c(
        '# For each threshold theta in [0,1]:\n'
        'TPR(theta) = TP(theta) / (TP(theta) + FN(theta))  # Sensitivity\n'
        'FPR(theta) = FP(theta) / (FP(theta) + TN(theta))  # 1-Specificity\n\n'
        'AUC = integral_0^1  TPR(FPR) d(FPR)\n\n'
        'fpr, tpr, _ = roc_curve(labels, probs)  # sklearn computes all thresholds\n'
        'auc = roc_auc_score(labels, probs)'
    ),
    h2p('5.4 Confusion Matrix'),
    c(
        'cm = confusion_matrix(labels, preds)\n'
        '# Layout:\n'
        '#            Predicted Normal  Predicted Abnormal\n'
        '# Actual Normal       TN              FP\n'
        '# Actual Abnormal     FN              TP\n\n'
        'sns.heatmap(cm, annot=True, fmt="d", cmap="Blues")'
    ),
    n('Recall is the most critical metric for cancer detection — '
      'a missed cancer (FN) is life-threatening. '
      'Maximising Recall is prioritised over Precision.')]

# ════════════════════════════════════════════════════════════════════
# SECTION 6 — GRAD-CAM IMPLEMENTATION
# ════════════════════════════════════════════════════════════════════
story += [PageBreak(), h('6. Grad-CAM Implementation  [src/grad_cam.py]'), hr(),
    h2p('6.1 What is Grad-CAM?'),
    p('Gradient-weighted Class Activation Mapping (Grad-CAM) answers: '
      '<b>"Which regions of the CT scan influenced this prediction?"</b> '
      'It uses gradients flowing into the final convolutional layer to produce '
      'a coarse localisation heatmap without requiring architectural changes.'),
    sp(4),
    h2p('6.2 Hook Registration'),
    c(
        'class GradCAM:\n'
        '    def __init__(self, model, target_layer):\n'
        '        self.model       = model\n'
        '        self.target_layer = target_layer\n'
        '        self.gradients   = None\n'
        '        self.activations = None\n\n'
        '        # Forward hook: captures activations A^k\n'
        '        target_layer.register_forward_hook(self.save_activation)\n\n'
        '        # Backward hook: captures gradients dL/dA^k\n'
        '        target_layer.register_full_backward_hook(self.save_gradient)\n\n'
        '    def save_activation(self, module, input, output):\n'
        '        self.activations = output          # shape: [1, 2048, 7, 7]\n\n'
        '    def save_gradient(self, module, grad_input, grad_output):\n'
        '        self.gradients = grad_output[0]    # shape: [1, 2048, 7, 7]'
    ),
    h2p('6.3 Grad-CAM Computation — Step by Step'),
    c(
        'def __call__(self, x, class_idx=None):\n'
        '    self.model.zero_grad()\n\n'
        '    # STEP 1: Forward pass -> saves activations A^k via hook\n'
        '    output = self.model(x)\n\n'
        '    # STEP 2: Backward pass -> saves gradients dL/dA^k via hook\n'
        '    score = output   # single logit for binary classification\n'
        '    score.backward(retain_graph=True)\n\n'
        '    # STEP 3: Global Average Pool the gradients\n'
        '    # alpha^k = (1/Z) * SUM_{i,j} dL/dA^k_{ij}   Z=7*7=49\n'
        '    gradients       = self.gradients                 # [1,2048,7,7]\n'
        '    pooled_gradients = torch.mean(gradients, dim=[0,2,3])  # [2048]\n\n'
        '    # STEP 4: Weight each activation map by its importance\n'
        '    activations = self.activations                   # [1,2048,7,7]\n'
        '    for i in range(activations.shape[1]):\n'
        '        activations[:,i,:,:] *= pooled_gradients[i]\n\n'
        '    # STEP 5: Average over channels + ReLU\n'
        '    # L_GradCAM = ReLU(SUM_k alpha^k * A^k)\n'
        '    heatmap = torch.mean(activations, dim=1).squeeze()  # [7,7]\n'
        '    heatmap = np.maximum(heatmap.cpu().detach().numpy(), 0)\n\n'
        '    # STEP 6: Normalize to [0,1]\n'
        '    if np.max(heatmap) != 0:\n'
        '        heatmap /= np.max(heatmap)\n\n'
        '    return heatmap   # float32 [7,7]'
    ),
    h2p('6.4 Overlay on Image'),
    c(
        'def show_cam_on_image(img, mask, alpha=0.5):\n'
        '    # Upscale 7x7 -> 224x224\n'
        '    mask = cv2.resize(mask, (224, 224))\n\n'
        '    # Apply JET colormap: blue=low, red/yellow=high influence\n'
        '    heatmap = cv2.applyColorMap(np.uint8(255*mask), cv2.COLORMAP_JET)\n'
        '    heatmap = np.float32(heatmap)/255\n'
        '    heatmap = heatmap[...,::-1]   # BGR -> RGB\n\n'
        '    # Blend: cam = alpha*heatmap + (1-alpha)*original\n'
        '    cam = heatmap * alpha + img * (1 - alpha)\n'
        '    cam = cam / np.max(cam)       # normalize to [0,1]\n'
        '    return np.uint8(255 * cam)'
    )]

# ════════════════════════════════════════════════════════════════════
# SECTION 7 — WEB APPLICATION
# ════════════════════════════════════════════════════════════════════
story += [PageBreak(), h('7. Web Application  [app.py]'), hr(),
    h2p('7.1 Startup Sequence'),
    c(
        '# 1. Device selection\n'
        'device = torch.device("cuda" if torch.cuda.is_available() else "cpu")\n\n'
        '# 2. Load trained model (done ONCE at startup)\n'
        'model = get_model(num_classes=1, pretrained=False)\n'
        'model.load_state_dict(torch.load("best_model.pth", map_location=device))\n'
        'model = model.to(device)\n'
        'model.eval()    # disables Dropout; BN uses running statistics\n\n'
        '# 3. Register Grad-CAM hooks ONCE (persist across requests)\n'
        'target_layer   = model.layer4[-1]\n'
        'grad_cam_engine = GradCAM(model, target_layer)\n\n'
        '# 4. Thread lock (backward() is not thread-safe)\n'
        'inference_lock = threading.Lock()'
    ),
    h2p('7.2 Image Transform (identical to training val/test)'),
    c(
        'transform = transforms.Compose([\n'
        '    transforms.Resize((224, 224)),\n'
        '    transforms.ToTensor(),\n'
        '    transforms.Normalize(\n'
        '        mean=[0.485, 0.456, 0.406],\n'
        '        std=[0.229, 0.224, 0.225]\n'
        '    )\n'
        '])'
    ),
    h2p('7.3 /predict Endpoint — Full Flow'),
    c(
        '@app.route("/predict", methods=["POST"])\n'
        'def predict():\n'
        '    # 1. Validate: file present, extension allowed, max 16MB\n'
        '    # Allowed: .png .jpg .jpeg .bmp .tiff .tif .webp\n\n'
        '    # 2. Open image\n'
        '    pil_img = Image.open(io.BytesIO(file.read())).convert("RGB")\n\n'
        '    # 3. Prepare tensors\n'
        '    img_tensor  = transform(pil_img).unsqueeze(0).to(device)\n'
        '    img_display = np.float32(pil_img.resize((224,224))) / 255.0\n\n'
        '    # 4. Inference (locked for thread safety)\n'
        '    with inference_lock:\n'
        '        mask = grad_cam_engine(img_tensor)  # forward+backward\n'
        '        with torch.no_grad():\n'
        '            raw_output = model(img_tensor)  # clean 2nd forward\n'
        '            prob = torch.sigmoid(raw_output).item()\n\n'
        '    # 5. Post-process: resize mask 7x7 -> 224x224, blend\n'
        '    mask    = cv2.resize(mask, (224, 224))\n'
        '    cam_arr = overlay_cam_on_image(img_display, mask)\n\n'
        '    # 6. Encode as base64 PNG for JSON response\n'
        '    cam_b64  = ndarray_to_b64_png(cam_arr)\n'
        '    orig_b64 = ndarray_to_b64_png(np.uint8(img_display*255))\n\n'
        '    # 7. Label logic (Abnormal=0, Normal=1 alphabetically)\n'
        '    prediction = "Normal" if prob > 0.5 else "Abnormal / Cancer"\n'
        '    confidence = prob if prob > 0.5 else 1 - prob\n\n'
        '    return jsonify({\n'
        '        "prediction": prediction,\n'
        '        "confidence": round(confidence, 4),\n'
        '        "raw_score":  round(prob, 4),\n'
        '        "cam_image":  cam_b64,\n'
        '        "orig_image": orig_b64\n'
        '    })'
    ),
    n('Two forward passes are used: one with gradients (for Grad-CAM), '
      'one with torch.no_grad() (for clean probability). '
      'This ensures the probability score is unaffected by gradient tracking.')]

# ════════════════════════════════════════════════════════════════════
# SECTION 8 — CLI MODES
# ════════════════════════════════════════════════════════════════════
story += [PageBreak(), h('8. CLI Entry Point  [main.py]'), hr(),
    tbl([
        ['Mode','Command','What it does'],
        ['train','python main.py --mode train --data_dir <path> --epochs 30',
         'Two-phase fine-tuning with early stopping. Saves best_model.pth'],
        ['evaluate','python main.py --mode evaluate --data_dir <path>',
         'Loads model, runs test set, prints all metrics, saves ROC + confusion matrix plots'],
        ['predict','python main.py --mode predict --img_path <path>',
         'Single image inference. Prints label, confidence, raw score'],
        ['cam','python main.py --mode cam --img_path <path>',
         'Generates Grad-CAM heatmap, saves to grad_cam_result.png'],
        ['web','python app.py',
         'Starts Flask server on port 5000 for interactive web predictions'],
    ], widths=[2.5*cm, 7*cm, 6.5*cm]),
    sp(8),
    h2p('Key CLI Arguments'),
    tbl([
        ['Argument','Default','Description'],
        ['--epochs','30','Total training epochs (Phase1=min(10,epochs), Phase2=remainder)'],
        ['--batch_size','32','Images per batch'],
        ['--lr','1e-4','Phase 1 learning rate (Phase 2 = lr*0.1)'],
        ['--patience','7','Early stopping patience (epochs without val loss improvement)'],
        ['--unfreeze','2','Number of layer groups to unfreeze in Phase 2'],
        ['--model_path','best_model.pth','Path to save/load trained weights'],
    ], widths=[3.5*cm, 3*cm, 9.5*cm])]

# ════════════════════════════════════════════════════════════════════
# SECTION 9 — COMPLETE DATA FLOW
# ════════════════════════════════════════════════════════════════════
story += [PageBreak(), h('9. Complete End-to-End Data Flow'), hr(),
    c(
        'RAW CT SCAN (JPEG/PNG/BMP)\n'
        '        |\n'
        '        v\n'
        'PIL.Image.open() -> convert("RGB")  [H x W x 3, uint8 0-255]\n'
        '        |\n'
        '        v  [TRAIN ONLY]\n'
        'Resize(244x244) -> RandomCrop(224x224) -> Flip -> Rotate ->\n'
        'Affine -> ColorJitter -> RandomGrayscale\n'
        '        |\n'
        '        v\n'
        'ToTensor(): [0,255] -> [0,1], HWC -> CHW  [3 x 224 x 224, float32]\n'
        '        |\n'
        '        v\n'
        'Normalize(mean=[.485,.456,.406], std=[.229,.224,.225])\n'
        '        |\n'
        '        v\n'
        'Stack into batch  [B x 3 x 224 x 224]\n'
        '        |\n'
        '        v\n'
        'ResNet50 Backbone (frozen Phase1 / partially unfrozen Phase2):\n'
        '  Conv1 -> BN -> ReLU -> MaxPool\n'
        '  -> Layer1 (3 bottlenecks) [56x56x256]\n'
        '  -> Layer2 (4 bottlenecks) [28x28x512]\n'
        '  -> Layer3 (6 bottlenecks) [14x14x1024]\n'
        '  -> Layer4 (3 bottlenecks) [7x7x2048]   <- Grad-CAM target\n'
        '  -> AdaptiveAvgPool        [B x 2048]\n'
        '        |\n'
        '        v\n'
        'Custom FC Head:\n'
        '  Linear(2048->512) -> ReLU -> Dropout(0.3) -> Linear(512->1)\n'
        '  -> [B x 1] raw logit z\n'
        '        |\n'
        '        v\n'
        'BCEWithLogitsLoss(z, y_true) -> scalar L\n'
        '        |\n'
        '        v\n'
        'loss.backward() -> compute dL/dtheta for all unfrozen params\n'
        '        |\n'
        '        v\n'
        'Adam.step() -> update theta using m_t, v_t, bias-corrected LR\n'
        '        |\n'
        '        v  [INFERENCE]\n'
        'p = sigmoid(z) = 1 / (1 + exp(-z))  -> p in [0,1]\n'
        '  p > 0.5  -> "Normal",           confidence = p\n'
        '  p <= 0.5 -> "Abnormal/Cancer",  confidence = 1-p\n'
        '        |\n'
        '        v\n'
        'Grad-CAM: alpha^k -> weighted activations -> heatmap [7x7]\n'
        '  -> resize to [224x224] -> JET colormap -> blend on image\n'
        '  -> base64 PNG returned in JSON response'
    )]

# ════════════════════════════════════════════════════════════════════
# SECTION 10 — HYPERPARAMETERS SUMMARY
# ════════════════════════════════════════════════════════════════════
story += [PageBreak(), h('10. Hyperparameters & Configuration Summary'), hr(),
    tbl([
        ['Parameter','Phase 1','Phase 2'],
        ['Epochs','10','Up to 20 (remaining)'],
        ['Learning Rate','1e-4','1e-5'],
        ['Optimizer','Adam (beta1=0.9, beta2=0.999, eps=1e-8)','Adam'],
        ['LR Scheduler','ReduceLROnPlateau (factor=0.3, patience=3)','CosineAnnealingLR (T_max=remaining, eta_min=1e-7)'],
        ['Early Stopping','patience=7','patience=7'],
        ['Batch Size','32','32'],
        ['Loss Function','BCEWithLogitsLoss','BCEWithLogitsLoss'],
        ['Dropout','0.3','0.3'],
        ['Input Size','224 x 224','224 x 224'],
        ['Trainable Params','~1.05M (head only)','~12M (layer4 + head)'],
        ['Decision Threshold','0.5','0.5'],
        ['Grad-CAM Layer','model.layer4[-1]','model.layer4[-1]'],
        ['Normalization','ImageNet mean/std','ImageNet mean/std'],
        ['Data Split','75% train / 15% val / 10% test (seed=42)','—'],
        ['Weight Init','ImageNet pretrained','From Phase 1 checkpoint'],
    ], widths=[5*cm, 5.5*cm, 5.5*cm]),
    sp(20), hr(),
    Paragraph('LungAI — Implementation Details  |  2026',
        ParagraphStyle('F', parent=styles['Normal'],
            fontSize=8, textColor=colors.HexColor('#888'), alignment=TA_CENTER))]

doc.build(story)
print("Implementation PDF saved.")
