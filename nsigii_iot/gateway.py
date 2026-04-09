"""
nsigii_iot.gateway
==================
IoTGateway — aggregates sensor readings and applies local policy.
"""

from __future__ import annotations
from typing import Dict, List, Optional
import logging

from nsigii_iot.sensor import Sensor, SensorReading

logger = logging.getLogger("nsigii.iot.gateway")


class IoTGateway:
    """
    Aggregates readings from multiple sensors and batches them
    for forwarding to the Edge or Cloud layer.

    A gateway can apply a simple threshold filter before forwarding
    (basic local policy — more complex policy is handled by PolicyBridge).

    Parameters
    ----------
    gateway_id  : Unique identifier for this gateway.
    protocol    : Communication protocol label (e.g. "Wi-Fi", "BLE", "LoRa").
    """

    def __init__(self, gateway_id: str, protocol: str = "Wi-Fi"):
        self.gateway_id = gateway_id
        self.protocol   = protocol
        self._sensors: Dict[str, Sensor] = {}
        self._buffer: List[SensorReading] = []
        logger.info(
            f"[IoTGateway] Initialised gateway_id={gateway_id!r} "
            f"protocol={protocol!r}"
        )

    def register_sensor(self, sensor: Sensor) -> None:
        self._sensors[sensor.sensor_id] = sensor
        logger.info(
            f"[IoTGateway:{self.gateway_id}] Registered sensor "
            f"{sensor.sensor_id!r} ({sensor.sensor_type.name})"
        )

    def poll(self) -> List[SensorReading]:
        """Poll all registered sensors and buffer their readings."""
        readings: List[SensorReading] = []
        for sensor in self._sensors.values():
            reading = sensor.sample()
            self._buffer.append(reading)
            readings.append(reading)
        logger.debug(
            f"[IoTGateway:{self.gateway_id}] Polled {len(readings)} sensors"
        )
        return readings

    def flush(self) -> List[SensorReading]:
        """Return and clear the internal reading buffer."""
        batch = list(self._buffer)
        self._buffer.clear()
        logger.info(
            f"[IoTGateway:{self.gateway_id}] Flushed {len(batch)} readings"
        )
        return batch

    @property
    def sensor_count(self) -> int:
        return len(self._sensors)

    @property
    def buffer_size(self) -> int:
        return len(self._buffer)
