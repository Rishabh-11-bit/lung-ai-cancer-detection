import torch
import torch.nn.functional as F
import numpy as np
import cv2
import matplotlib.pyplot as plt

class GradCAM:
    def __init__(self, model, target_layer):
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None
        
        # Hooks
        target_layer.register_forward_hook(self.save_activation)
        target_layer.register_full_backward_hook(self.save_gradient)

    def save_activation(self, module, input, output):
        self.activations = output

    def save_gradient(self, module, grad_input, grad_output):
        # grad_output is a tuple, we take the first element (dLoss/dX)
        self.gradients = grad_output[0]

    def __call__(self, x, class_idx=None):
        self.model.zero_grad()
        output = self.model(x)
        
        if class_idx is None:
            # For binary, we just want to explain the "positive" (1) class or the predicted score
            # Here we assume output is a single logit. 
            # If >0, it predicts 1. 
            # We want to maximize the output score (probability of class 1)
            score = output
        else:
            # If we had multiple classes, we would pick one
            score = output[:, class_idx]

        score.backward(retain_graph=True)
        
        # Global Average Pooling on Gradients
        gradients = self.gradients
        pooled_gradients = torch.mean(gradients, dim=[0, 2, 3])
        
        # Weight activations by gradients
        activations = self.activations
        for i in range(activations.shape[1]):
            activations[:, i, :, :] *= pooled_gradients[i]
            
        # Average the channels
        heatmap = torch.mean(activations, dim=1).squeeze().cpu().detach().numpy()
        
        # ReLU extraction
        heatmap = np.maximum(heatmap, 0)
        
        # Normalize
        if np.max(heatmap) != 0:
            heatmap /= np.max(heatmap)
            
        return heatmap

def show_cam_on_image(img, mask, alpha=0.5, save_path=None):
    """
    Overlays HM on image.
    img: float32, [0, 1], shape (H, W, 3)
    mask: float32, [0, 1], shape (H, W) matches img H,W or needs resize
    """
    heatmap = cv2.applyColorMap(np.uint8(255 * mask), cv2.COLORMAP_JET)
    heatmap = np.float32(heatmap) / 255
    # OpenCV uses BGR, convert to RGB
    heatmap = heatmap[..., ::-1]
    
    cam = heatmap * alpha + img * (1 - alpha)
    cam = cam / np.max(cam)
    
    if save_path:
        plt.imsave(save_path, np.uint8(255 * cam))
        
    return cam
