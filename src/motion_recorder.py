import time
from collections import deque
from typing import Callable, Optional, Tuple
class MotionRecorder(object):
    """Zaznamenava segmenty jizdy pro couvani po stejne trajektorii."""
    def __init__(self, max_segments=25, reverse_compensation=1.05):
        self.history = deque(maxlen=max_segments)
        self.reverse_compensation = reverse_compensation
        self._active_cmd = None      # type: Optional[Tuple[float, float]]
        self._active_start = 0.0
    def record_command(self, left, right):
        """Uzavre predchozi segment a zacne merit novy prikaz motoru."""
        now = time.time()
        if self._active_cmd is not None:
            dt = now - self._active_start
            prev_l, prev_r = self._active_cmd
            # Ukladame jen smysluplny pohyb (ignorujeme nulove a mikro-segmenty)
            if dt >= 0.05 and (abs(prev_l) > 0.01 or abs(prev_r) > 0.01):
                self.history.append((prev_l, prev_r, dt))
        self._active_cmd = (float(left), float(right))
        self._active_start = now
    def stop_recording(self):
        """Ulozi prave bezici segment a ukonci mereni."""
        self.record_command(0.0, 0.0)
        self._active_cmd = None
    def clear(self):
        """Vymaze historii trasy."""
        self.history.clear()
        self._active_cmd = None
    def retreat_along_path(self, robot, should_abort=None):
        """Prehraje zaznamenanou trasu pozpatku s negovanymi rychlostmi."""
        self.stop_recording()
        if not self.history:
            # Nouzovy ustup, pokud bot teprve vyjel a nema historii
            robot.set_motors(-0.30, -0.30)
            time.sleep(1.0)
            robot.stop()
            return
        while self.history:
            if should_abort is not None and should_abort():
                break
            left, right, dt = self.history.pop()
            robot.set_motors(-left, -right)
            end_time = time.time() + (dt * self.reverse_compensation)
            while time.time() < end_time:
                if should_abort is not None and should_abort():
                    robot.stop()
                    return
                time.sleep(0.03)
        robot.stop()
