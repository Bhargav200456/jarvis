from datetime import datetime

import psutil


def get_time() -> str:
    """Get the current local time."""
    return datetime.now().strftime("Current time is %I:%M %p")


def get_date() -> str:
    """Get today's date."""
    return datetime.now().strftime("Today is %A, %d %B %Y")


def system_status() -> str:
    """Report CPU, memory, disk and battery usage of this PC."""
    parts = [
        f"CPU {psutil.cpu_percent(interval=0.5):.0f} percent",
        f"memory {psutil.virtual_memory().percent:.0f} percent",
        f"disk {psutil.disk_usage('C:/').percent:.0f} percent full",
    ]
    battery = psutil.sensors_battery()

    if battery:
        state = "charging" if battery.power_plugged else "on battery"
        parts.append(f"battery {battery.percent:.0f} percent, {state}")

    return ", ".join(parts) + "."
