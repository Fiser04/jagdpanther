import sys, glob, os, cv2
sys.path.insert(0, "/workspace/jagdpanther/src")
import config as cfg
from detector import TankDetector

print("WEIGHTS:", cfg.WEIGHTS_PATH, "| exists:", os.path.exists(cfg.WEIGHTS_PATH))
d = TankDetector(cfg.WEIGHTS_PATH, cfg.YOLOV5_REPO, cfg.CONF_THRESHOLD, cfg.IMG_SIZE, cfg.USE_FP16)
print("NAMES:", d.model.names)

for p in sorted(glob.glob("/workspace/jagdpanther/dataset/images/val/*.jpg"))[:8]:
    lbl_p = p.replace("/images/", "/labels/").replace(".jpg", ".txt")
    truth = [d.model.names[int(l.split()[0])] for l in open(lbl_p)] if os.path.exists(lbl_p) else ["bg"]
    img = cv2.imread(p)
    preds = [(x["label"], round(x["conf"], 2)) for x in d.detect(img)]
    print(os.path.basename(p), "shape:", img.shape, "| TRUE:", truth, "| PRED:", preds)
