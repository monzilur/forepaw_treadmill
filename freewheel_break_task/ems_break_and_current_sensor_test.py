import sys, path
directory = path.Path(__file__).abspath()
sys.path.append(directory.parent.parent)
from freewheel_reward_task import arduinocommunication as AC
import time
import numpy as np

# current sensor calibration
I_mA = [-40, -20, 0, 20, 40, 60, 80, 100, 150, 200, 250, 300, 500, 600]
sensor_output = [271.04, 274.13, 276.5, 279.08, 282, 285, 288.3, 291.5, 299.3, 307.63, 315.77, 324, 356.70, 374.23]
# I_mA = [0, 20, 40, 60, 80, 100, 150, 200, 250, 300]
# sensor_output = [276.5, 279.08, 282, 285, 288.3, 291.5, 299.3, 307.63, 315.77, 324]
baseline_I = -35

# # EMS resistance test
# EMS_V = [0., 1.04, 1.8, 2.61, 3.29, 4.43, 8.76, 12.19, 17.5, 19.27, 21.7, 24.97]
# EMS_I = [0., 11., 18., 19., 25., 28., 53., 70., 97., 105., 117., 131]
#
#
# m, b = np.polyfit(sensor_output, I_mA, 1)

arduino = AC.ArduinoDataStream(serialPort='/dev/ttyACM0')
arduino.bytesize = 4
arduino.struct_format = 'f'
arduino.device.flush()
arduino.start()

break_strength = 0.45  # % 0.45 - 1
break_pwm = round(break_strength * 63)
t0 = time.time()
t1 = time.time()
current = []
data = []
while True:
    if (time.time() - t0) >= 5:
        break
    if time.time() - t1 >= 0.1:
        data.append(arduino.stream_data())
        current.append(round(np.interp(data[-1], sensor_output, I_mA)/5)*5 - baseline_I)
        print("Break strength: ", break_strength*100, "% Current sensor: ", "{:.2f}".format(data[-1]),
              " (", "{:.2f}".format(current[-1]), ' mA)', end='\r')
        t1 = time.time()


arduino.write_string = chr(break_pwm).encode('ascii')
arduino.write()
t0 = time.time()
t1 = time.time()
while True:
    if (time.time() - t0) >= 30:
        break
    if time.time() - t1 >= 0.1:
        data.append(arduino.stream_data())
        current.append(round(np.interp(data[-1], sensor_output, I_mA)/5)*5 - baseline_I)
        print("Break strength: ", break_strength*100, "% Current sensor: ", "{:.2f}".format(data[-1]),
              " (", "{:.2f}".format(current[-1]), ' mA)', end='\r')
        t1 = time.time()
print('\n')
print(np.asarray(data, dtype=np.float16))
print(current)
