"""
mouse_click_direct.pyw
Zero-IC Hardware Mouse Click Counter (0–3) for 4-Segment LED Displays.

Drives segments S1, S3, and S4 directly from the DTR, RTS, and TXD pins of a
standard USB-to-serial adapter (FTDI, CP2102, CH340, etc.) with zero driver ICs.

Requirements:
    pip install pynput pyserial
"""

import threading
import serial
import serial.tools.list_ports
from pynput import mouse

# Leave as None for automatic USB-serial adapter detection, or set e.g. 'COM3'
MANUAL_COM_PORT = None
RESET_DELAY = 2.0  # Seconds before auto-resetting back to 0

# Common USB-to-serial chip identifiers for auto-detection
USB_SERIAL_KEYWORDS = ("ftdi", "cp210", "ch340", "ch341", "pl2303", "usb serial", "uart")


def find_usb_serial_port():
    """Automatically locate the first connected USB-to-serial adapter."""
    if MANUAL_COM_PORT:
        return MANUAL_COM_PORT

    ports = list(serial.tools.list_ports.comports())
    for p in ports:
        desc = f"{p.description} {p.manufacturer or ''}".lower()
        if any(key in desc for key in USB_SERIAL_KEYWORDS):
            return p.device

    # Fallback: if only one COM port exists on the system, use it
    if len(ports) == 1:
        return ports[0].device

    raise RuntimeError(
        "No USB-to-serial adapter found. Plug in the adapter or set MANUAL_COM_PORT."
    )


try:
    port_name = find_usb_serial_port()
    port = serial.Serial(port_name)
except Exception as e:
    raise SystemExit(f"Serial connection error: {e}")

click_count = 0
reset_timer = None

# Segment states for 0, 1, 2, 3: (S1, S3, S4)
DIGITS = {
    0: (True,  False, False),  # S1
    1: (False, False, True),   # S4
    2: (True,  True,  False),  # S1 + S3
    3: (True,  True,  True),   # S1 + S3 + S4
}


def update_display(num):
    s1, s3, s4 = DIGITS[num]
    port.dtr = s1              # DTR pin -> S1
    port.rts = s3              # RTS pin -> S3
    port.break_condition = s4  # TXD pin -> S4


def reset_counter():
    global click_count
    click_count = 0
    update_display(0)


def on_click(x, y, button, pressed):
    global click_count, reset_timer
    if pressed and button == mouse.Button.left:
        click_count = min(click_count + 1, 3)  # Count 1 -> 2 -> 3
        update_display(click_count)

        # Restart the auto-reset timer on each click
        if reset_timer:
            reset_timer.cancel()
        reset_timer = threading.Timer(RESET_DELAY, reset_counter)
        reset_timer.daemon = True
        reset_timer.start()


# Initialize display at 0
update_display(0)

try:
    with mouse.Listener(on_click=on_click) as listener:
        listener.join()
finally:
    port.close()