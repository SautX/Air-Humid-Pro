import requests


def read_wifi_sensor(
    endpoint,
    timeout=10
):
    response = requests.get(
        endpoint,
        timeout=timeout
    )

    response.raise_for_status()

    data = response.json()

    if not isinstance(data, dict):
        raise ValueError(
            "Sensor endpoint must return a JSON object."
        )

    if not data.get("device_id"):
        raise ValueError(
            "Sensor response must contain device_id."
        )

    return data