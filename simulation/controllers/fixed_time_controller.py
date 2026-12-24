"""
Fixed-time signal controller: the baseline the adaptive controller is compared with.

The network file has 45s of green per direction, 3s yellow and 2s all-red. SUMO moves
through those stages itself. A different green time can be given to test other timers.
"""

GREEN_PHASES = (0, 3)


class FixedTimeController:
    def __init__(self, tl_id: str = "center", green_sec: int = 45):
        self.tl_id = tl_id
        self.green_sec = green_sec
        self.previous_phase = None

    def initialize(self, traci) -> None:
        traci.trafficlight.setPhase(self.tl_id, 0)
        self._set_green(traci, 0)

    def step(self, traci, sim_time: float) -> None:
        phase = traci.trafficlight.getPhase(self.tl_id)
        if phase != self.previous_phase:
            self._set_green(traci, phase)

    def _set_green(self, traci, phase: int) -> None:
        if phase in GREEN_PHASES:
            traci.trafficlight.setPhaseDuration(self.tl_id, self.green_sec)
        self.previous_phase = phase
