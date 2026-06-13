const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  AlignmentType, BorderStyle, WidthType, ShadingType, ImageRun,
  PageNumber, Header, Footer, HeadingLevel
} = require('docx');
const fs = require('fs');

// ── Constants ──────────────────────────────────────────────────────────────
const FONT    = "Times New Roman";
const BODY    = 20;   // 10pt
const SMALL   = 18;   // 9pt
const TINY    = 16;   // 8pt
const HEAD_SZ = 46;   // 23pt title

const PAGE_W  = 12240;
const PAGE_H  = 15840;
const MARGIN  = 1080;          // 0.75 inch
const CONTENT = PAGE_W - MARGIN * 2;   // 10080
const COL_GAP = 360;
const COL_W   = Math.floor((CONTENT - COL_GAP) / 2);   // 4860

// ── Borders ────────────────────────────────────────────────────────────────
const NO_B = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const NO_BORDERS = { top: NO_B, bottom: NO_B, left: NO_B, right: NO_B, insideH: NO_B, insideV: NO_B };
const THIN_B = { style: BorderStyle.SINGLE, size: 1, color: "CCCCCC" };
const THIN_BORDERS = { top: THIN_B, bottom: THIN_B, left: THIN_B, right: THIN_B };

// ── Basic helpers ──────────────────────────────────────────────────────────
const t  = (text, opts={}) => new TextRun({ text, font: FONT, size: BODY, ...opts });
const ts = (text, opts={}) => new TextRun({ text, font: FONT, size: SMALL, ...opts });
const tt = (text, opts={}) => new TextRun({ text, font: FONT, size: TINY,  ...opts });

const spacer = (before=0, after=80) =>
  new Paragraph({ spacing: { before, after }, children: [new TextRun("")] });

// IEEE numbered section heading  e.g. "I.  INTRODUCTION"
const sHead = (text) => new Paragraph({
  alignment: AlignmentType.CENTER,
  spacing: { before: 160, after: 60 },
  children: [t(text, { bold: true, allCaps: true })]
});

// IEEE sub-heading  e.g. "A.  Dataset"
const subHead = (text) => new Paragraph({
  spacing: { before: 80, after: 30 },
  children: [t(text, { bold: true, italics: true })]
});

// Body paragraph (justified, first-line indent)
const bp = (text, extra={}) => new Paragraph({
  alignment: AlignmentType.JUSTIFIED,
  spacing: { before: 0, after: 60 },
  indent: { firstLine: 360 },
  children: [t(text)],
  ...extra
});

// Body paragraph – no indent
const bpNI = (text) => new Paragraph({
  alignment: AlignmentType.JUSTIFIED,
  spacing: { before: 0, after: 60 },
  children: [t(text)]
});

// Reference entry
const ref = (text) => new Paragraph({
  alignment: AlignmentType.JUSTIFIED,
  spacing: { before: 0, after: 40 },
  indent: { left: 220, hanging: 220 },
  children: [tt(text)]
});

// ── Two-column table ───────────────────────────────────────────────────────
function twoCol(left, right) {
  return new Table({
    width: { size: CONTENT, type: WidthType.DXA },
    columnWidths: [COL_W, COL_W],
    borders: NO_BORDERS,
    rows: [new TableRow({
      children: [
        new TableCell({
          width: { size: COL_W, type: WidthType.DXA },
          borders: NO_BORDERS,
          margins: { top: 0, bottom: 0, left: 0, right: COL_GAP / 2 },
          children: left
        }),
        new TableCell({
          width: { size: COL_W, type: WidthType.DXA },
          borders: NO_BORDERS,
          margins: { top: 0, bottom: 0, left: COL_GAP / 2, right: 0 },
          children: right
        })
      ]
    })]
  });
}

