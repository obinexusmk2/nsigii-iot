"""
nsigii_iot.actuator
===================
Actuator — abstract IoT actuator that converts decisions into actions.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Optional
import time
import logging

logger = logging.getLogger("nsigii.iot.actuator")


@dataclass
class ActuationCommand:
    """
    A command sent to an actuator.

    Attributes
    ----------
    actuator_id : Target actuator.
    action      : Named action to perform (e.g. "turn_on", "set_value").
    parameter   : Optional parameter for the action (e.g. temperature target).
    source      : Component that issued the command.
    timestamp   : Unix time of command creation.
    """
    actuator_id : str
    action      : str
    parameter   : Optional[Any]  = None
    source      : str            = "unknown"
    timestamp   : float          = field(default_factory=time.time)

    def __repr__(self) -> str:
        return (
            f"<ActuationCommand actuator={self.actuator_id!r} "
            f"action={self.action!r} param={self.parameter!r}>"
        )


@dataclass
class ActuationResult:
    """Result of executing an ActuationCommand."""
    command   : ActuationCommand
    success   : bool
    message   : str = ""
    timestamp : float = field(default_factory=time.time)

    def __repr__(self) -> str:
        status = "OK" if self.success else "FAIL"
        return (
            f"<ActuationResult [{status}] "
            f"actuator={self.command.actuator_id!r} "
            f"action={self.command.action!r}>"
        )


class Actuator(ABC):
    """
    Abstract base class for all NSIGII IoT actuators.

    Subclass and implement act() to create a concrete actuator.
    """

    def __init__(self, actuator_id: str, description: str = ""):
        self.actuator_id = actuator_id
        self.description = description
        self._log: list[ActuationResult] = []
        logger.info(
            f"[Actuator] Initialised actuator_id={actuator_id!r}"
        )

    @abstractmethod
    def act(self, command: ActuationCommand) -> ActuationResult:
        """Execute the command and return an ActuationResult."""

    def execute(self, command: ActuationCommand) -> ActuationResult:
        """Execute and record the result."""
        result = self.act(command)
        self._log.append(result)
        log_fn = logger.info if result.success else logger.error
        log_fn(f"[Actuator:{self.actuator_id}] {result!r}")
        return result

    @property
    def action_log(self) -> list[ActuationResult]:
        return list(self._log)


class MockActuator(Actuator):
    """A mock actuator that always succeeds — for testing."""

    def act(self, command: ActuationCommand) -> ActuationResult:
        return ActuationResult(
            command=command,
            success=True,
            message=f"Mock actuator {self.actuator_id!r} executed {command.action!r}",
        )
