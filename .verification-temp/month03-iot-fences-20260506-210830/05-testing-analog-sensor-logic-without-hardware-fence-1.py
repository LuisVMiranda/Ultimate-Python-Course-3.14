import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class AnalogSample:
    raw_count: int
    adc_bits: int = 10
    reference_voltage: float = 3.3


def count_to_voltage(sample: AnalogSample) -> float:
    maximum = (2**sample.adc_bits) - 1
    if not 0 <= sample.raw_count <= maximum:
        raise ValueError("raw_count is outside the ADC range")
    return (sample.raw_count / maximum) * sample.reference_voltage


def voltage_to_celsius(voltage: float) -> float:
    return (voltage - 0.5) / 0.01


def classify(celsius: float) -> str:
    if celsius < -40 or celsius > 85:
        return "invalid"
    if celsius <= 5:
        return "cold-alert"
    if celsius >= 30:
        return "hot-alert"
    return "ok"


class AnalogLogicTests(unittest.TestCase):
    def test_zero_count_converts_to_zero_volts(self) -> None:
        self.assertEqual(count_to_voltage(AnalogSample(0)), 0.0)

    def test_count_above_range_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            count_to_voltage(AnalogSample(1024))

    def test_known_voltage_converts_to_temperature(self) -> None:
        self.assertAlmostEqual(voltage_to_celsius(0.75), 25.0)

    def test_threshold_classification(self) -> None:
        self.assertEqual(classify(4.0), "cold-alert")
        self.assertEqual(classify(22.0), "ok")
        self.assertEqual(classify(31.0), "hot-alert")
        self.assertEqual(classify(120.0), "invalid")


if __name__ == "__main__":
    unittest.main()