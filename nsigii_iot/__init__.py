"""
nsigii-iot
==========
IoT Sensing & Actuation Layer for NSIGII.

Maps the IoT architecture from NSIGII_NotA into structured Python objects.
The five layers (Sensing → Gateway → Edge → Cloud → Application) are
each represented as a distinct component class. A PolicyBridge connects
the IoT layer to the NSIGII trident, ensuring every device action is
governed by the three pillars.

Layers
------
Sensing     — sensors read physical world (temperature, motion, light …)
Gateway     — Wi-Fi / Bluetooth bridge aggregates sensor data
Edge        — on-device inference, pre-processing, actuation decisions
Cloud       — storage, bulk analysis, human dashboard
Application — the UI / API layer "pretending you're in control" (NSIGII_NotA)

Components
----------
- Sensor         : Abstract sensor (read() returns a reading)
- Actuator       : Abstract actuator (act() performs a physical action)
- Gateway        : Aggregates sensor readings, applies local policy
- EdgeNode       : On-the-fly decision node
- PolicyBridge   : Connects IoT events to the NSIGII trident pipeline
"""

from nsigii_iot.sensor import Sensor, SensorReading, SensorType
from nsigii_iot.actuator import Actuator, ActuationCommand, ActuationResult
from nsigii_iot.gateway import IoTGateway
from nsigii_iot.edge import EdgeNode
from nsigii_iot.bridge import PolicyBridge

__version__ = "0.1.0"
__all__ = [
    "Sensor", "SensorReading", "SensorType",
    "Actuator", "ActuationCommand", "ActuationResult",
    "IoTGateway",
    "EdgeNode",
    "PolicyBridge",
]
