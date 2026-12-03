import sys, time
sys.path.append("/workspace/jagdpanther/src")
from motion_recorder import MotionRecorder
from fsm_jagdpanther import JagdpantherFSM
class MockRobot(object):
    def __init__(self):
        self.log = []
    def set_motors(self, l, r):
        self.log.append((round(l, 2), round(r, 2)))
    def stop(self):
        self.log.append((0.0, 0.0))
robot = MockRobot()
rec = MotionRecorder()
fsm = JagdpantherFSM(robot, rec)
fsm.start_patrol()
# 1. Hlidka bez tanku, pak pratelsky Tiger I a Tiger II -> musi ignorovat
fsm.step([])
time.sleep(0.1)
fsm.step([{"label": "tiger1", "conf": 0.9, "cx": 0.5}])
assert fsm.state == "PATROL", "Tiger I musi byt ignorovan!"
fsm.step([{"label": "tiger2", "conf": 0.88, "cx": 0.5}])
assert fsm.state == "PATROL", "Tiger II musi byt ignorovan!"
# 2. T-34 vpravo -> musi tocit doprava (left > 0, right < 0)
fsm.step([{"label": "t34", "conf": 0.85, "cx": 0.85}])
assert fsm.state == "AIM_AND_FIRE" and robot.log[-1][0] > 0 and robot.log[-1][1] < 0
# 3. IS-7 -> musi okamzite prejit do RETREAT a couvat (oba motory zaporne)
fsm.step([{"label": "is7", "conf": 0.92, "cx": 0.5}])
assert fsm.state == "IDLE", "Po dokonceni ustupu ma byt v bezpeci (IDLE)!"
assert any(l < 0 and r < 0 for l, r in robot.log), "Musel couvat!"
print("VSECHNY OFFLINE TESTY JAGDPANTHERU PROSLY USPESNE!")
