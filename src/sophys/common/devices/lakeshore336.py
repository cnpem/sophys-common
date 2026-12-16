from typing import Literal  # numpydoc ignore=GL08

from ophyd import (
    Component,
    Device,
    EpicsSignalRO,
    FormattedComponent,
)
from ophyd.pv_positioner import PVPositionerIsClose

from ..utils.signals import EpicsSignalWithDotRBV


class Lakeshore336LoopControl(PVPositionerIsClose):
    """
    Temperature loop control for a Lakeshore 336.

    Parameters
    ----------
    prefix : str
        The prefix for the EPICS PVs.
    loop_number : int
        The loop number (1 or 2).
    settle_time : float, optional
        The time to wait for the temperature to settle after a setpoint change, in seconds.
    **kwargs : dict
        Additional keyword arguments to pass to the parent class.
    """

    setpoint = FormattedComponent(
        EpicsSignalWithDotRBV,
        "{prefix}TEMP{loop_number}:SP",
    )

    readback = FormattedComponent(
        EpicsSignalRO,
        "{prefix}TEMP{loop_number}",
        kind="hinted",
    )

    atol = 1  # in Kelvin

    heater = FormattedComponent(
        EpicsSignalRO,
        "{prefix}HEATER{loop_number}:OUTPUT",
        kind="normal",
    )

    heater_range = FormattedComponent(
        EpicsSignalWithDotRBV,
        "{prefix}HEATER{loop_number}:RANGE:SP",
        string=True,
        kind="config",
    )

    pid_P = FormattedComponent(
        EpicsSignalWithDotRBV,
        "{prefix}P{loop_number}:SP",
        kind="config",
    )

    pid_I = FormattedComponent(
        EpicsSignalWithDotRBV,
        "{prefix}I{loop_number}:SP",
        kind="config",
    )

    pid_D = FormattedComponent(
        EpicsSignalWithDotRBV,
        "{prefix}D{loop_number}:SP",
        kind="config",
    )

    ramp_rate = FormattedComponent(
        EpicsSignalWithDotRBV,
        "{prefix}RAMP_RATE{loop_number}:SP",
        kind="config",
    )

    ramp_on = FormattedComponent(
        EpicsSignalWithDotRBV,
        "{prefix}RAMP_ON{loop_number}:SP",
        kind="config",
    )

    control = FormattedComponent(
        EpicsSignalWithDotRBV,
        "{prefix}CTRL_IN{loop_number}:SP",
        kind="config",
    )

    manual_out = FormattedComponent(
        EpicsSignalWithDotRBV,
        "{prefix}MANUAL_OUT{loop_number}:SP",
        kind="config",
    )

    mode = FormattedComponent(
        EpicsSignalWithDotRBV,
        "{prefix}OUT_MODE{loop_number}:SP",
        kind="config",
    )

    def __init__(
        self,
        prefix: str,
        loop_number: Literal[1, 2],
        settle_time: float = 0.0,
        **kwargs,
    ):
        """
        Initialize the Lakeshore336LoopControl device.

        Parameters
        ----------
        prefix : str
            The prefix for the EPICS PVs.
        loop_number : int
            The loop number (1 or 2).
        settle_time : float, optional
            The time to wait for the temperature to settle after a setpoint change, in seconds.
        **kwargs : dict
            Additional keyword arguments to pass to the parent class.
        """

        self.loop_number = loop_number
        self._paused_setpoint: float | None = None

        super().__init__(prefix=prefix, settle_time=settle_time, **kwargs)


class Lakeshore336(Device):
    """Lakeshore336 temperature controller ophyd device."""

    loop1 = Component(Lakeshore336LoopControl, "", loop_number=1)
    loop2 = Component(Lakeshore336LoopControl, "", loop_number=2)
