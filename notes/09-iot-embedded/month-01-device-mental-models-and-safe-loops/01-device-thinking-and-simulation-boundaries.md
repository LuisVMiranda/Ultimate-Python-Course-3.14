# Device Thinking and Simulation Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain how Python fits between a sensor, a driver, and application logic.
- Describe why beginners should simulate hardware behavior before touching devices.
- Model a sensor reading with clear data fields.
- Keep device access separate from business decisions.

## 🧠 Layman Explanation

An IoT program is like a careful messenger. One side listens to the physical world through a sensor. The other side writes records, makes decisions, or shows information to people. Good software does not mix all of those jobs into one messy block.

> Key mental model: pretend the device is a replaceable worker at the edge of your program.

## 🌍 Why This Matters

Real devices can be slow, unplugged, noisy, miscalibrated, or unsafe to command. In professional work, teams avoid letting every part of the program depend directly on a specific device. They build a boundary: one small part reads the device, and the rest of the program works with ordinary Python values.

| Layer | Everyday meaning | Professional concern |
|---|---|---|
| Sensor | The part that notices the world | May fail, drift, or disconnect |
| Driver | The adapter that talks to the device | May be platform-specific |
| Reading | A timestamped measurement | Must include units and validation status |
| Decision logic | The rules that decide what to do | Should be testable without hardware |
| Logger | The recorder | Must avoid private or endless data |

## 📚 Concept Walkthrough

A simulation boundary is not pretending hardware does not matter. It is a training and testing layer. You create fake readings that look like real readings so you can learn timing, validation, logging, and alert rules before real pins, wires, batteries, and devices are involved.

Professional IoT code usually keeps these questions separate:

- How do we read the sensor?
- What does a valid reading look like?
- What decision should this reading trigger?
- Where should this record be stored?
- How can this be tested without plugging in hardware?

## 💻 Code Example

```python
from dataclasses import dataclass
from time import time


@dataclass(frozen=True)
class SensorReading:
    sensor_id: str
    kind: str
    value: float
    unit: str
    timestamp: float


class SimulatedTemperatureSensor:
    def __init__(self, sensor_id: str, values: list[float]) -> None:
        self.sensor_id = sensor_id
        self._values = values
        self._index = 0

    def read(self) -> SensorReading:
        value = self._values[self._index % len(self._values)]
        self._index += 1
        return SensorReading(
            sensor_id=self.sensor_id,
            kind="temperature",
            value=value,
            unit="C",
            timestamp=time(),
        )


def classify_temperature(reading: SensorReading) -> str:
    if reading.kind != "temperature" or reading.unit != "C":
        return "unsupported"
    if reading.value < -40 or reading.value > 85:
        return "invalid"
    if reading.value >= 30:
        return "hot"
    if reading.value <= 5:
        return "cold"
    return "normal"


def main() -> None:
    sensor = SimulatedTemperatureSensor("sim-temp-01", [22.5, 23.0, 31.2])
    for _ in range(3):
        reading = sensor.read()
        print(reading, "=>", classify_temperature(reading))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Writing hardware calls directly inside every decision function.
- Logging values without units.
- Treating simulated readings as proof that real hardware is safe.
- Forgetting that sensors can return impossible or stale values.
- Using real device identifiers in public examples or portfolio screenshots.

## 💡 Reminder

Build the logic so a fake sensor and a real sensor can both plug into the same small boundary.

## 🧼 Clean-Code Lens

- Name the unit next to the value.
- Keep sensor-reading code separate from classification rules.
- Prefer small data classes for records that move through the program.
- Avoid hidden global sensor objects.
- Use simulation to test behavior before adding hardware-specific code.

## 🧪 Practice Tasks

1. Add a humidity reading type with unit `%`.
2. Change `classify_temperature()` so it returns `"freezing"` below `0`.
3. Add a second simulated sensor with a different `sensor_id`.
4. Explain which function could be tested without any sensor object.

## ✅ Knowledge Check

1. What problem does a simulation boundary solve?
2. Why should a reading include a unit?
3. Which part of the example is device-like?
4. Which part of the example is business logic?
5. Why is a fake sensor not enough to prove a physical device is safe?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: test without hardware, repeatable input, safer learning
END

CHECK 2
BEGIN
  CONSIDER: Celsius vs Fahrenheit, validation, communication
END

CHECK 3
BEGIN
  CONSIDER: SimulatedTemperatureSensor.read
END

CHECK 4
BEGIN
  CONSIDER: classify_temperature, no hardware dependency
END

CHECK 5
BEGIN
  CONSIDER: wiring, power, timing, device-specific failure
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [MicroPython documentation](https://docs.micropython.org/)
- [Adafruit CircuitPython documentation](https://docs.circuitpython.org/)

## 🧭 Takeaways

- IoT software should isolate hardware access from the rest of the program.
- Simulated sensors make beginner practice safer and easier to test.
- Readings need units, timestamps, and clear validation rules.
