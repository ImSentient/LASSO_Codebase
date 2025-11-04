from machine import Pin, SPI
import time

# --- Pin setup ---
nss = Pin(15, Pin.OUT)   # NSS / CS
reset = Pin(5, Pin.OUT)  # RESET
dio0 = Pin(4, Pin.IN)    # DIO0 (for RX done / TX done)

# --- SPI setup ---
spi = SPI(baudrate=1000000, polarity=0, phase=0, sck=Pin(14), mosi=Pin(13), miso=Pin(12))

# --- Basic LoRa class ---
class LoRaHRF95:
    def __init__(self, spi, nss, reset, dio0):
        self.spi = spi
        self.nss = nss
        self.reset = reset
        self.dio0 = dio0

        self.reset_module()
        # Usually you'd write init registers here (freq, power, etc.)

    def reset_module(self):
        self.reset.value(0)
        time.sleep_ms(100)
        self.reset.value(1)
        time.sleep_ms(100)

    def write_reg(self, addr, value):
        self.nss.value(0)
        self.spi.write(bytearray([addr | 0x80, value]))
        self.nss.value(1)

    def read_reg(self, addr):
        self.nss.value(0)
        self.spi.write(bytearray([addr & 0x7F]))
        val = self.spi.read(1)[0]
        self.nss.value(1)
        return val

    def send_packet(self, data):
        # Simplified TX: write payload to FIFO and start TX
        self.write_reg(0x0D, 0)  # FIFO addr ptr
        for b in data:
            self.write_reg(0x00, b)  # FIFO register
        self.write_reg(0x01, 0x83)  # RegOpMode: TX mode (simplified)

# --- Usage ---
lora = LoRaHRF95(spi, nss, reset, dio0)

from time import sleep
# Send a packet
while True:
    msg = b"Hello LoRa!"
    lora.send_packet(msg)
    print("Packet sent!")
    print(lora.read_reg(0x4De))
    sleep(1)