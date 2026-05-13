from dataclasses import dataclass


@dataclass(frozen=True)
class AnalogSample:
    raw_count: int
    adc_bits: int = 10
    reference_voltage: float = 3.3


def max_count(adc_bits: int) -> int:
    if adc_bits < 1:
        raise ValueError("adc_bits must be positive")
    return (2**adc_bits) - 1


def count_to_voltage(sample: AnalogSample) -> float:
    maximum = max_count(sample.adc_bits)
    if not 0 <= sample.raw_count <= maximum:
        raise ValueError("raw_count is outside the ADC range")
    if sample.reference_voltage <= 0:
        raise ValueError("reference_voltage must be positive")
    return round((sample.raw_count / maximum) * sample.reference_voltage, 4)


def voltage_to_celsius(voltage: float) -> float:
    if voltage < 0:
        raise ValueError("voltage cannot be negative")
    return round((voltage - 0.5) / 0.01, 2)


for raw in [155, 217, 279]:
    sample = AnalogSample(raw_count=raw)
    voltage = count_to_voltage(sample)
    print(raw, voltage, voltage_to_celsius(voltage))