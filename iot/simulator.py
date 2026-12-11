
import asyncio
import random

from datetime import datetime, timezone

from iot.sensors import (
    ParticulateSensor,
    TemperatureSensor,
    HumiditySensor,
)

from iot.device.device_config import DEVICE_CONFIG
from iot.device.data_transmitter import DataTransmitter

from utils.helpers import get_logger


logger = get_logger("AirHumidPro.Simulator")


class AirHumidProSimulator:
    """Simulate sensor measurements for Air Humid Pro."""

    def __init__(self):
        self.particulate_sensor = ParticulateSensor()
        self.temperature_sensor = TemperatureSensor()
        self.humidity_sensor = HumiditySensor()

        self.transmitter = DataTransmitter()

        self.running = False
        self.reading_count = 0

        self.initialize_sensors()

    def initialize_sensors(self):
        """Initialize all software sensor abstractions."""

        self.particulate_sensor.initialize()
        self.temperature_sensor.initialize()
        self.humidity_sensor.initialize()

        logger.info("All simulated sensors initialized.")

    def generate_particulate_reading(self):
        """Generate illustrative particulate matter values."""

        pm1 = round(random.uniform(5, 35), 2)
        pm25 = round(random.uniform(10, 100), 2)
        pm10 = round(random.uniform(20, 150), 2)

        return self.particulate_sensor.process_reading(
            pm1=pm1,
            pm25=pm25,
            pm10=pm10,
        )

    def generate_temperature_reading(self):
        temperature = random.uniform(20, 38)

        return self.temperature_sensor.process_reading(
            temperature
        )

    def generate_humidity_reading(self):
        humidity = random.uniform(30, 85)

        return self.humidity_sensor.process_reading(
            humidity
        )

    def generate_reading(self) -> dict:
        """Generate one complete simulated sensor reading."""

        particulate = self.generate_particulate_reading()
        temperature = self.generate_temperature_reading()
        humidity = self.generate_humidity_reading()

        self.reading_count += 1

        reading = {
            "device_id": DEVICE_CONFIG.DEVICE_ID,
            "pm1": particulate.pm1,
            "pm25": particulate.pm25,
            "pm10": particulate.pm10,
            "temperature": temperature.celsius,
            "humidity": humidity.relative_humidity,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": "SIMULATED",
        }

        return reading

    def print_reading(self, reading: dict):
        """Display simulated measurements in the terminal."""

        print("\n" + "=" * 55)
        print("           AIR HUMID PRO - SENSOR MONITOR")
        print("=" * 55)

        print(f"Device ID     : {reading['device_id']}")
        print(f"Reading       : {self.reading_count}")
        print(f"Temperature   : {reading['temperature']} °C")
        print(f"Humidity      : {reading['humidity']} %")
        print(f"PM1.0         : {reading['pm1']} µg/m³")
        print(f"PM2.5         : {reading['pm25']} µg/m³")
        print(f"PM10          : {reading['pm10']} µg/m³")

        print(f"Timestamp     : {reading['timestamp']}")
        print(f"Data source   : {reading['source']}")

        print("=" * 55)

    async def run_once(self, transmit=False) -> dict:
        """Generate and optionally transmit one reading."""

        reading = self.generate_reading()

        self.print_reading(reading)

        if transmit:
            result = await self.transmitter.transmit(reading)

            print("\nTransmission result:", result)

        return reading

    async def run_continuously(
        self,
        interval=None,
        transmit=False,
        max_readings=None,
    ):
        """Continuously generate readings."""

        interval = (
            interval
            if interval is not None
            else DEVICE_CONFIG.TRANSMISSION_INTERVAL
        )

        if interval <= 0:
            raise ValueError("Interval must be greater than zero.")

        self.running = True

        logger.info("Air Humid Pro simulator started.")

        try:
            while self.running:
                if (
                    max_readings is not None
                    and self.reading_count >= max_readings
                ):
                    break

                await self.run_once(transmit=transmit)

                if (
                    max_readings is not None
                    and self.reading_count >= max_readings
                ):
                    break

                await asyncio.sleep(interval)

        except asyncio.CancelledError:
            logger.info("Simulator task cancelled.")
            raise

        finally:
            self.running = False
            logger.info("Simulator stopped.")

    def stop(self):
        self.running = False

    def get_statistics(self):
        return {
            "total_readings": self.reading_count,
            "transmission": (
                self.transmitter.get_transmission_statistics()
            ),
            "simulator_running": self.running,
        }


async def main():
    simulator = AirHumidProSimulator()

    print("\nAIR HUMID PRO - SIMULATOR")
    print("1. Generate one reading")
    print("2. Generate 10 readings")
    print("3. Continuous simulation")
    print("4. Continuous simulation with API transmission")

    choice = input("\nSelect an option: ").strip()

    if choice == "1":
        await simulator.run_once()

    elif choice == "2":
        await simulator.run_continuously(
            interval=1,
            max_readings=10,
        )

    elif choice == "3":
        await simulator.run_continuously(
            interval=5,
        )

    elif choice == "4":
        await simulator.run_continuously(
            interval=5,
            transmit=True,
        )

    else:
        print("Invalid selection.")

    print("\nSimulator statistics:")
    print(simulator.get_statistics())


if __name__ == "__main__":
    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\nSimulator interrupted by user.")
