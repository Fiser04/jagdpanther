import os, glob, random, shutil
BASE = "/home/fiser/Obsidian/jagdpanther/dataset"
# BASE = "/workspace/jagdpanther/dataset"
RAW_IMG = os.path.join(BASE, "raw")
RAW_LBL = os.path.join(BASE, "raw_labels")
images = sorted(glob.glob(os.path.join(RAW_IMG, "*.jpg")))
random.seed(42)
random.shuffle(images)
split_idx = int(len(images) * 0.8)
splits = {"train": images[:split_idx], "val": images[split_idx:]}
for split_name, img_list in splits.items():
    for img_path in img_list:
        stem = os.path.splitext(os.path.basename(img_path))[0]
        shutil.copy2(img_path, os.path.join(BASE, "images", split_name, stem + ".jpg"))
        lbl_src = os.path.join(RAW_LBL, stem + ".txt")
        if os.path.exists(lbl_src):
            shutil.copy2(lbl_src, os.path.join(BASE, "labels", split_name, stem + ".txt"))
print("Hotovo! Train:", len(splits["train"]), "| Val:", len(splits["val"]))
