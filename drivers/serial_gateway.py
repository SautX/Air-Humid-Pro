import json

try:
    import serial
    from serial.tools import list_ports
except ImportError:
    serial = None
    list_ports = None

def available_ports():

    if list_ports is None:
        raise RuntimeError(
            "Install pyserial: pip install pyserial"
        )

    return [
        {
            "device": port.device,
            "description": port.description
        }
        for port in list_ports.comports()
    ]

def read_json_lines(
    port,
    baudrate=115200,
    timeout=2.0
):

    if serial is None:
        raise RuntimeError(
            "Install pyserial first."
        )

    with serial.Serial(
        port,
        baudrate=baudrate,
        timeout=timeout
    ) as connection:

        while True:

            line = connection.readline().decode(
                "utf-8",
                errors="replace"
            ).strip()

            if not line:
                continue

            try:
                payload = json.loads(line)

                if isinstance(payload, dict):
                    yield payload

            except json.JSONDecodeError:
                continue