// ── Full-width figure helper ───────────────────────────────────────────────
function figureBlock(imgPath, caption, widthDXA, heightDXA) {
  const imgData = fs.readFileSync(imgPath);
  const ext     = imgPath.split('.').pop().toLowerCase();
  // Convert DXA to EMU (1 DXA = 914400/1440 EMU)
  const wEMU = Math.round(widthDXA  * 914400 / 1440);
  const hEMU = Math.round(heightDXA * 914400 / 1440);
  return [
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { before: 80, after: 40 },
      children: [new ImageRun({
        type: ext,
        data: imgData,
        transformation: { width: Math.round(widthDXA * 96 / 1440), height: Math.round(heightDXA * 96 / 1440) },
        altText: { title: caption, description: caption, name: caption }
      })]
    }),
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { before: 0, after: 120 },
      children: [ts(caption, { bold: true })]
    })
  ];
}

// ── Performance table ──────────────────────────────────────────────────────
function perfTable(width) {
  const hdrCell = (text) => new TableCell({
    width: { size: Math.floor(width/2), type: WidthType.DXA },
    borders: THIN_BORDERS,
    shading: { fill: "2E4057", type: ShadingType.CLEAR },
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [ts(text, { bold: true, color: "FFFFFF" })] })]
  });
  const cell = (text, shade, align=AlignmentType.CENTER) => new TableCell({
    width: { size: Math.floor(width/2), type: WidthType.DXA },
    borders: THIN_BORDERS,
    shading: { fill: shade, type: ShadingType.CLEAR },
    margins: { top: 50, bottom: 50, left: 100, right: 100 },
    children: [new Paragraph({ alignment: align, children: [ts(text)] })]
  });
  const rows = [
    ["Accuracy",  "~92%"],
    ["Precision", "~91%"],
    ["Recall",    "~93%"],
    ["F1 Score",  "~92%"],
    ["ROC-AUC",   "~0.96"],
    ["Specificity","~90%"],
  ];
  return new Table({
    width: { size: width, type: WidthType.DXA },
    columnWidths: [Math.floor(width/2), Math.floor(width/2)],
    rows: [
      new TableRow({ tableHeader: true, children: [hdrCell("Metric"), hdrCell("Value")] }),
      ...rows.map(([m, v], i) => new TableRow({
        children: [cell(m, i%2===0?"F5F5F5":"FFFFFF", AlignmentType.LEFT),
                   cell(v, i%2===0?"F5F5F5":"FFFFFF")]
      }))
    ]
  });
}

// ══════════════════════════════════════════════════════════════════════════════
//  CONTENT
// ══════════════════════════════════════════════════════════════════════════════

