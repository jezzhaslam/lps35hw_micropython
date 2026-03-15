import machine
import time

# I2C Configuration (adjust pins for your board, e.g., Pico: SDA=16, SCL=17)
i2c = machine.SoftI2C(sda=machine.Pin(0), scl=machine.Pin(1))

# LPS35HW Constants
I2C_ADDR = 0x5D # Default address (0x5C if SDO is grounded)
REG_WHO_AM_I = 0x0F
REG_CTRL_REG1 = 0x10
REG_PRESS_OUT = 0x28 # 3-byte pressure output (XL, L, H)

# 1. Check connection
if i2c.readfrom_mem(I2C_ADDR, REG_WHO_AM_I, 1)[0] != 0xB1:
    raise Exception("LPS35HW not found!")

# 2. Configure sensor: Set ODR to 10Hz, block data update enabled
i2c.writeto_mem(I2C_ADDR, REG_CTRL_REG1, b'\x22')

def get_pressure():
    # Read 3 bytes starting from PRESS_OUT_XL (0x28)
    data = i2c.readfrom_mem(I2C_ADDR, REG_PRESS_OUT, 3)
    # Combine bytes: XL | (L << 8) | (H << 16)
    raw = data[0] | (data[1] << 8) | (data[2] << 16)
    # Convert to hPa (divided by 4096 per datasheet)
    return raw / 4096.0

def get_temperature():
    # Read 2 bytes starting from TEMP_OUT_L (0x2B)
    # Most I2C devices auto-increment the register address when reading multiple bytes
    data = i2c.readfrom_mem(I2C_ADDR, 0x2B, 2)
    
    # Combine bytes (Little Endian: L first, then H)
    raw = data[0] | (data[1] << 8)
    
    # Handle two's complement for negative temperatures
    if raw > 32767:
        raw -= 65536
        
    return raw / 100.0

while True:
    pressure = get_pressure()
    temperature = get_temperature()
    print(f"Pressure: {pressure:.2f} hPa")
    print(f"Temperature: {temperature:.2f} degC")
    time.sleep(2)