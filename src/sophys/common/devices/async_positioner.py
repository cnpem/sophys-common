# numpydoc ignore=GL08
from typing import cast
from dataclasses import dataclass
import functools

import numpy as np

from ophyd_async.core import (
    SignalR,
    SignalW,
    SignalRW,
    StandardReadable,
    MovableLogic,
    set_and_wait_for_other_value,
    TimeoutCalculator,
    StandardMovable,
    TriggerableCommand,
    set_and_wait_for_value,
    Ignore,
)


@dataclass
class PositionerMovableLogic(MovableLogic[float]):
    """Business logic for the positioner implementation."""

    actuate: SignalW[float] | None
    actuate_value: float

    done: SignalR[float] | None
    done_value: float

    atol: float
    rtol: float

    stop_: TriggerableCommand | None

    @property
    def done_signal_to_check(self) -> SignalR[float]:
        """Signal to check for movement completeness."""
        return self.done if self.done is not None else self.readback

    async def ensure_stopped(self) -> None:
        """Stop the motor, which stops as soon as `stop_` has processed."""
        if self.stop_ is not None:
            await self.stop_.trigger()

    async def move(
        self, new_position: float, timeout: TimeoutCalculator
    ) -> None:  # numpydoc ignore=GL08
        self._target_position = new_position

        if self.actuate is not None:
            await set_and_wait_for_value(
                self.setpoint,
                new_position,
                set_timeout=timeout(),
            )
            await set_and_wait_for_other_value(
                self.actuate,
                self.actuate_value,
                self.done_signal_to_check,
                self._is_movement_done,
                timeout=timeout(),
            )
        else:
            await set_and_wait_for_other_value(
                self.setpoint,
                new_position,
                self.done_signal_to_check,
                self._is_movement_done,
                timeout=timeout(),
            )

    def _is_movement_done(self, current_value: float) -> bool:
        if self.done is not None:
            return current_value == self.done_value

        return bool(
            np.isclose(
                current_value, self._target_position, atol=self.atol, rtol=self.rtol
            )
        )


class BasePositioner(StandardReadable, StandardMovable[float]):
    """
    Base class for a positioner device in ophyd-async.

    This works similarly to the PVPositioner* devices in regular ophyd.
    """

    readback: SignalR[float]
    setpoint: SignalRW[float]

    actuate: SignalW[float] | Ignore | None = None
    actuate_value: float = 1.0

    done: SignalR[float] | Ignore | None = None
    done_value: float = 1.0

    atol: float = 1.0e-8
    rtol: float = 1.0e-5

    stop_: TriggerableCommand | Ignore | None = None

    def set_name(
        self, name: str, *, child_name_separator: str | None = None
    ) -> None:  # numpydoc ignore=GL08
        super().set_name(name, child_name_separator=child_name_separator)

        self.readback.set_name(name)

    @functools.cached_property
    def logic(self) -> MovableLogic:  # numpydoc ignore=GL08
        return PositionerMovableLogic(
            readback=self.readback,
            setpoint=self.setpoint,
            actuate=cast(SignalW[float] | None, self.actuate),
            actuate_value=self.actuate_value,
            done=cast(SignalR[float] | None, self.done),
            done_value=self.done_value,
            atol=self.atol,
            rtol=self.rtol,
            stop_=cast(TriggerableCommand | None, self.stop_),
        )
