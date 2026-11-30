from enum import Enum  # numpydoc ignore=GL08

from ophyd import Component, Device, EpicsSignal

SR570_SCALES = [
    "1pA/V",
    "2pA/V",
    "5pA/V",
    "10pA/V",
    "20pA/V",
    "50pA/V",
    "100pA/V",
    "200pA/V",
    "500pA/V",
    "1nA/V",
    "2nA/V",
    "5nA/V",
    "10nA/V",
    "20nA/V",
    "50nA/V",
    "100nA/V",
    "200nA/V",
    "500nA/V",
    "1uA/V",
    "2uA/V",
    "5uA/V",
    "10uA/V",
    "20uA/V",
    "50uA/V",
    "100uA/V",
    "200uA/V",
    "500uA/V",
]


class GainUnits(int, Enum):
    """Gain units for the SR570 pre-amplifier."""

    pA_V = 0
    nA_V = 1
    uA_V = 2
    mA_V = 3


class GainModes(str, Enum):
    """Gain modes for the SR570 pre-amplifier."""

    HIGH_BW = "HIGH BW"
    LOW_NOISE = "LOW NOISE"
    LOW_DRIFT = "LOW DRIFT"


class FilterMode(int, Enum):
    """Filter modes for the SR570 pre-amplifier."""

    NO_FILTER = 0
    HIGHPASS_6_DB = 1
    HIGHPASS_12_DB = 2
    BANDPASS_6_DB = 3
    LOWPASS_6_DB = 4
    LOWPASS_12_DB = 5


class LowPassFrequency(int, Enum):
    """Low pass frequency for the SR570 pre-amplifier."""

    HZ_0_03 = 0
    HZ_0_1 = 1
    HZ_0_3 = 2
    HZ_1 = 3
    HZ_3 = 4
    HZ_10 = 5
    HZ_30 = 6
    HZ_100 = 7
    HZ_300 = 8
    KHZ_1 = 9
    KHZ_3 = 10
    KHZ_10 = 11
    KHZ_30 = 12
    KHZ_100 = 13
    KHZ_300 = 14
    MHZ_1 = 15


class HighPassFrequency(int, Enum):
    """High pass frequency for the SR570 pre-amplifier."""

    HZ_0_03 = 0
    HZ_0_1 = 1
    HZ_0_3 = 2
    HZ_1 = 3
    HZ_3 = 4
    HZ_10 = 5
    HZ_30 = 6
    HZ_100 = 7
    HZ_300 = 8
    KHZ_1 = 9
    KHZ_3 = 10
    KHZ_10 = 11


class SR570(Device):
    """Stanford SR570 pre-amplifier ophyd device."""

    sensitivity_value = Component(EpicsSignal, "sens_num", kind="config", string=True)
    sensitivity_unit = Component(EpicsSignal, "sens_unit", kind="config", string=True)

    offset_on = Component(EpicsSignal, "offset_on", kind="config", string=True)
    offset_sign = Component(EpicsSignal, "offset_sign", kind="config", string=True)
    offset_value = Component(EpicsSignal, "offset_num", kind="config", string=True)
    offset_unit = Component(EpicsSignal, "offset_unit", kind="config", string=True)
    offset_fine = Component(EpicsSignal, "off_u_put", kind="config", string=True)
    offset_cal = Component(EpicsSignal, "offset_cal", kind="config", string=True)

    set_all = Component(EpicsSignal, "init.PROC", kind="config")

    bias_value = Component(EpicsSignal, "bias_put", kind="config", string=True)
    bias_on = Component(EpicsSignal, "bias_on", kind="config", string=True)

    filter_type = Component(EpicsSignal, "filter_type", kind="config", string=True)
    filter_lowpass = Component(EpicsSignal, "low_freq", kind="config", string=True)
    filter_highpass = Component(EpicsSignal, "high_freq", kind="config", string=True)

    gain_mode = Component(EpicsSignal, "gain_mode", kind="config", string=True)
    invert = Component(EpicsSignal, "invert_on", kind="config", string=True)
    blank = Component(EpicsSignal, "blank_on", kind="config", string=True)