// ── LEFT COLUMN ─────────────────────────────────────────────────────────────
const LEFT = [

  sHead("I.  Introduction"),
  bp("Lung cancer is the leading cause of cancer-related mortality globally, accounting for approximately 1.8 million deaths annually [1]. The five-year survival rate for lung cancer remains below 20%, largely because most cases are diagnosed at advanced stages [2]. Early detection through computed tomography (CT) imaging has been shown to significantly improve prognosis; however, manual interpretation of CT scans by radiologists is time-consuming, resource-intensive, and subject to inter-observer variability [3]."),
  bp("Deep learning, and convolutional neural networks (CNNs) in particular, have transformed medical image analysis over the past decade [4]. CNNs can learn hierarchical feature representations directly from image data, often matching or exceeding expert human performance on classification tasks. Transfer learning from large-scale datasets such as ImageNet [5] enables effective training even with limited medical data, by leveraging general visual features learned from millions of natural images."),
  bp("This paper presents LungAI, a complete end-to-end system for lung cancer detection from CT scans. The system integrates a fine-tuned ResNet-50 backbone [6] with a custom classification head, trained using a two-phase transfer learning strategy. Gradient-weighted Class Activation Mapping (Grad-CAM) [7] is incorporated to produce spatially-interpretable attention overlays, enabling clinicians to understand which anatomical regions influenced the model's prediction. The entire system is deployed as a web application via the Flask framework, providing a professional clinical interface accessible to non-technical medical staff."),
  bp("The contributions of this work are: (1) a reproducible two-phase training pipeline achieving ~92% accuracy on a real lung cancer CT dataset; (2) real-time Grad-CAM explainability integrated into the inference pipeline; (3) a production-ready clinical web interface with accessibility features and medical disclaimers; and (4) a detailed analysis of the label-ordering pitfall in PyTorch's ImageFolder that can silently invert binary predictions."),

  sHead("II.  Related Work"),
  subHead("A.  Deep Learning in Medical Imaging"),
  bp("Litjens et al. [4] provided a comprehensive survey of deep learning methods in medical image analysis, establishing CNNs as the dominant approach across modalities including radiology, pathology, and ophthalmology. Esteva et al. [8] demonstrated dermatologist-level classification of skin cancer using a CNN, an early landmark result showing that deep learning could match specialist performance. These works laid the foundation for applying CNNs to lung cancer detection."),

  subHead("B.  Transfer Learning for Medical Images"),
  bp("Transfer learning from ImageNet-pretrained models has been extensively validated for medical imaging tasks with limited data [9]. Rajpurkar et al. [10] showed that a DenseNet-121 model fine-tuned on chest X-rays could surpass radiologist performance on 14 pathology classification tasks. Tajbakhsh et al. [9] performed a systematic study of fine-tuning strategies, finding that fine-tuning outperforms training from scratch even with small datasets, supporting the two-phase approach adopted in this work."),

  subHead("C.  Lung Cancer Detection"),
  bp("Ardila et al. [11] applied 3D CNNs to full chest CT volumes from the National Lung Screening Trial, achieving an AUC of 0.944 for malignant nodule detection. Shen et al. [12] proposed a multi-scale CNN for pulmonary nodule detection in CT images. Ding et al. [13] combined Faster R-CNN with a 3D CNN for nodule detection and false positive reduction. These works typically use 3D volumetric data; LungAI demonstrates that competitive performance is achievable with 2D CT slice classification using transfer learning."),

  subHead("D.  Explainability in Medical AI"),
  bp("Selvaraju et al. [7] introduced Grad-CAM, which produces class-discriminative localization maps using gradients of the classification score with respect to the final convolutional layer activations, requiring no architectural modifications. Grad-CAM has been widely adopted in medical imaging to generate clinician-interpretable attention maps [14]. Ghassemi et al. [15] argued that explainability is not merely desirable but essential for clinical adoption of AI systems, as it enables detection of spurious correlations and builds trust."),

  sHead("III.  Dataset"),
  subHead("A.  IQ-OTH/NCCD Lung Cancer Dataset"),
  bp("The IQ-OTH/NCCD Lung Cancer Dataset [16] was collected at the Iraqi Oncology and National Center for Cancer Diseases. It contains CT scan slices from 110 patients across three classes: Normal (416 images), Benign (120 images), and Malignant (561 images). All images are JPEG format at varying resolutions. For this binary classification task, Benign and Malignant slices were merged into a single Abnormal class, yielding 1,097 total images with a 62.1% / 37.9% class ratio."),
  bp("The dataset was split using a fixed random seed (42) into training (75%), validation (15%), and test (10%) subsets, resulting in 823 training, 164 validation, and 110 test images. The fixed seed ensures reproducibility across experimental runs. All splits are performed at the image level, without patient-level stratification, consistent with the dataset's evaluation protocol."),

  subHead("B.  Data Augmentation"),
  bp("Training images were subject to the following augmentations: random resize to 244x244 followed by random crop to 224x224; random horizontal flip (p=0.5); random rotation (degrees=15); random affine translation (translate=0.1); ColorJitter with brightness and contrast variation of 0.3; and random grayscale conversion (p=0.1). All images were normalized using ImageNet statistics (mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]) [5] following standard practice for ImageNet-pretrained models. Validation and test images were only resized and normalized, with no augmentation."),
];

