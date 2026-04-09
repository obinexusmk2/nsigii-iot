"""
nsigii_iot.edge
===============
EdgeNode — on-the-fly decision node between gateway and cloud.
"""

from __future__ import annotations
from typing import Callable, List, Optional, Dict, Any
import logging

from nsigii_iot.sensor import SensorReading
from nsigii_iot.actuator import Actuator, ActuationCommand, ActuationResult

logger = logging.getLogger("nsigii.iot.edge")

# A rule is a function: SensorReading → Optional[ActuationCommand]
EdgeRule = Callable[[SensorReading], Optional[ActuationCommand]]


class EdgeNode:
    """
    Processes sensor readings locally and triggers actuator commands
    without requiring a cloud round-trip.

    Rules are evaluated in order. The first rule that returns a
    non-None ActuationCommand triggers that command on the registered actuator.

    Parameters
    ----------
    node_id     : Unique identifier for this edge node.
    actuators   : Dict of actuator_id → Actuator for this node.
    """

    def __init__(
        self,
        node_id   : str,
        actuators : Optional[Dict[str, Actuator]] = None,
    ):
        self.node_id    = node_id
        self._actuators = actuators or {}
        self._rules: List[EdgeRule] = []
        self._history: List[ActuationResult] = []
        logger.info(
            f"[EdgeNode] Initialised node_id={node_id!r} "
            f"actuators={list(self._actuators.keys())}"
        )

    def add_rule(self, rule: EdgeRule) -> None:
        """Register an edge rule."""
        self._rules.append(rule)

    def register_actuator(self, actuator: Actuator) -> None:
        self._actuators[actuator.actuator_id] = actuator

    def process(self, reading: SensorReading) -> Optional[ActuationResult]:
        """
        Evaluate all rules against the reading.
        Execute the first matching command on the appropriate actuator.
        """
        for rule in self._rules:
            command = rule(reading)
            if command is not None:
                actuator = self._actuators.get(command.actuator_id)
                if actuator is None:
                    logger.warning(
                        f"[EdgeNode:{self.node_id}] No actuator "
                        f"{command.actuator_id!r} registered"
                    )
                    return None
                result = actuator.execute(command)
                self._history.append(result)
                return result

        logger.debug(
            f"[EdgeNode:{self.node_id}] No rule matched for "
            f"reading={reading!r}"
        )
        return None

    @property
    def action_history(self) -> List[ActuationResult]:
        return list(self._history)
