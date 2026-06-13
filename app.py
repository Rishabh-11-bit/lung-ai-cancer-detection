import os
import io
import base64
import threading
import numpy as np
import cv2
from PIL import Image
import torch
from torchvision import transforms
from flask import Flask, request, jsonify, render_template

from src.model import get_model
from src.grad_cam import GradCAM

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'best_model.pth')

# ── Device ────────────────────────────────────────────────────────────────────
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"[startup] Using device: {device}")

# ── Load model once at startup ─────────────────────────────────────────────────
model = get_model(num_classes=1, pretrained=False)
model.load_state_dict(torch.load(MODEL_PATH, map_location=device, weights_only=False))
model = model.to(device)
model.eval()
print(f"[startup] Model loaded from {MODEL_PATH}")

# ── Grad-CAM engine (hooks registered once) ───────────────────────────────────
target_layer   = model.layer4[-1]
grad_cam_engine = GradCAM(model, target_layer)

# ── Inference lock (backward() is not thread-safe) ────────────────────────────
inference_lock = threading.Lock()

# ── Image transform (matches main.py predict/cam modes) ───────────────────────
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406],
                         std=[0.229, 0.224, 0.225])
])

ALLOWED_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.tif', '.webp'}

# ── Flask app ─────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024   # 16 MB


def overlay_cam_on_image(img_float: np.ndarray, mask: np.ndarray, alpha: float = 0.5) -> np.ndarray:
    """
    Blend Grad-CAM heatmap onto image safely (avoids div-by-zero).
    img_float : float32 H×W×3 in [0,1]
    mask      : float32 H×W  in [0,1]
    """
    heatmap = cv2.applyColorMap(np.uint8(255 * mask), cv2.COLORMAP_JET)
    heatmap = np.float32(heatmap) / 255
    heatmap = heatmap[..., ::-1]          # BGR → RGB
    cam = heatmap * alpha + img_float * (1 - alpha)
    max_val = np.max(cam)
    if max_val > 0:
        cam = cam / max_val
    return np.uint8(255 * cam)


def ndarray_to_b64_png(arr: np.ndarray) -> str:
    """Convert a uint8 H×W×3 numpy array to a data-URI PNG string."""
    pil = Image.fromarray(arr)
    buf = io.BytesIO()
    pil.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


# ── Routes ────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    # ── 1. Validate upload ────────────────────────────────────────────────────
    if 'file' not in request.files:
        return jsonify({'status': 'error', 'error': 'No file uploaded.'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'status': 'error', 'error': 'Empty filename.'}), 400

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({
            'status': 'error',
            'error': f'Unsupported file type "{ext}". Please upload a PNG, JPG, BMP or TIFF image.'
        }), 400

    # ── 2. Open image ─────────────────────────────────────────────────────────
    try:
        img_bytes = file.read()
        pil_img   = Image.open(io.BytesIO(img_bytes)).convert('RGB')
    except Exception as e:
        return jsonify({'status': 'error', 'error': f'Could not open image: {e}'}), 400

    # ── 3. Prepare tensors ────────────────────────────────────────────────────
    img_tensor   = transform(pil_img).unsqueeze(0).to(device)

    # Display copy (224×224, float32, [0,1]) for overlay
    img_display  = np.float32(pil_img.resize((224, 224))) / 255.0

    # ── 4. Inference + Grad-CAM (locked) ──────────────────────────────────────
    try:
        with inference_lock:
            # Grad-CAM: forward + backward to get heatmap
            mask = grad_cam_engine(img_tensor)          # returns float32 H×W

            # Second forward pass (no grad) for clean probability
            with torch.no_grad():
                raw_output = model(img_tensor)
                prob = torch.sigmoid(raw_output).item()
    except Exception as e:
        return jsonify({'status': 'error', 'error': f'Model inference failed: {e}'}), 500

    # ── 5. Post-process heatmap ───────────────────────────────────────────────
    if mask.shape != (224, 224):
        mask = cv2.resize(mask, (224, 224))

    cam_arr    = overlay_cam_on_image(img_display, mask)
    cam_b64    = ndarray_to_b64_png(cam_arr)

    # Also encode the original (resized) image for the side-by-side display
    orig_arr   = np.uint8(img_display * 255)
    orig_b64   = ndarray_to_b64_png(orig_arr)

    # ── 6. Build result ───────────────────────────────────────────────────────
    # ImageFolder sorts alphabetically: Abnormal=0, Normal=1
    # So sigmoid output = P(Normal). Invert to get P(Abnormal).
    prediction = "Normal" if prob > 0.5 else "Abnormal / Cancer"
    confidence = prob if prob > 0.5 else 1 - prob

    return jsonify({
        'status':      'success',
        'prediction':  prediction,
        'confidence':  round(confidence, 4),
        'raw_score':   round(prob, 4),
        'cam_image':   cam_b64,
        'orig_image':  orig_b64,
    })


if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000, threaded=False)
