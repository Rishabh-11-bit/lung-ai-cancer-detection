import argparse
import os
import torch
import torch.nn as nn
import torch.optim as optim
from src.dataset import get_dataloaders
from src.model import get_model, unfreeze_model
from src.train import train_model
from src.evaluate import evaluate_model, plot_metrics
from src.grad_cam import GradCAM, show_cam_on_image
import cv2
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(description='Lung Cancer Detection')
    parser.add_argument('--mode', type=str, required=True,
                        choices=['train', 'evaluate', 'cam', 'predict'],
                        help='Mode: train | evaluate | cam | predict')
    parser.add_argument('--data_dir',   type=str,  help='Path to dataset directory')
    parser.add_argument('--epochs',     type=int,  default=30,  help='Max training epochs')
    parser.add_argument('--batch_size', type=int,  default=32,  help='Batch size')
    parser.add_argument('--model_path', type=str,  default='best_model.pth',
                        help='Path to save/load model')
    parser.add_argument('--img_path',   type=str,  help='Image path for cam/predict mode')
    parser.add_argument('--lr',         type=float, default=1e-4, help='Learning rate')
    parser.add_argument('--patience',   type=int,  default=7,
                        help='Early stopping patience (epochs)')
    parser.add_argument('--unfreeze',   type=int,  default=2,
                        help='Layers to unfreeze for fine-tuning (0=head only, -1=all)')

    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    # ── TRAIN ──────────────────────────────────────────────────────────────────
    if args.mode == 'train':
        if not args.data_dir:
            print("Error: --data_dir required for train mode.")
            return

        dataloaders = get_dataloaders(args.data_dir, batch_size=args.batch_size)

        # ── Phase 1: train head only (backbone frozen) ─────────────────────
        print("\n" + "="*50)
        print("PHASE 1 — Training classification head (backbone frozen)")
        print("="*50)
        model     = get_model(num_classes=1, pretrained=True)
        model     = model.to(device)
        criterion = nn.BCEWithLogitsLoss()

        optimizer_p1 = optim.Adam(
            filter(lambda p: p.requires_grad, model.parameters()),
            lr=args.lr
        )
        scheduler_p1 = optim.lr_scheduler.ReduceLROnPlateau(
            optimizer_p1, mode='min', factor=0.3, patience=3
        )

        phase1_epochs = min(10, args.epochs)
        model, _ = train_model(
            model, dataloaders, criterion, optimizer_p1,
            num_epochs=phase1_epochs,
            device=device,
            save_path=args.model_path,
            scheduler=scheduler_p1,
            patience=args.patience
        )

        # ── Phase 2: unfreeze last N layers and fine-tune ──────────────────
        remaining = args.epochs - phase1_epochs
        if remaining > 0 and args.unfreeze != 0:
            print("\n" + "="*50)
            print(f"PHASE 2 — Fine-tuning (unfreezing {args.unfreeze} layer groups)")
            print("="*50)

            unfreeze_model(model, num_layers=args.unfreeze)

            optimizer_p2 = optim.Adam(
                filter(lambda p: p.requires_grad, model.parameters()),
                lr=args.lr * 0.1     # much lower LR for fine-tuning
            )
            scheduler_p2 = optim.lr_scheduler.CosineAnnealingLR(
                optimizer_p2, T_max=remaining, eta_min=1e-7
            )

            model, history = train_model(
                model, dataloaders, criterion, optimizer_p2,
                num_epochs=remaining,
                device=device,
                save_path=args.model_path,
                scheduler=scheduler_p2,
                patience=args.patience
            )

        print(f"\nFinal model saved to: {args.model_path}")

    # ── EVALUATE ───────────────────────────────────────────────────────────────
    elif args.mode == 'evaluate':
        if not args.data_dir:
            print("Error: --data_dir required for evaluate mode.")
            return

        dataloaders = get_dataloaders(args.data_dir, batch_size=args.batch_size)
        model = get_model(num_classes=1, pretrained=False)

        if not os.path.exists(args.model_path):
            print(f"Error: Model file '{args.model_path}' not found.")
            return

        model.load_state_dict(torch.load(args.model_path, map_location=device,
                                         weights_only=False))
        model = model.to(device)

        print("Evaluating on test set …")
        metrics, labels, probs = evaluate_model(model, dataloaders['test'], device)

        print("\n── Evaluation Metrics ──────────────────")
        for k, v in metrics.items():
            print(f"  {k:<12}: {v:.4f}")

        plot_metrics(labels, probs)
        print("Plots saved to results/ directory.")

    # ── GRAD-CAM ───────────────────────────────────────────────────────────────
    elif args.mode == 'cam':
        if not args.img_path:
            print("Error: --img_path required for cam mode.")
            return

        model = get_model(num_classes=1, pretrained=False)
        model.load_state_dict(torch.load(args.model_path, map_location=device,
                                         weights_only=False))
        model = model.to(device)
        model.eval()

        target_layer = model.layer4[-1]
        grad_cam     = GradCAM(model, target_layer)

        from PIL import Image
        from torchvision import transforms

        img = Image.open(args.img_path).convert('RGB')

        transform_model = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                 std=[0.229, 0.224, 0.225])
        ])

        img_tensor = transform_model(img).unsqueeze(0).to(device)
        mask = grad_cam(img_tensor)

        if mask.shape != (224, 224):
            mask = cv2.resize(mask, (224, 224))

        img_display = np.float32(img.resize((224, 224))) / 255
        cam_image = show_cam_on_image(img_display, mask, save_path='grad_cam_result.png')
        print("Grad-CAM saved to grad_cam_result.png")

    # ── PREDICT ────────────────────────────────────────────────────────────────
    elif args.mode == 'predict':
        if not args.img_path:
            print("Error: --img_path required for predict mode.")
            return

        model = get_model(num_classes=1, pretrained=False)
        if not os.path.exists(args.model_path):
            print(f"Error: Model file '{args.model_path}' not found. Train the model first.")
            return

        model.load_state_dict(torch.load(args.model_path, map_location=device,
                                         weights_only=False))
        model = model.to(device)
        model.eval()

        from PIL import Image
        from torchvision import transforms

        img = Image.open(args.img_path).convert('RGB')

        transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406],
                                 std=[0.229, 0.224, 0.225])
        ])

        img_tensor = transform(img).unsqueeze(0).to(device)

        with torch.no_grad():
            output = model(img_tensor)
            prob   = torch.sigmoid(output).item()

        prediction = "Abnormal/Cancer" if prob > 0.5 else "Normal"
        confidence = prob if prob > 0.5 else 1 - prob

        print("-" * 35)
        print(f"  Prediction : {prediction}")
        print(f"  Confidence : {confidence:.2%}")
        print(f"  Raw Score  : {prob:.4f}")
        print("-" * 35)


if __name__ == '__main__':
    main()
