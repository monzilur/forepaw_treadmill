import arduinocommunication as AC
import time
import numpy as np
import matplotlib.pyplot as plt


if __name__ == '__main__':
    arduino = AC.ArduinoDataStream(serialPort='/dev/ttyACM0')
    arduino.write_string = chr(49).encode('ascii')
    arduino.name = 'MotionSensorData'

    arduino.write()
    t1 = time.time()
    array_2d = np.zeros((30, 30))
    ax = plt.imshow(array_2d, vmin=0, vmax=255, cmap='gray')
    frame_number = 1
    while True:
        if time.time() - t1 > 20:
            break
        while arduino.device.inWaiting() < 900:
            pass
        data = arduino.device.read(30*30)
        if data != b'':
            print(frame_number, end='\r')
            # Convert the byte data to a numpy array
            array_1d = np.frombuffer(data, dtype=np.uint8)
            # print(array_1d)
            # Reshape it to a 2D array (30x30)
            array_2d = array_1d.reshape(30, 30)
            # print(array_2d)
            ax.set_data(array_2d)
            plt.pause(0.01)
            plt.draw()
            frame_number += 1
        arduino.write()
