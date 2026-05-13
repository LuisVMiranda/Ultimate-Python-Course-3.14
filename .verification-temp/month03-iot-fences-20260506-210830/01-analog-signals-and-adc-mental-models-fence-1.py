from dataclasses import dataclass


@dataclass(frozen=True)
class AnalogSample:
    sample: int
    sensor_name: str
    raw_count: int
    adc_bits: int


def adc_max_count(adc_bits: int) -> int:
    if adc_bits < 1:
        raise ValueError("adc_bits must be positive")
    return (2**adc_bits) - 1


def validate_sample(sample: AnalogSample) -> str:
    max_count = adc_max_count(sample.adc_bits)
    if not sample.sensor_name:
        return "missing-sensor-name"
    if sample.raw_count < 0:
        return "below-range"
    if sample.raw_count > max_count:
        return "above-range"
    return "ok"


samples = [
    AnalogSample(1, "sim-temp-01", 210, 10),
    AnalogSample(2, "sim-temp-01", 1040, 10),
    AnalogSample(3, "sim-temp-01", -3, 10),
]

for item in samples:
    print(item.sample, validate_sample(item))