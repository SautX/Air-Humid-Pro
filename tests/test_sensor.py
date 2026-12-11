
import pytest

from iot.sensors import (
    ParticulateSensor,
    TemperatureSensor,
    HumiditySensor,
)


def test_temperature_sensor_initialization():
    sensor = TemperatureSensor()

    assert sensor.initialize() is True
    assert sensor.is_initialized is True


def test_temperature_sensor_reading():
    sensor = TemperatureSensor()
    sensor.initialize()

    reading = sensor.process_reading(28.5)

    assert reading.celsius == 28.5
    assert reading.fahrenheit == 83.3
    assert reading.timestamp is not None


def test_temperature_fahrenheit_conversion():
    sensor = TemperatureSensor()
    sensor.initialize()

    reading = sensor.process_reading(77, unit="F")

    assert reading.celsius == 25.0


def test_temperature_invalid_value():
    sensor = TemperatureSensor()
    sensor.initialize()

    with pytest.raises(ValueError):
        sensor.process_reading(150)


def test_humidity_sensor_reading():
    sensor = HumiditySensor()
    sensor.initialize()

    reading = sensor.process_reading(65)

    assert reading.relative_humidity == 65
    assert reading.unit == "%"


@pytest.mark.parametrize("value", [-1, 101, "invalid", True])
def test_humidity_invalid_values(value):
    sensor = HumiditySensor()
    sensor.initialize()

    with pytest.raises(ValueError):
        sensor.process_reading(value)


def test_particulate_sensor_reading():
    sensor = ParticulateSensor()
    sensor.initialize()

    reading = sensor.process_reading(
        pm1=10,
        pm25=25,
        pm10=50,
    )

    assert reading.pm1 == 10
    assert reading.pm25 == 25
    assert reading.pm10 == 50


@pytest.mark.parametrize("value", [-1, "invalid", float("inf"), True])
def test_invalid_particulate_reading(value):
    sensor = ParticulateSensor()
    sensor.initialize()

    with pytest.raises(ValueError):
        sensor.process_reading(
            pm1=10,
            pm25=value,
            pm10=50,
        )


def test_sensor_requires_initialization():
    sensor = HumiditySensor()

    with pytest.raises(RuntimeError):
        sensor.process_reading(50)
