import os
import torch
from torchvision import datasets, transforms
from torch.utils.data import DataLoader
import numpy as np

def get_transforms(img_size=224):
    """
    Returns training and validation/test transforms.
    Training uses aggressive augmentation suitable for medical X-ray images.
    """
    normalize = transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )

    data_transforms = {
        'train': transforms.Compose([
            transforms.Resize((img_size + 20, img_size + 20)),
            transforms.RandomCrop(img_size),
            transforms.RandomHorizontalFlip(),
            transforms.RandomVerticalFlip(p=0.1),
            transforms.RandomRotation(15),
            transforms.RandomAffine(degrees=0, translate=(0.1, 0.1)),
            transforms.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.1),
            transforms.RandomGrayscale(p=0.1),
            transforms.ToTensor(),
            normalize,
        ]),
        'val': transforms.Compose([
            transforms.Resize((img_size, img_size)),
            transforms.ToTensor(),
            normalize,
        ]),
        'test': transforms.Compose([
            transforms.Resize((img_size, img_size)),
            transforms.ToTensor(),
            normalize,
        ]),
    }
    return data_transforms


def get_dataloaders(data_dir, batch_size=32, num_workers=4,
                    valid_size=0.15, test_size=0.10):
    """
    Creates DataLoaders for train, validation, and test sets.
    Expects data_dir to contain one sub-folder per class.

    Returns:
        dict with keys 'train', 'val', 'test', 'class_names'
    """
    data_transforms = get_transforms()

    full_dataset = datasets.ImageFolder(root=data_dir, transform=None)
    class_names  = full_dataset.classes
    print(f"Classes found: {class_names}")

    num_data   = len(full_dataset)
    indices    = list(range(num_data))
    np.random.seed(42)          # reproducible split
    np.random.shuffle(indices)

    test_split  = int(np.floor(test_size  * num_data))
    valid_split = int(np.floor(valid_size * num_data))
    train_split = num_data - test_split - valid_split

    train_idx = indices[:train_split]
    val_idx   = indices[train_split : train_split + valid_split]
    test_idx  = indices[train_split + valid_split:]

    train_dataset = SubsetWithTransform(full_dataset, train_idx, data_transforms['train'])
    val_dataset   = SubsetWithTransform(full_dataset, val_idx,   data_transforms['val'])
    test_dataset  = SubsetWithTransform(full_dataset, test_idx,  data_transforms['test'])

    # Use fewer workers on Windows to avoid multiprocessing issues
    nw = min(num_workers, 0) if os.name == 'nt' else num_workers

    dataloaders = {
        'train':       DataLoader(train_dataset, batch_size=batch_size,
                                  shuffle=True,  num_workers=nw, pin_memory=False),
        'val':         DataLoader(val_dataset,   batch_size=batch_size,
                                  shuffle=False, num_workers=nw, pin_memory=False),
        'test':        DataLoader(test_dataset,  batch_size=batch_size,
                                  shuffle=False, num_workers=nw, pin_memory=False),
        'class_names': class_names,
    }

    print(f"Data split — Train: {len(train_dataset)}  |  "
          f"Val: {len(val_dataset)}  |  Test: {len(test_dataset)}")

    return dataloaders


class SubsetWithTransform(torch.utils.data.Dataset):
    """Applies a transform to a subset of an ImageFolder dataset."""

    def __init__(self, dataset, indices, transform=None):
        self.dataset   = dataset
        self.indices   = indices
        self.transform = transform

    def __getitem__(self, idx):
        img, label = self.dataset[self.indices[idx]]
        if self.transform:
            img = self.transform(img)
        return img, label

    def __len__(self):
        return len(self.indices)
