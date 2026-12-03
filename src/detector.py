import cv2
import torch
from typing import Dict, List
class TankDetector(object):
    """Detektor tanku (t34, is7, tiger1, tiger2) na lokalnim YOLOv5 v6.0."""
    def __init__(self, weights_path, repo_dir="/workspace/yolov5",
                 conf_thresh=0.55, img_size=320, use_half=False):
        self.img_size = img_size
        self.model = torch.hub.load(
            repo_dir, "custom", path=weights_path, source="local"
        )
        self.model.conf = conf_thresh
        self.model.iou = 0.45
        self.model.agnostic = True  # Na 1 tanku vzdy jen 1 vitezna trida (bez zdvojenych boxu)
        if torch.cuda.is_available():
            self.model.cuda()
            if use_half:
                self.model.half()  # Volitelne zrychleni FP16 na GPU
    def detect(self, frame_bgr):
        """Provede detekci nad BGR snimkem z JetBot kamery.
        Returns:
            List[Dict]: Seznam nalezenych objektu (label, conf, cx, cy, box).
        """
        h, w = frame_bgr.shape[:2]
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        results = self.model(frame_rgb, size=self.img_size)
        detections = []  # type: List[Dict]
        for row in results.xyxy[0].cpu().numpy():
            x1, y1, x2, y2, conf, cls_id = row
            label = self.model.names[int(cls_id)]
            cx = ((x1 + x2) / 2.0) / float(w)
            cy = ((y1 + y2) / 2.0) / float(h)
            detections.append({
                "label": label,
                "conf": float(conf),
                "cx": float(cx),
                "cy": float(cy),
                "box": (int(x1), int(y1), int(x2), int(y2)),
            })
        return detections
