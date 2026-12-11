import json
import os


class MQTTClient:

    def __init__(self):
        self.client = None

    def connect(self):

        try:
            import paho.mqtt.client as mqtt
        except ImportError as exc:
            raise RuntimeError(
                "Install paho-mqtt: pip install paho-mqtt"
            ) from exc

        host = os.environ["MQTT_HOST"]
        port = int(os.getenv("MQTT_PORT", "1883"))

        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2
        )

        username = os.getenv("MQTT_USERNAME")
        password = os.getenv("MQTT_PASSWORD")

        if username:
            self.client.username_pw_set(
                username,
                password
            )

        self.client.connect(host, port, 60)
        self.client.loop_start()

    def publish(self, topic, reading):

        if self.client is None:
            raise RuntimeError(
                "MQTT client is not connected."
            )

        return self.client.publish(
            topic,
            json.dumps(reading),
            qos=1
        )

    def disconnect(self):

        if self.client:
            self.client.loop_stop()
            self.client.disconnect()
            self.client = None