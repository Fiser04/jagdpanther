# Cesty k modelu a repozitari YOLOv5 (uvnitr kontejneru /workspace)
YOLOV5_REPO = "/workspace/yolov5"
WEIGHTS_PATH = "/workspace/jagdpanther/runs/tank_detector_clean/weights/best.pt" 
CAM_CAPTURE_W = 640
CAM_CAPTURE_H = 480
CAM_CROP_KEEP = 0.65        # Zachovame stredovych 65 % obrazu
CAM_OUT_SIZE = (320, 240)
# Detekce
CONF_THRESHOLD = 0.55       # Minimalni jistota (55 % - odfiltruje falesne pozadi)
IMG_SIZE = 320              # Vstupni velikost pro YOLOv5n
USE_FP16 = False            # Zmen na True pro vyssi FPS na GPU
# Hlidkovani (PATROL) - bezpecne rychlosti pro ucebnu
PATROL_SPEED = 0.16         # Pomala jizda vpred
PATROL_SCAN_TURN = 0.12     # Jemne rozhlizeni vlevo/vpravo
# Mireni bez veze (AIM_AND_FIRE)
AIM_DEADZONE = 0.12         # Tolerance stredu (+/- 12 % sirky obrazu)
AIM_KP = 0.45               # Zesileni P-regulatoru
MIN_TURN_SPEED = 0.12       # Minimalni vykon pro prekonani treni pasu/kol
MAX_TURN_SPEED = 0.18       # Horni limit rychlosti otaceni
CONFIRM_FRAMES = 2          # Kolik snimku po sobe musi byt cil v mrtve zone
FIRE_COOLDOWN_SEC = 3.0     # Cas "prebijeni" po vystrelu
# Zpetny raz (recoil) pri vystrelu
RECOIL_SPEED = 0.60         # Prudke cuknuti vzad
RECOIL_TIME_SEC = 0.15      # Doba trvani cuknuti
# Ustup (RETREAT)
MAX_RECORDED_SEGMENTS = 25
REVERSE_COMPENSATION = 1.05

