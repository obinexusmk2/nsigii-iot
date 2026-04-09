"""
nsigii_iot.bridge
=================
PolicyBridge — connects IoT events to the NSIGII trident pipeline.

Every sensor reading that reaches the edge is wrapped in an Intent
and submitted to the trident for trilateral verification before
any actuation is triggered. This ensures NSIGII's three pillars
are enforced at the point of physical action.
"""

from __future__ import annotations
from typing import Optional, Callable, Dict, Any
import logging

from nsigii_core.types import Intent, TridentChannel, NSIGIIPillar
from nsigii_iot.sensor import SensorReading
from nsigii_iot.actuator import ActuationCommand, ActuationResult, Actuator

logger = logging.getLogger("nsigii.iot.bridge")

# A trident verifier: Intent → bool (True = consensus)
TridentVerifier = Callable[[Intent], bool]


class PolicyBridge:
    """
    Bridges IoT sensor readings to the NSIGII trident pipeline.

    When a reading arrives:
    1. Wrap it in an Intent under the specified pillar.
    2. Submit the Intent to the trident verifier.
    3. If consensus is reached, forward the actuation command.
    4. If dissent, block actuation and log the rejection.

    Parameters
    ----------
    trident_verifier : A callable that accepts an Intent and returns
                       True (consensus) or False (dissent).
    pillar           : The NSIGII pillar to attach to sensing intents.
    actuators        : Dict of actuator_id → Actuator.
    """

    def __init__(
        self,
        trident_verifier : TridentVerifier,
        pillar           : NSIGIIPillar = NSIGIIPillar.NEVER_A_TOY,
        actuators        : Optional[Dict[str, Actuator]] = None,
    ):
        self._verifier  = trident_verifier
        self._pillar    = pillar
        self._actuators = actuators or {}
        logger.info(
            f"[PolicyBridge] Initialised pillar={pillar.value}"
        )

    def register_actuator(self, actuator: Actuator) -> None:
        self._actuators[actuator.actuator_id] = actuator

    def handle(
        self,
        reading : SensorReading,
        command : ActuationCommand,
    ) -> Optional[ActuationResult]:
        """
        Gate an actuation command through the trident.

        Parameters
        ----------
        reading : The sensor reading that triggered the command.
        command : The actuation command to conditionally execute.

        Returns
        -------
        ActuationResult if trident consensus is reached, None otherwise.
        """
        intent = Intent(
            action  = f"iot.{reading.sensor_type.name.lower()}.actuation",
            pillar  = self._pillar,
            channel = TridentChannel.TRANSMITTER,
            payload = {
                "sensor_id"   : reading.sensor_id,
                "sensor_value": reading.value,
                "sensor_unit" : reading.unit,
                "actuator_id" : command.actuator_id,
                "action"      : command.action,
                "parameter"   : command.parameter,
            },
        )

        consensus = self._verifier(intent)

        if not consensus:
            logger.warning(
                f"[PolicyBridge] BLOCKED — trident dissent for "
                f"actuation={command.action!r} on {command.actuator_id!r}"
            )
            return None

        actuator = self._actuators.get(command.actuator_id)
        if actuator is None:
            logger.error(
                f"[PolicyBridge] No actuator {command.actuator_id!r} registered"
            )
            return None

        result = actuator.execute(command)
        logger.info(
            f"[PolicyBridge] Actuation executed: {result!r}"
        )
        return result
