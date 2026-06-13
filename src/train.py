import torch
import torch.nn as nn
import torch.optim as optim
from tqdm import tqdm
import os
import copy
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def train_one_epoch(model, loader, criterion, optimizer, device):
    """
    Trains the model for one epoch.
    """
    model.train()
    running_loss = 0.0
    correct_preds = 0
    total_preds = 0

    loop = tqdm(loader, desc="Training")

    for images, labels in loop:
        images = images.to(device)
        labels = labels.float().unsqueeze(1).to(device)

        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)

        loss.backward()
        optimizer.step()

        running_loss += loss.item() * images.size(0)
        preds = torch.sigmoid(outputs) > 0.5
        correct_preds += (preds == labels).sum().item()
        total_preds += labels.size(0)

        loop.set_postfix(loss=loss.item())

    epoch_loss = running_loss / len(loader.dataset)
    epoch_acc  = correct_preds / total_preds
    return epoch_loss, epoch_acc


def validate(model, loader, criterion, device):
    """
    Validates the model.
    """
    model.eval()
    running_loss = 0.0
    correct_preds = 0
    total_preds = 0

    with torch.no_grad():
        loop = tqdm(loader, desc="Validation")
        for images, labels in loop:
            images = images.to(device)
            labels = labels.float().unsqueeze(1).to(device)

            outputs = model(images)
            loss = criterion(outputs, labels)

            running_loss += loss.item() * images.size(0)
            preds = torch.sigmoid(outputs) > 0.5
            correct_preds += (preds == labels).sum().item()
            total_preds += labels.size(0)

            loop.set_postfix(loss=loss.item())

    epoch_loss = running_loss / len(loader.dataset)
    epoch_acc  = correct_preds / total_preds
    return epoch_loss, epoch_acc


def train_model(model, dataloaders, criterion, optimizer, num_epochs=25,
                device='cuda', save_path='best_model.pth',
                scheduler=None, patience=7):
    """
    Full training routine with LR scheduling and early stopping.

    Args:
        scheduler  : a torch LR scheduler (e.g. ReduceLROnPlateau), or None
        patience   : early-stopping patience (epochs without val loss improvement)
    """
    best_model_wts = copy.deepcopy(model.state_dict())
    best_loss      = float('inf')
    best_acc       = 0.0
    no_improve     = 0          # early-stopping counter

    history = {
        'train_loss': [], 'train_acc': [],
        'val_loss':   [], 'val_acc':   []
    }

    for epoch in range(num_epochs):
        print(f'\nEpoch {epoch+1}/{num_epochs}')
        print('-' * 40)

        # Print current LR
        current_lr = optimizer.param_groups[0]['lr']
        print(f'  Learning rate: {current_lr:.2e}')

        train_loss, train_acc = train_one_epoch(
            model, dataloaders['train'], criterion, optimizer, device)
        val_loss, val_acc = validate(
            model, dataloaders['val'], criterion, device)

        history['train_loss'].append(train_loss)
        history['train_acc'].append(train_acc)
        history['val_loss'].append(val_loss)
        history['val_acc'].append(val_acc)

        print(f'  Train  — Loss: {train_loss:.4f}  Acc: {train_acc:.4f}')
        print(f'  Val    — Loss: {val_loss:.4f}  Acc: {val_acc:.4f}')

        # Step scheduler
        if scheduler is not None:
            if isinstance(scheduler, torch.optim.lr_scheduler.ReduceLROnPlateau):
                scheduler.step(val_loss)
            else:
                scheduler.step()

        # Checkpoint on best val loss
        if val_loss < best_loss:
            best_loss      = val_loss
            best_acc       = val_acc
            best_model_wts = copy.deepcopy(model.state_dict())
            torch.save(model.state_dict(), save_path)
            print(f'  ✓ Saved best model  (val_loss={best_loss:.4f}  val_acc={best_acc:.4f})')
            no_improve = 0
        else:
            no_improve += 1
            print(f'  No improvement for {no_improve}/{patience} epochs.')
            if no_improve >= patience:
                print(f'\nEarly stopping triggered after {epoch+1} epochs.')
                break

    print(f'\nTraining complete.  Best val_loss={best_loss:.4f}  Best val_acc={best_acc:.4f}')
    model.load_state_dict(best_model_wts)

    # Save training curves
    _save_training_plot(history)

    return model, history


def _save_training_plot(history):
    os.makedirs('results', exist_ok=True)
    epochs = range(1, len(history['train_loss']) + 1)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))

    axes[0].plot(epochs, history['train_loss'], label='Train')
    axes[0].plot(epochs, history['val_loss'],   label='Val')
    axes[0].set_title('Loss')
    axes[0].set_xlabel('Epoch')
    axes[0].legend()

    axes[1].plot(epochs, history['train_acc'], label='Train')
    axes[1].plot(epochs, history['val_acc'],   label='Val')
    axes[1].set_title('Accuracy')
    axes[1].set_xlabel('Epoch')
    axes[1].legend()

    plt.tight_layout()
    plt.savefig('results/training_curves.png', dpi=120)
    plt.close()
    print('Training curves saved to results/training_curves.png')
