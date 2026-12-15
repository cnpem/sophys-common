from enum import Enum  # numpydoc ignore=GL08

from ophyd import Component, Device, EpicsSignal, EpicsSignalRO


# Enums classes
class TimeConstantMultiplier(int, Enum):
    """Time Constant Multipliers values for the SR830 amplifier."""

    TIME_1 = 1
    TIME_3 = 3


class TimeConstantDecade(str, Enum):
    """Time Constant Decades for the SR830 amplifier."""

    X_1 = "x1"
    X_10 = "x10"
    X_100 = "x100"


class TimeConstantMagnitude(str, Enum):
    """Time Constant Magnitude for the SR830 amplifier."""

    US = "us"
    MS = "ms"
    KS = "ks"
    S = "s"


class LPFilterMode(str, Enum):
    """LPFilter Modes for the SR830 amplifier."""

    DB_OCT_6 = "6 dB/oct"
    DB_OCT_12 = "12 dB/oct"
    DB_OCT_18 = "18 dB/oct"
    DB_OCT_24 = "24 dB/oct"


class SensitivityMultiplier(int, Enum):
    """Sensitivity Multipliers values for the SR830 amplifier."""

    TIME_1 = 1
    TIME_2 = 2
    TIME_5 = 5


class SensitivityDecade(str, Enum):
    """Sensitivity Decades for the SR830 amplifier."""

    X_1 = "x1"
    X_10 = "x10"
    X_100 = "x100"


class SensitivityMagnitude(str, Enum):
    """Sensitivity Magnitude for the SR830 amplifier."""

    NV_FA = "nv/fA"
    UV_PA = "uV/pA"
    MV_NA = "mV/nA"
    V_UA = "V/uA"


class ReserveMode(str, Enum):
    """Reserve mode for the SR830 amplifier."""

    HIGH_RESERVE = "High Reserve"
    NORMAL = "Normal"
    LOW_NOISE = "Low Noise"


class NotchFilterMode(str, Enum):
    """Notch Filter modes for the SR830 amplifier."""

    NONE_MODE = "None"
    LINE = "Line"
    LINE_2X = "2x Line"
    BOTH = "Both"


class DisplayModeChannelOne(str, Enum):
    """Display modes for the SR830 amplifier channel one."""

    X = "X"
    R = "R"
    XNOISE = "Xnoise"
    AUXIN1 = "AuxIn1"
    AUXIN2 = "AuxIn2"


class RatioModeChannelOne(str, Enum):
    """Ratio modes for the SR830 amplifier channel one."""

    NONE_MODE = "None"
    AUXIN1 = "AuxIn1"
    AUXIN2 = "AuxIn2"


class ExpandModeChannelOne(str, Enum):
    """Expand modes for the SR830 amplifier channel one."""

    NONE_MODE = "None"
    X_10 = "x10"
    X_100 = "x100"


class OutputChannelOne(str, Enum):
    """Output value for the SR830 amplifier channel one."""

    DISP = "Disp"
    X = "X"


class DisplayModeChannelTwo(str, Enum):
    """Display modes for the SR830 amplifier channel two."""

    Y = "Y"
    THETA = "Theta"
    YNOISE = "Ynoise"
    AUXIN3 = "AuxIn3"
    AUXIN4 = "AuxIn4"


class RatioModeChannelTwo(str, Enum):
    """Ratio modes for the SR830 amplifier channel two."""

    NONE_MODE = "None"
    AUXIN3 = "AuxIn3"
    AUXIN4 = "AuxIn4"


class ExpandModeChannelTwo(str, Enum):
    """Expand modes for the SR830 amplifier channel two."""

    NONE_MODE = "None"
    X_10 = "x10"
    X_100 = "x100"


class OutputChannelTwo(str, Enum):
    """Output value for the SR830 amplifier channel two."""

    DISP = "Disp"
    Y = "Y"


class ReadValuesRate(str, Enum):
    """SR830 amplifier reading rate."""

    SECOND_DOT_ONE = ".1 second"
    SECOND_DOT_TWO = ".2 second"
    SECOND_DOT_FIVE = ".5 second"

    SECOND_ONE = "1 second"
    SECOND_TWO = "2 second"
    SECOND_FIVE = "5 second"
    SECOND_TEN = "10 second"

    IO_INTR = "I/O Intr"
    EVENT = "Event"
    PASSIVE = "Passive"


class SR830(Device):
    """Stanford SR830 lock-in amplifier ophyd device."""

    # Time Constant Control
    time_constant_multiplier = Component(EpicsSignal, "TC1", kind="config")
    time_constant_decade = Component(EpicsSignal, "TC2", kind="config")
    time_constant_magnitude = Component(EpicsSignal, "TC3", kind="config")

    # Sensitivity Control
    sensitivity_multiplier = Component(EpicsSignal, "Sens1", kind="config")
    sensitivity_decade = Component(EpicsSignal, "Sens2", kind="config")
    sensitivity_magnitude = Component(EpicsSignal, "Sens3", kind="config")

    # Filters
    lp_filter = Component(EpicsSignal, "LPFilter", kind="config")
    notch_filter = Component(EpicsSignal, "NotchFilter", kind="config")
    sync_filter = Component(EpicsSignal, "SyncFilter", kind="config")

    # Reserve
    reserve = Component(EpicsSignal, "ResvCh", kind="config")

    # AUX Output Voltage
    aux_output_ch1 = Component(EpicsSignal, "AuxOutCh1", kind="config")
    aux_output_ch2 = Component(EpicsSignal, "AuxOutCh2", kind="config")
    aux_output_ch3 = Component(EpicsSignal, "AuxOutCh3", kind="config")
    aux_output_ch4 = Component(EpicsSignal, "AuxOutCh4", kind="config")

    # Display
    display_ch1 = Component(EpicsSignal, "DispCh1", kind="config")
    display_ch1_value = Component(EpicsSignalRO, "Disp1", kind="hinted")
    display_ch2 = Component(EpicsSignal, "DispCh2", kind="config")
    display_ch2_value = Component(EpicsSignalRO, "Disp2", kind="hinted")

    # Ratio
    ratio_ch1 = Component(EpicsSignal, "RatioCh1", kind="config")
    ratio_ch2 = Component(EpicsSignal, "RatioCh2", kind="config")

    # Expand
    expand_ch1 = Component(EpicsSignal, "ExpandCh1", kind="config")
    expand_ch2 = Component(EpicsSignal, "ExpandCh2", kind="config")

    # Offset
    offset_ch1 = Component(EpicsSignal, "OffsetCh1", kind="config")
    offset_ch2 = Component(EpicsSignal, "OffsetCh2", kind="config")

    # Output
    output_ch1 = Component(EpicsSignal, "OutputCh1", kind="config")
    output_ch2 = Component(EpicsSignal, "OutputCh2", kind="config")

    # AUTO
    auto_phase = Component(EpicsSignal, "AutoPhas", kind="config")
    auto_gain = Component(EpicsSignal, "AutoGain", kind="config")
    auto_reserve = Component(EpicsSignal, "AutoResv", kind="config")

    # Reference display
    display_ch3 = Component(EpicsSignal, "Disp3Ch", kind="config")
    display_ch3_value = Component(EpicsSignalRO, "REF", kind="hinted")

    # READ
    read_selection = Component(EpicsSignal, "read.SCAN", kind="config")
    read_proc = Component(EpicsSignal, "read.PROC", kind="config")
    read_parameter = Component(EpicsSignal, "SlowRead", kind="config")