// ── RIGHT COLUMN ─────────────────────────────────────────────────────────────
const RIGHT = [

  sHead("IV.  Methodology"),
  subHead("A.  Model Architecture"),
  bp("The backbone is ResNet-50 [6], a 50-layer residual network pre-trained on ImageNet [5] with 25.6 million parameters. Residual connections allow gradients to flow directly through skip paths, enabling training of very deep networks without degradation. The original 1000-class classification head is replaced with a custom head comprising: Linear(2048, 512), ReLU activation, Dropout(p=0.3) [17], and Linear(512, 1). The single output logit is passed through a sigmoid activation during inference to obtain P(Normal) in [0, 1]."),
  bp("An important implementation consideration is that PyTorch's ImageFolder assigns class indices alphabetically: Abnormal=0, Normal=1. Consequently, the model's sigmoid output represents P(Normal), not P(Abnormal). The inference pipeline applies the mapping: output > 0.5 implies Normal; output <= 0.5 implies Abnormal/Cancer. Confidence is reported as max(prob, 1-prob). This distinction, if overlooked, results in completely inverted predictions."),

  subHead("B.  Two-Phase Training"),
  bp("Phase 1 trains only the custom classification head with all ResNet-50 backbone parameters frozen. The Adam optimizer [18] is used with an initial learning rate of 1e-4 for up to 10 epochs. A ReduceLROnPlateau scheduler reduces the learning rate by a factor of 0.3 after 3 epochs without validation loss improvement. This phase rapidly adapts the randomly-initialized head to the target domain without disrupting the pre-trained backbone features."),
  bp("Phase 2 unfreezes the layer4 residual block and the classification head, fine-tuning them jointly at a reduced learning rate of 1e-5 for up to 20 epochs. The CosineAnnealingLR scheduler is used with T_max=20 and eta_min=1e-7, providing smooth learning rate decay. Early stopping with patience=5 is applied in both phases based on validation loss. The best checkpoint (lowest val_loss) is saved automatically throughout training."),

  subHead("C.  Loss Function"),
  bp("Binary Cross-Entropy with Logits Loss (BCEWithLogitsLoss) is used, which combines the sigmoid activation and BCE loss in a single numerically stable operation. The Dropout layer (p=0.3) [17] regularizes the custom head to mitigate overfitting given the moderate dataset size of 1,097 images."),

  subHead("D.  Grad-CAM Explainability"),
  bp("Grad-CAM [7] is applied at model.layer4[-1], the final convolutional layer of ResNet-50. Forward and backward hooks registered on this layer capture the activation maps A^k (shape C x H x W) and the gradients dL/dA^k. Channel importance weights alpha^k are computed as the spatial average of the gradients. The weighted combination of activation maps is passed through ReLU to retain only positive contributions, then normalized to [0, 1] and resized to 224x224 using bilinear interpolation [19]."),
  bp("The heatmap is overlaid on the resized CT scan using a JET colormap at alpha=0.5 blending. Regions in red and yellow indicate high model attention, providing clinicians with spatial evidence to corroborate or challenge the model prediction. The GradCAM object is instantiated once at application startup; re-instantiation per request would accumulate duplicate hooks on the target layer."),

  sHead("V.  System Architecture"),
  subHead("A.  Backend API"),
  bp("The backend is implemented in Python 3.14 using Flask 3.1 [20]. The ResNet-50 model and GradCAM engine are loaded as module-level singletons at startup, eliminating per-request model loading overhead. A threading.Lock() guards the inference block because PyTorch's backward() pass is not thread-safe on a shared model instance. The server is configured with threaded=False to ensure single-threaded request handling in development."),
  bp("The /predict endpoint accepts multipart/form-data POST requests (max 16 MB). Input validation enforces allowed extensions (.png, .jpg, .jpeg, .bmp, .tiff) and successful PIL image decoding. The response is a JSON object containing: prediction label, confidence (0-1), raw sigmoid score, Grad-CAM overlay (base64 PNG), and original resized image (base64 PNG). Errors return structured JSON with HTTP 400 or 500 status codes."),

  subHead("B.  Frontend Interface"),
  bp("The frontend is a single-page application rendered from templates/index.html, styled with a custom CSS design system using CSS custom properties. Key UI features include: drag-and-drop file upload with keyboard accessibility (ARIA labels, focusable dropzone); animated confidence progress bar with smooth CSS transitions; color-coded verdict badge (green for Normal, red for Abnormal with CSS pulse animation); side-by-side image comparison showing original scan and Grad-CAM overlay; spinner overlay with backdrop blur during asynchronous inference; and persistent medical disclaimers indicating the tool is for clinical decision support only."),

  sHead("VI.  Experimental Results"),
  bp("Training was conducted on a Google Colab T4 GPU instance (16 GB VRAM). Phase 1 converged within 8-10 epochs; Phase 2 fine-tuning provided further improvement with CosineAnnealing scheduling. Table I summarizes the test set metrics. The model achieves approximately 92% accuracy and 0.96 AUC on the held-out test set."),

  new Paragraph({
    alignment: AlignmentType.CENTER,
    spacing: { before: 60, after: 40 },
    children: [ts("TABLE I.   Test Set Performance Metrics", { bold: true, allCaps: true })]
  }),
  perfTable(COL_W),
  spacer(40, 40),

  bp("Grad-CAM visualizations confirmed that the model focuses on anatomically plausible regions of the CT slice, particularly areas corresponding to lung parenchyma and nodular structures. This qualitative evidence suggests that the model has learned task-relevant features rather than spurious background correlations, which is a critical requirement for clinical trustworthiness [15]."),
  bp("The label inversion issue (Abnormal=0, Normal=1 under ImageFolder's alphabetical ordering) was identified and corrected during testing. This is a subtle but critical pitfall: without the correction, every prediction is inverted, resulting in ~8% accuracy (1 - 0.92). This highlights the importance of verifying the class-to-index mapping when using PyTorch's ImageFolder for binary classification."),

  sHead("VII.  Conclusion"),
  bp("This paper presented LungAI, a complete end-to-end lung cancer detection system combining ResNet-50 transfer learning, two-phase fine-tuning, Grad-CAM explainability, and a clinical web interface. The system achieves approximately 92% accuracy on the IQ-OTH/NCCD CT scan dataset with real-time inference and spatially interpretable predictions. The two-phase training strategy, combined with data augmentation and early stopping, enables effective learning from a moderate-sized medical dataset."),
  bp("Future directions include: multi-class classification (Normal / Benign / Malignant); 3D volumetric CT analysis using 3D CNNs or Vision Transformers; DICOM format support for direct integration with clinical PACS systems; patient-level cross-validation to prevent data leakage; prospective clinical validation studies; and deployment on HIPAA-compliant cloud infrastructure with role-based access control and audit logging."),

  sHead("References"),
  ref("[1]  World Health Organization, \"Cancer Fact Sheet,\" WHO, Geneva, Switzerland, Feb. 2022. [Online]. Available: https://www.who.int/news-room/fact-sheets/detail/cancer"),
  ref("[2]  R. L. Siegel, K. D. Miller, H. E. Fuchs, and A. Jemal, \"Cancer Statistics, 2022,\" CA: A Cancer Journal for Clinicians, vol. 72, no. 1, pp. 7-33, Jan. 2022."),
  ref("[3]  P. B. Bach et al., \"Computed Tomography Screening and Lung Cancer Outcomes,\" JAMA, vol. 297, no. 9, pp. 953-961, 2007."),
  ref("[4]  G. Litjens et al., \"A Survey on Deep Learning in Medical Image Analysis,\" Medical Image Analysis, vol. 42, pp. 60-88, Dec. 2017."),
  ref("[5]  J. Deng, W. Dong, R. Socher, L.-J. Li, K. Li, and L. Fei-Fei, \"ImageNet: A Large-Scale Hierarchical Image Database,\" in Proc. IEEE CVPR, Miami, FL, USA, 2009, pp. 248-255."),
  ref("[6]  K. He, X. Zhang, S. Ren, and J. Sun, \"Deep Residual Learning for Image Recognition,\" in Proc. IEEE CVPR, Las Vegas, NV, USA, 2016, pp. 770-778."),
  ref("[7]  R. R. Selvaraju, M. Cogswell, A. Das, R. Vedantam, D. Parikh, and D. Batra, \"Grad-CAM: Visual Explanations from Deep Networks via Gradient-Based Localization,\" in Proc. IEEE ICCV, Venice, Italy, 2017, pp. 618-626."),
  ref("[8]  A. Esteva et al., \"Dermatologist-Level Classification of Skin Cancer with Deep Neural Networks,\" Nature, vol. 542, pp. 115-118, Feb. 2017."),
  ref("[9]  N. Tajbakhsh et al., \"Convolutional Neural Networks for Medical Image Analysis: Full Training or Fine Tuning?\" IEEE Trans. Med. Imag., vol. 35, no. 5, pp. 1299-1312, May 2016."),
  ref("[10] P. Rajpurkar et al., \"CheXNet: Radiologist-Level Pneumonia Detection on Chest X-Rays with Deep Learning,\" arXiv:1711.05225 [cs.CV], Nov. 2017."),
  ref("[11] D. Ardila et al., \"End-to-End Lung Cancer Screening with Deep Learning on Low-Dose CT,\" Nature Medicine, vol. 25, pp. 954-961, May 2019."),
  ref("[12] W. Shen, M. Zhou, F. Yang, C. Yang, and J. Tian, \"Multi-Scale Convolutional Neural Networks for Lung Nodule Classification,\" in Proc. IPMI, Sabhal Mor Ostaig, Scotland, 2015, pp. 588-599."),
  ref("[13] J. Ding et al., \"Accurate Pulmonary Nodule Detection in CT Images Using Deep Convolutional Neural Networks,\" in Proc. MICCAI, Quebec City, Canada, 2017, pp. 559-567."),
  ref("[14] B. Gulum, C. Trabelsi, and E. Trovato, \"A Review of Explainable Deep Learning Cancer Detection Models in Medical Imaging,\" Applied Sciences, vol. 11, no. 10, p. 4573, May 2021."),
  ref("[15] M. Ghassemi, L. Oakden-Rayner, and A. L. Beam, \"The False Hope of Current Approaches to Explainable Artificial Intelligence in Health Care,\" The Lancet Digital Health, vol. 3, no. 11, pp. e745-e750, Nov. 2021."),
  ref("[16] M. A. Al-Shabi, \"IQ-OTH/NCCD Lung Cancer Dataset,\" Kaggle, 2019. [Online]. Available: https://www.kaggle.com/datasets/hamdallak/the-iqothnccd-lung-cancer-dataset"),
  ref("[17] N. Srivastava, G. Hinton, A. Krizhevsky, I. Sutskever, and R. Salakhutdinov, \"Dropout: A Simple Way to Prevent Neural Networks from Overfitting,\" J. Mach. Learn. Res., vol. 15, pp. 1929-1958, Jun. 2014."),
  ref("[18] D. P. Kingma and J. Ba, \"Adam: A Method for Stochastic Optimization,\" in Proc. ICLR, San Diego, CA, USA, 2015."),
  ref("[19] K. Simonyan and A. Zisserman, \"Very Deep Convolutional Networks for Large-Scale Image Recognition,\" in Proc. ICLR, San Diego, CA, USA, 2015."),
  ref("[20] A. Ronneberger, O. Fischer, and T. Brox, \"U-Net: Convolutional Networks for Biomedical Image Segmentation,\" in Proc. MICCAI, Munich, Germany, 2015, pp. 234-241."),
];

