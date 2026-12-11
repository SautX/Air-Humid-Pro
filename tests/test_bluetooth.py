
import json
import pytest

from iot.bluetooth.ble_client import BLEClient


def test_ble_client_initialization():
    client = BLEClient()

    assert client.connected is False
    assert client.client is None


def test_decode_valid_sensor_payload():
    payload = json.dumps({
        "temperature": 28.5,
        "humidity": 65,
        "pm25": 32,
        "pm10": 70,
    }).encode("utf-8")

    reading = BLEClient.decode_sensor_payload(payload)

    assert reading["temperature"] == 28.5
    assert reading["humidity"] == 65
    assert reading["pm25"] == 32
    assert reading["pm10"] == 70
    assert "timestamp" in reading


def test_decode_payload_with_aliases():
    payload = json.dumps({
        "temp": 28,
        "humidity": 60,
        "pm2_5": 25,
        "pm10": 50,
    }).encode("utf-8")

    reading = BLEClient.decode_sensor_payload(payload)

    assert reading["temperature"] == 28
    assert reading["pm25"] == 25


def test_invalid_json_payload():
    payload = b"this is not valid JSON"

    with pytest.raises(ValueError):
        BLEClient.decode_sensor_payload(payload)


def test_missing_sensor_field():
    payload = json.dumps({
        "temperature": 28,
        "humidity": 60,
        "pm25": 25,
    }).encode("utf-8")

    with pytest.raises(ValueError):
        BLEClient.decode_sensor_payload(payload)


def test_invalid_humidity_payload():
    payload = json.dumps({
        "temperature": 28,
        "humidity": 150,
        "pm25": 25,
        "pm10": 50,
    }).encode("utf-8")

    with pytest.raises(ValueError):
        BLEClient.decode_sensor_payload(payload)


def test_negative_particulate_payload():
    payload = json.dumps({
        "temperature": 28,
        "humidity": 60,
        "pm25": -5,
        "pm10": 50,
    }).encode("utf-8")

    with pytest.raises(ValueError):
        BLEClient.decode_sensor_payload(payload)
