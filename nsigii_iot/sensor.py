"""
nsigii_iot.sensor
=================
Sensor — abstract IoT sensor with typed readings.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Optional
import time
import logging

logger = logging.getLogger("nsigii.iot.sensor")


class SensorType(Enum):
    """Canonical sensor types supported by NSIGII IoT."""
    TEMPERATURE = auto()
    MOTION      = auto()
    LIGHT       = auto()
    GAS         = auto()
    HUMIDITY    = auto()
    PRESSURE    = auto()
    SOUND       = auto()
    CUSTOM      = auto()


@dataclass
class SensorReading:
    """
    A single reading from a sensor.

    Attributes
    ----------
    sensor_id   : Identifier of the originating sensor.
    sensor_type : Type of physical measurement.
    value       : The measured value (numeric or structured).
    unit        : Unit of measurement (e.g. "°C", "lux", "ppm").
    timestamp   : Unix time of the reading.
    quality     : Signal quality 0.0–1.0 (1.0 = perfect).
    """
    sensor_id   : str
    sensor_type : SensorType
    value       : Any
    unit        : str  = ""
    timestamp   : float = field(default_factory=time.time)
    quality     : float = 1.0

    def __repr__(self) -> str:
        return (
            f"<SensorReading id={self.sensor_id!r} "
            f"type={self.sensor_type.name} "
            f"value={self.value}{self.unit} "
            f"q={self.quality:.2f}>"
        )


class Sensor(ABC):
    """
    Abstract base class for all NSIGII IoT sensors.

    Subclass and implement read() to create a concrete sensor.
    """

    def __init__(self, sensor_id: str, sensor_type: SensorType, unit: str = ""):
        self.sensor_id   = sensor_id
        self.sensor_type = sensor_type
        self.unit        = unit
        self._readings: list[SensorReading] = []
        logger.info(
            f"[Sensor] Initialised sensor_id={sensor_id!r} "
            f"type={sensor_type.name}"
        )

    @abstractmethod
    def read(self) -> SensorReading:
        """Take a reading and return a SensorReading."""

    def sample(self) -> SensorReading:
        """Take a reading and store it in the internal buffer."""
        reading = self.read()
        self._readings.append(reading)
        logger.debug(f"[Sensor:{self.sensor_id}] {reading!r}")
        return reading

    @property
    def last_reading(self) -> Optional[SensorReading]:
        return self._readings[-1] if self._readings else None

    @property
    def reading_count(self) -> int:
        return len(self._readings)


class MockSensor(Sensor):
    """
    A configurable mock sensor for testing and simulation.

    Parameters
    ----------
    fixed_value : The value to return on every read().
    """

    def __init__(
        self,
        sensor_id   : str,
        sensor_type : SensorType,
        fixed_value : Any   = 0,
        unit        : str   = "",
    ):
        super().__init__(sensor_id, sensor_type, unit)
        self._value = fixed_value

    def read(self) -> SensorReading:
        return SensorReading(
            sensor_id   = self.sensor_id,
            sensor_type = self.sensor_type,
            value       = self._value,
            unit        = self.unit,
        )