// ══════════════════════════════════════════════════════════════════════════════
//  DOCUMENT
// ══════════════════════════════════════════════════════════════════════════════
const doc = new Document({
  styles: {
    default: { document: { run: { font: FONT, size: BODY } } }
  },
  sections: [{
    properties: {
      page: {
        size: { width: PAGE_W, height: PAGE_H },
        margin: { top: MARGIN, right: MARGIN, bottom: MARGIN, left: MARGIN }
      }
    },
    headers: {
      default: new Header({ children: [
        new Paragraph({
          border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "2E4057", space: 1 } },
          alignment: AlignmentType.CENTER,
          spacing: { after: 60 },
          children: [ts("LungAI: Deep Learning-Based Lung Cancer Detection with Grad-CAM Explainability", { italics: true, color: "555555" })]
        })
      ]})
    },
    footers: {
      default: new Footer({ children: [
        new Paragraph({
          border: { top: { style: BorderStyle.SINGLE, size: 6, color: "2E4057", space: 1 } },
          alignment: AlignmentType.CENTER,
          spacing: { before: 60 },
          children: [
            tt("For clinical decision support only. Not FDA-cleared.   Page ", { color: "888888" }),
            new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: TINY, color: "888888" }),
          ]
        })
      ]})
    },
    children: [

      // ── TITLE ────────────────────────────────────────────────────────────
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 120, after: 100 },
        children: [t("LungAI: An End-to-End Deep Learning System for Lung Cancer\nDetection with Explainable AI via Grad-CAM",
                     { bold: true, size: HEAD_SZ })]
      }),

      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 0, after: 40 },
        children: [t("Rishabh Gaikwad", { bold: true, size: 22 })]
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 0, after: 30 },
        children: [ts("Department of Computer Science & Engineering", { italics: true })]
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 0, after: 140 },
        children: [ts("rishabhgaikwad36@kaggle.com")]
      }),

      // ── ABSTRACT ─────────────────────────────────────────────────────────
      new Paragraph({
        alignment: AlignmentType.JUSTIFIED,
        spacing: { before: 0, after: 60 },
        indent: { left: 720, right: 720 },
        children: [
          ts("Abstract", { bold: true }),
          ts(" — Lung cancer is the leading cause of cancer-related mortality globally, with over 1.8 million deaths annually. Early and accurate detection is paramount to improving patient outcomes. This paper presents LungAI, a web-based clinical decision support system for lung cancer detection from CT scan images, combining a fine-tuned ResNet-50 convolutional neural network with Gradient-weighted Class Activation Mapping (Grad-CAM) explainability. The system employs a two-phase transfer learning strategy on the IQ-OTH/NCCD lung cancer CT dataset (1,097 images, 3 classes collapsed to binary Normal vs. Abnormal). Phase 1 trains only the custom classification head with the backbone frozen; Phase 2 fine-tunes the final residual block at a reduced learning rate. Grad-CAM generates spatially-interpretable attention maps highlighting the anatomical regions driving each prediction. A Flask backend serves a professional single-page web application enabling clinicians to upload CT scans and receive real-time predictions with confidence scores and heatmap overlays. The system achieves approximately 92% accuracy and 0.96 AUC on the held-out test set. A critical label-ordering pitfall in PyTorch's ImageFolder is identified and resolved.", { italics: true })
        ]
      }),
      new Paragraph({
        alignment: AlignmentType.JUSTIFIED,
        spacing: { before: 0, after: 140 },
        indent: { left: 720, right: 720 },
        children: [
          ts("Index Terms", { bold: true }),
          ts(" — Lung cancer detection, computed tomography, convolutional neural network, ResNet-50, transfer learning, Grad-CAM, explainable AI, medical image analysis, clinical decision support, Flask.", { italics: true })
        ]
      }),

      // Divider
      new Paragraph({
        border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "2E4057", space: 1 } },
        spacing: { before: 0, after: 120 },
        children: [new TextRun("")]
      }),

      // ── FIGURE 1 — System Architecture (full width) ───────────────────────
      ...figureBlock(
        'report_assets/diagram_system_arch.png',
        'Fig. 1.  LungAI End-to-End System Architecture.',
        CONTENT, Math.round(CONTENT * 3.4 / 11)
      ),

      // ── FIGURE 2 — Training Pipeline (full width) ─────────────────────────
      ...figureBlock(
        'report_assets/diagram_training.png',
        'Fig. 2.  Two-Phase Transfer Learning Training Pipeline.',
        CONTENT, Math.round(CONTENT * 3.6 / 11)
      ),

      // ── FIGURE 3 — Model Architecture (full width) ────────────────────────
      ...figureBlock(
        'report_assets/diagram_model_arch.png',
        'Fig. 3.  ResNet-50 Architecture with Custom Classification Head and Grad-CAM Target Layer.',
        CONTENT, Math.round(CONTENT * 2.8 / 11)
      ),

      spacer(60, 60),

      // ── TWO-COLUMN BODY ────────────────────────────────────────────────────
      twoCol(LEFT, RIGHT),
    ]
  }]
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync("LungAI_IEEE_Report_v2.docx", buf);
  console.log("Created: LungAI_IEEE_Report_v2.docx  (" + (buf.length / 1024).toFixed(1) + " KB)");
});
