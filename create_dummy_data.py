import os
import numpy as np
from PIL import Image
import shutil

def create_dummy_data(root_dir='dataset'):
    """
    Creates a dummy dataset structure with random noise images.
    Structure:
    dataset/
      Normal/
      Abnormal/
    """
    if os.path.exists(root_dir):
        # On windows rmtree might fail if file locked, but let's try
        try:
            shutil.rmtree(root_dir)
        except Exception as e:
            print(f"Could not delete {root_dir}: {e}")
            return
        
    classes = ['Normal', 'Abnormal'] # Using Abnormal to match my code's "Cancer/Abnormal"
    
    for cls in classes:
        path = os.path.join(root_dir, cls)
        os.makedirs(path, exist_ok=True)
        
        # Create 10 dummy images per class
        for i in range(10):
            # Generate random noise image
            img_data = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
            img = Image.fromarray(img_data)
            img.save(os.path.join(path, f'img_{i}.png'))
                
    print(f"Dummy dataset created at {os.path.abspath(root_dir)}")

if __name__ == '__main__':
    create_dummy_data()
