import cv2
def crop_center(frame_bgr, keep=0.65, out_size=(320, 240)):
    """Vyrizne stred obrazu (odstrani rybi oko na okrajich) a zmeni velikost."""
    h, w = frame_bgr.shape[:2]
    nh, nw = int(h * keep), int(w * keep)
    y0, x0 = (h - nh) // 2, (w - nw) // 2
    cropped = frame_bgr[y0:y0 + nh, x0:x0 + nw]
    return cv2.resize(cropped, out_size, interpolation=cv2.INTER_AREA)
