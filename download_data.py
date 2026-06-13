"""
Downloads the Chest X-Ray Images (Pneumonia) dataset from Kaggle and
restructures it into the format expected by this project:

  real_dataset/
    Normal/       ← chest X-rays labelled NORMAL
    Abnormal/     ← chest X-rays labelled PNEUMONIA (abnormal finding)

Usage:
    python download_data.py

Requirements:
    1. A Kaggle account  →  https://www.kaggle.com
    2. A Kaggle API key  →  kaggle.com > Your Profile > Settings > API > Create New Token
       This downloads a file called kaggle.json.
    3. Place kaggle.json at:  C:\\Users\\<YourName>\\.kaggle\\kaggle.json
"""

import os
import shutil
import zipfile

KAGGLE_DATASET = "paultimothymooney/chest-xray-pneumonia"
DOWNLOAD_DIR   = "kaggle_download"
OUTPUT_DIR     = "real_dataset"


def check_kaggle_credentials():
    cred_path = os.path.join(os.path.expanduser("~"), ".kaggle", "kaggle.json")
    if not os.path.exists(cred_path):
        print("=" * 60)
        print("  Kaggle API key NOT found.")
        print("=" * 60)
        print()
        print("  Follow these steps to get your key:")
        print()
        print("  1. Go to  https://www.kaggle.com  and sign in (or create a free account).")
        print("  2. Click your profile picture (top-right) → Settings.")
        print("  3. Scroll to the 'API' section → click 'Create New Token'.")
        print("     This downloads a file called  kaggle.json")
        print()
        print(f"  4. Move/copy kaggle.json to:")
        print(f"       {cred_path}")
        print()
        print("  5. Run this script again:   python download_data.py")
        print()
        return False
    print(f"✓ Kaggle credentials found at {cred_path}")
    return True


def download_dataset():
    import kaggle   # noqa – imported here so the error is clear if missing
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    print(f"\nDownloading '{KAGGLE_DATASET}' …  (this may take a few minutes)")
    kaggle.api.authenticate()
    kaggle.api.dataset_download_files(
        KAGGLE_DATASET,
        path=DOWNLOAD_DIR,
        unzip=True,
        quiet=False
    )
    print("Download complete.")


def restructure():
    """
    The Kaggle dataset has the structure:
        chest_xray/{train,test,val}/{NORMAL,PNEUMONIA}/*.jpeg

    We flatten all splits into a single real_dataset/{Normal,Abnormal}/ folder
    so the project's get_dataloaders() can handle the train/val/test split itself.
    """
    print(f"\nRestructuring data into '{OUTPUT_DIR}/' …")

    normal_out   = os.path.join(OUTPUT_DIR, "Normal")
    abnormal_out = os.path.join(OUTPUT_DIR, "Abnormal")
    os.makedirs(normal_out,   exist_ok=True)
    os.makedirs(abnormal_out, exist_ok=True)

    n_normal = n_abnormal = 0

    for split in ("train", "test", "val"):
        for src_class, dst_dir in [("NORMAL", normal_out), ("PNEUMONIA", abnormal_out)]:
            src_path = os.path.join(DOWNLOAD_DIR, "chest_xray", split, src_class)
            if not os.path.exists(src_path):
                continue
            for fname in os.listdir(src_path):
                if not fname.lower().endswith((".jpeg", ".jpg", ".png")):
                    continue
                src_file = os.path.join(src_path, fname)
                # Prefix filename with split name to avoid collisions
                dst_file = os.path.join(dst_dir, f"{split}_{fname}")
                shutil.copy2(src_file, dst_file)
                if dst_dir == normal_out:
                    n_normal += 1
                else:
                    n_abnormal += 1

    print(f"  Normal   images : {n_normal}")
    print(f"  Abnormal images : {n_abnormal}")
    print(f"  Total           : {n_normal + n_abnormal}")
    print(f"\n✓ Dataset ready at '{os.path.abspath(OUTPUT_DIR)}'")
    print(f"\nNow train with:")
    print(f"  python main.py --mode train --data_dir {OUTPUT_DIR} --epochs 30 --batch_size 32")


if __name__ == "__main__":
    if not check_kaggle_credentials():
        exit(1)
    download_dataset()
    restructure()
