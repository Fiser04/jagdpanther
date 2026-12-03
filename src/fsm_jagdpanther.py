import time
from typing import Dict, List, Optional

import config as cfg


class JagdpantherFSM(object):
    """Stavovy automat stihace tanku Jagdpanther bez otocne veze."""

    STATE_IDLE = "IDLE"
    STATE_PATROL = "PATROL"
    STATE_AIM_AND_FIRE = "AIM_AND_FIRE"
    STATE_RETREAT = "RETREAT"

    def __init__(self, robot, recorder):
        self.robot = robot
        self.recorder = recorder
        self.state = self.STATE_IDLE
        self.status_text = "Pripraven ke startu."
        self._aim_confirm_count = 0
        self._last_fire_time = 0.0
        self._patrol_tick = 0

    def start_patrol(self):
        self.state = self.STATE_PATROL
        self._aim_confirm_count = 0
        self.status_text = "Hlidkovani zahajeno."

    def stop_all(self):
        self.state = self.STATE_IDLE
        self.recorder.stop_recording()
        self.robot.stop()
        self.status_text = "Zastaveno (IDLE)."

    @staticmethod
    def _best_of_class(detections, label):
        # type: (List[Dict], str) -> Optional[Dict]
        matches = [d for d in detections if d["label"] == label]
        if not matches:
            return None
        return max(matches, key=lambda d: d["conf"])


    def _fire_recoil(self):
        """Simulace vystrelu z kanonu: prudke cuknuti vzad a navrat."""
        self.recorder.stop_recording()
        self.status_text = "PALBA NA T-34! (Zpetny raz)"
        self.robot.set_motors(-cfg.RECOIL_SPEED, -cfg.RECOIL_SPEED)
        time.sleep(cfg.RECOIL_TIME_SEC)
        self.robot.stop()
        time.sleep(0.08)
        self.robot.set_motors(0.22, 0.22)
        time.sleep(0.10)
        self.robot.stop()
        self._last_fire_time = time.time()
        self._aim_confirm_count = 0
        self.state = self.STATE_PATROL

    def _aim_toward(self, target_cx):
        """Natoci cely podvozek na cil pomoci P-regulatoru."""
        error_x = target_cx - 0.5
        if abs(error_x) <= cfg.AIM_DEADZONE:
            self.robot.stop()
            self._aim_confirm_count += 1
            self.status_text = "Zamereno ({}/{})".format(
                self._aim_confirm_count, cfg.CONFIRM_FRAMES
            )
            if self._aim_confirm_count >= cfg.CONFIRM_FRAMES:
                self._fire_recoil()
            return
        self._aim_confirm_count = 0
        speed = max(cfg.MIN_TURN_SPEED, min(cfg.MAX_TURN_SPEED, abs(error_x) * cfg.AIM_KP))
        if error_x > 0:
            self.robot.set_motors(speed, -speed)  # Cil vpravo -> otoc doprava
            self.status_text = "Mirim DOPRAVA (err={:+.2f})".format(error_x)
        else:
            self.robot.set_motors(-speed, speed)  # Cil vlevo -> otoc doleva
            self.status_text = "Mirim DOLEVA (err={:+.2f})".format(error_x)

    def step(self, detections, should_abort=None):
        """Jeden rozhodovaci krok FSM na zaklade aktualnich detekci."""
        if self.state == self.STATE_IDLE:
            return self.state
        is7 = self._best_of_class(detections, "is7")
        t34 = self._best_of_class(detections, "t34")
        tiger1 = self._best_of_class(detections, "tiger1")
        tiger2 = self._best_of_class(detections, "tiger2")
        friendly = (tiger1 is not None) or (tiger2 is not None)
        # PRIORITA 1: Neprostrelitelna hrozba IS-7 -> OKAMZITY UTEK
        if is7 is not None:
            self.state = self.STATE_RETREAT
            self.status_text = "POPLACH: IS-7! Couvam po trase zpet!"
            self.recorder.retreat_along_path(self.robot, should_abort=should_abort)
            self.state = self.STATE_IDLE
            self.status_text = "Ustup dokoncen - v bezpeci (IDLE)."
            return self.state
        # PRIORITA 2: Prostrelitelny sovetsky cil T-34 (po skonceni prebijeni)
        can_fire = (time.time() - self._last_fire_time) >= cfg.FIRE_COOLDOWN_SEC
        if t34 is not None and can_fire:
            self.state = self.STATE_AIM_AND_FIRE
            self.recorder.stop_recording()
            self._aim_toward(t34["cx"])
            return self.state
        # PRIORITA 3: Pratelsky Tiger I / Tiger II nebo volno -> hlidka
        self.state = self.STATE_PATROL
        self._aim_confirm_count = 0
        self._patrol_tick += 1
        phase = self._patrol_tick % 16
        if phase < 10:
            l_spd, r_spd = cfg.PATROL_SPEED, cfg.PATROL_SPEED
        elif phase < 13:
            l_spd, r_spd = cfg.PATROL_SCAN_TURN, cfg.PATROL_SPEED
        else:
            l_spd, r_spd = cfg.PATROL_SPEED, cfg.PATROL_SCAN_TURN
        self.robot.set_motors(l_spd, r_spd)
        self.recorder.record_command(l_spd, r_spd)
        if friendly:
            ally_name = "Tiger I" if tiger1 is not None else "Tiger II"
            self.status_text = "Spojenec ({}) - IGNORUJI, hlidkuji.".format(ally_name)
        else:
            self.status_text = "Hlidkuji (segmentu v pameti: {}).".format(
                len(self.recorder.history)
            )
        return self.state
