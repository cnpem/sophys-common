import pytest

from typing import Annotated as A
from unittest.mock import ANY

from ophyd_async.core import (
    DeviceMock,
    default_mock_class,
    set_mock_put_proceeds,
)
from ophyd_async.core import init_devices, set_mock_value, SignalR, SignalRW
from ophyd_async.core import StandardReadableFormat as Format
from ophyd_async.epics.core import EpicsDevice, PvSuffix as Pv, epics_signal_rw
from ophyd_async.testing import (
    StatusWatcher,
    assert_reading,
    assert_value,
    wait_for_pending_wakeups,
)

from sophys.common.devices.async_positioner import BasePositioner


class NoMovableMock(DeviceMock["PositionerTest"]):
    """Mock behaviour that instantly moves readback to setpoint."""

    async def connect(self, device: "PositionerTest") -> None:
        pass


@default_mock_class(NoMovableMock)
class PositionerTest(BasePositioner, EpicsDevice): ...


@pytest.fixture(scope="session", autouse=True)
def skip_if_aioca_not_present():
    pytest.importorskip(
        "aioca",
        reason="Package 'aioca' is not installed, and is required for the ophyd-async tests.",
    )


async def _test_positioner_movement(
    positioner: BasePositioner,
    before_set_func=None,
    after_set_func=None,
    before_end_func=None,
    initial_pos: float = 0.0,
    final_pos: float = 1.0,
):
    if before_set_func is not None:
        await before_set_func()
    s = positioner.set(final_pos)

    watcher = StatusWatcher(s)
    await watcher.wait_for_call(
        name=positioner.name,
        current=initial_pos,
        initial=initial_pos,
        target=final_pos,
        time_elapsed=ANY,
    )
    await wait_for_pending_wakeups()

    await assert_value(positioner.setpoint, final_pos)
    assert not s.done

    if after_set_func is not None:
        await after_set_func(s)

    set_mock_value(positioner.readback, (final_pos - initial_pos) / 2)
    await watcher.wait_for_call(
        name=positioner.name,
        current=(final_pos - initial_pos) / 2,
        initial=initial_pos,
        target=final_pos,
        time_elapsed=ANY,
    )

    # Make it almost get there and check that it completes
    set_mock_value(positioner.readback, final_pos - 1e-9)
    await wait_for_pending_wakeups()

    if before_end_func is not None:
        await before_end_func(s)
        await wait_for_pending_wakeups()

    set_mock_put_proceeds(positioner.setpoint, True)
    assert s.done
    assert s.success


class _SimpleMockPositioner(PositionerTest):
    readback: A[SignalR[float], Pv("Readback"), Format.HINTED_SIGNAL]
    setpoint: A[SignalRW[float], Pv("Setpoint")]


@pytest.fixture
async def simple_mock_positioner():
    async with init_devices(mock=True):
        simple_mock_positioner = _SimpleMockPositioner("PV:TEST:")

    set_mock_value(simple_mock_positioner.readback, 0.0)
    set_mock_value(simple_mock_positioner.setpoint, 0.0)

    yield simple_mock_positioner


async def test_simple_positioner(simple_mock_positioner):
    set_mock_value(simple_mock_positioner.readback, 0.5)
    await assert_value(simple_mock_positioner.readback, 0.5)
    await assert_reading(
        simple_mock_positioner,
        {
            "simple_mock_positioner": {
                "value": 0.5,
                "timestamp": ANY,
                "alarm_severity": 0,
            }
        },
    )

    set_mock_value(simple_mock_positioner.readback, 0.0)
    await assert_value(simple_mock_positioner.readback, 0.0)
    await assert_reading(
        simple_mock_positioner,
        {
            "simple_mock_positioner": {
                "value": 0.0,
                "timestamp": ANY,
                "alarm_severity": 0,
            }
        },
    )

    await _test_positioner_movement(simple_mock_positioner)


class _MockPositionerWithActuator(PositionerTest):
    readback: A[SignalR[float], Pv("Readback"), Format.HINTED_SIGNAL]
    setpoint: A[SignalRW[float], Pv("Setpoint")]

    actuate_value = 2.5

    def __init__(self, prefix: str, name: str = ""):
        super().__init__(prefix=prefix, name=name)

        self.actuate = epics_signal_rw(float, "Actuate")


@pytest.fixture
async def mock_positioner_with_actuator():
    async with init_devices(mock=True):
        mock_positioner_with_actuator = _MockPositionerWithActuator("PV:TEST:")

    set_mock_value(mock_positioner_with_actuator.readback, 0.0)
    set_mock_value(mock_positioner_with_actuator.setpoint, 0.0)

    yield mock_positioner_with_actuator


async def test_positioner_with_actuator(mock_positioner_with_actuator):
    async def before_set_func():
        await assert_value(mock_positioner_with_actuator.actuate, 0.0)

    async def after_set_func(s):
        await assert_value(
            mock_positioner_with_actuator.actuate,
            mock_positioner_with_actuator.actuate_value,
        )

    await _test_positioner_movement(
        mock_positioner_with_actuator, before_set_func, after_set_func
    )


class _MockPositionerWithDone(PositionerTest):
    readback: A[SignalR[float], Pv("Readback"), Format.HINTED_SIGNAL]
    setpoint: A[SignalRW[float], Pv("Setpoint")]

    done_value = 1.5

    def __init__(self, prefix: str, name: str = ""):
        super().__init__(prefix=prefix, name=name)

        self.done = epics_signal_rw(float, "Done")


@pytest.fixture
async def mock_positioner_with_done():
    async with init_devices(mock=True):
        mock_positioner_with_done = _MockPositionerWithDone("PV:TEST:")

    set_mock_value(mock_positioner_with_done.readback, 0.0)
    set_mock_value(mock_positioner_with_done.setpoint, 0.0)

    yield mock_positioner_with_done


async def test_positioner_with_done(mock_positioner_with_done):
    async def before_set_func():
        await assert_value(mock_positioner_with_done.done, 0.0)

    async def before_end_func(s):
        assert not s.done

        set_mock_value(
            mock_positioner_with_done.done, mock_positioner_with_done.done_value
        )

    await _test_positioner_movement(
        mock_positioner_with_done, before_set_func, None, before_end_func
    )

    await assert_value(
        mock_positioner_with_done.done, mock_positioner_with_done.done_value
    )
