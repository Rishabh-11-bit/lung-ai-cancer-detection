import torch
import torch.nn as nn
from torchvision import models

def get_model(num_classes=1, pretrained=True):
    """
    Creates a ResNet50 model for binary/multi-class classification.
    
    Args:
        num_classes (int): Number of output classes. Defaults to 1 for binary classification.
        pretrained (bool): If True, returns a model pre-trained on ImageNet.
        
    Returns:
        model: PyTorch model.
    """
    weights = models.ResNet50_Weights.DEFAULT if pretrained else None
    model = models.resnet50(weights=weights)

    # Freeze all layers in the backbone
    if pretrained:
        for param in model.parameters():
            param.requires_grad = False

    # Replace the final fully connected layer
    # ResNet50's final layer is named 'fc' and has 2048 input features
    num_ftrs = model.fc.in_features
    
    # We can add a more complex head or just a simple linear layer
    # Here, let's add a small head with dropout for regularization
    model.fc = nn.Sequential(
        nn.Linear(num_ftrs, 512),
        nn.ReLU(),
        nn.Dropout(0.3),
        nn.Linear(512, num_classes)
    )

    return model

def unfreeze_model(model, num_layers=0):
    """
    Unfreezes the last n layers of the model architecture for fine-tuning.
    
    Args:
        model: The PyTorch model.
        num_layers (int): Number of layers to unfreeze from the end. 
                          If 0, only the custom head is trainable.
                          If -1, all layers are trainable.
    """
    if num_layers == -1:
        for param in model.parameters():
            param.requires_grad = True
    elif num_layers > 0:
        # Get all parameters
        params = list(model.parameters())
        # Set requires_grad=True for the last num_layers
        # Note: This is a rough approximation based on parameter groups, 
        # for more precise layer control we would iterate over named_children.
        # But commonly, unfreezing the last few blocks is desired.
        
        # Better approach for ResNet: Unfreeze specific blocks
        # e.g., unfreeze layer4
        pass # The logic below is safer via named children if we want specific blocks
        
        # Simple approach: set all to true, then simple freezing is already undone
        # If we typically call get_model(pretrained=True), existing weights are frozen.
        # This function adds flexibility.
        
        # Let's iterate reversed to find children to unfreeze
        children = list(model.children())
        total_children = len(children)
        
        # Unfreeze from the end
        for i, child in enumerate(reversed(children)):
            if i < num_layers:
                for param in child.parameters():
                    param.requires_grad = True
            else:
                pass
