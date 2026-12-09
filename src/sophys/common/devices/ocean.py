# numpydoc ignore=GL08

from sophys.common.utils.status import PremadeStatus
from ophyd.status import SubscriptionStatus
from enum import IntEnum
from ophyd import Component, Device, EpicsSignal, EpicsSignalRO, PVPositionerIsClose
from ophyd.areadetector import CamBase, DetectorBase, EpicsSignalWithRBV, ImagePlugin


class _OceanInterestRegion(Device):
    waveform = Component(EpicsSignal, "", lazy=True)
    luminescence = Component(EpicsSignal, ":Luminescence", lazy=True, kind="hinted")
    upper_limit = Component(EpicsSignal, ":UpperLimit", lazy=True)
    lower_limit = Component(EpicsSignal, ":LowerLimit", lazy=True)


class _OceanIntegrationTime(Device):
    resolution = Component(EpicsSignal, "Resolution", lazy=True, string=True)
    driver_low = Component(EpicsSignal, "Value:DRVL", lazy=True)
    driver_high = Component(EpicsSignal, "Value:DRVH", lazy=True)
    value = Component(EpicsSignal, "Value", lazy=True)
    calc = Component(EpicsSignal, "Calc", lazy=True)


class _OceanDetectorTemperature(PVPositionerIsClose):
    readback = Component(EpicsSignalRO, "", lazy=True)
    setpoint = Component(EpicsSignal, ":SetPoint", lazy=True)
    actuate_value = Component(EpicsSignalRO, ":SetPoint:fbk", lazy=True)


class OceanOpticsSpectrometer(Device):  # numpydoc ignore=PR01
    """Spectrometer device for the Omnidriver-based IOC (Windows only)."""

    index = Component(EpicsSignal, "SetIndex", lazy=True)
    channel = Component(EpicsSignal, "SetChannel", lazy=True)
    integration = Component(EpicsSignal, "SetIntegration", lazy=True)
    averages = Component(EpicsSignal, "SetAverages", lazy=True)
    boxcar = Component(EpicsSignal, "SetBoxcar", lazy=True)

    spectra = Component(EpicsSignalRO, "Spectra", lazy=True)
    dark_corrected_spectra = Component(EpicsSignalRO, "DarkCorrectedSpectra", lazy=True)
    processed_spectra = Component(EpicsSignalRO, "Spectra:Processed", lazy=True)
    spectra_axis = Component(EpicsSignalRO, "SpectraAxis", lazy=True)

    electrical_dark = Component(EpicsSignal, "ElectricalDark", lazy=True, string=True)
    dark_spectrum = Component(EpicsSignalRO, "GetDarkSpectrum", lazy=True, string=True)
    external_trigger_mode = Component(
        EpicsSignal, "ExternalTriggerMode", lazy=True, string=True
    )
    set_external_trigger_mode = Component(
        EpicsSignal, "ExternalTriggerMode:Set", lazy=True
    )
    strobe = Component(EpicsSignal, "SetStrobe", lazy=True)
    total_luminescence = Component(
        EpicsSignal, "TotalLuminescence", lazy=True, kind="hinted"
    )
    acquisition_mode = Component(EpicsSignal, "AcquisitionMode", lazy=True, string=True)
    acquire = Component(EpicsSignal, "Acquire", lazy=True, string=True)
    acquiring = Component(EpicsSignalRO, "Acquiring", lazy=True, string=True)

    region_full = Component(EpicsSignal, "RegionFull", lazy=True)

    region1 = Component(_OceanInterestRegion, "Region1", lazy=True)
    region2 = Component(_OceanInterestRegion, "Region2", lazy=True)
    region3 = Component(_OceanInterestRegion, "Region3", lazy=True)
    region4 = Component(_OceanInterestRegion, "Region4", lazy=True)
    region5 = Component(_OceanInterestRegion, "Region5", lazy=True)

    integration_time = Component(_OceanIntegrationTime, "IntegrationTime:", lazy=True)

    external_trigger = Component(EpicsSignal, "ExternalTrigger", lazy=True, string=True)
    external_trigger_invert = Component(
        EpicsSignal, "ExternalTrigger:Invert", lazy=True
    )
    progress_bar = Component(EpicsSignal, "ProgressBar", lazy=True)

    file_path = Component(EpicsSignal, "fileDirectory", lazy=True, string=True)
    file_root = Component(EpicsSignal, "fileRoot", lazy=True, string=True)
    file_index = Component(EpicsSignal, "fileIndex", lazy=True, string=True)

    script_path = Component(EpicsSignal, "scriptDirectory", lazy=True, string=True)
    script_name = Component(EpicsSignal, "scriptName", lazy=True, string=True)
    script_status = Component(EpicsSignal, "scriptStatus", lazy=True, string=True)

    det_temperature = Component(_OceanDetectorTemperature, "DetectorTemp", lazy=True)

    def __init__(self, *args, **kwargs):  # numpydoc ignore=GL08
        super().__init__(*args, **kwargs)

        self.lazy_wait_for_connection = False

    def trigger(self):
        """Send a new trigger via Software. Do nothing if not configured for such."""
        if self.external_trigger_mode.get(as_string=True) != "Software":
            return PremadeStatus(success=True)

        def _done_acquisition(*, old_value, value, **kwargs):
            return old_value == 1 and value == 0

        sts = SubscriptionStatus(self.acquiring, _done_acquisition)

        return self.acquire.set(1, timeout=5.0) & sts


class Ocean_OceanDirect_Status(IntEnum):
    """Meaning of each status code from the Ocean's IOC."""

    DISCONNECTED = 0
    OK = 1
    WARNING = 2
    ERROR = 3


class _Ocean_OceanDirect_Cam(CamBase):
    status = Component(EpicsSignalRO, "OverallStatus", string=False, kind="config")
    """Overall device status. See 'Ocean_OceanDirect_Status' for more details."""
    connection_status = Component(EpicsSignalRO, "ConnectionStatus", kind="config")

    delay_time = Component(EpicsSignalWithRBV, "DelayTime", kind="config")
    """Delay time in External Trigger mode."""

    wavelengths = Component(EpicsSignalRO, "Wavelengths", kind="omitted")
    """Waveform of wavelength values, corresponding to the X axis of a spectra."""

    centre_of_mass = Component(EpicsSignalRO, "CentreOfMass", kind="hinted")
    """Spectral COM (Centre Of Mass)"""
    fwhm = Component(EpicsSignalRO, "FwhmVal", kind="hinted")
    """Spectral FWHM (Full Width Half Max)"""

    wavelength_min = Component(EpicsSignal, "WavelengthsMIN", kind="config")
    wavelength_max = Component(EpicsSignal, "WavelengthsMAX", kind="config")
    wavelength_autoscale = Component(EpicsSignal, "WavelengthsAUTOSCALE", kind="config")

    array_data_min = Component(EpicsSignal, "ArrayDataMIN", kind="config")
    array_data_max = Component(EpicsSignal, "ArrayDataMAX", kind="config")
    array_data_autoscale = Component(EpicsSignal, "ArrayDataAUTOSCALE", kind="config")


class OceanOpticsSpectrometer_OceanDirect(DetectorBase):
    """Spectrometer device for the OceanDirect-based IOC with AreaDetector."""

    cam = Component(_Ocean_OceanDirect_Cam, "cam1:")
    image = Component(ImagePlugin, "image1:")
