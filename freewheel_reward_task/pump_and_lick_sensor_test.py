import arduinocommunication as AC
import time
import numpy as np

if __name__ == '__main__':
    arduino = AC.ArduinoDataStream(serialPort='/dev/ttyACM0')
    arduino.write_string = chr(127).encode('ascii')
    arduino.write()
    arduino.struct_format = 'f'
    arduino.name = 'LickSensorData'
    arduino.start()
    time.sleep(2)

    t1 = time.time()
    t0 = time.time()
    t2 = time.time()
    lick = 0

    trigger_dur = [18, 21, 37]
    reward_amount = [4.5, 6, 14.5]
    arduino.write_string = chr(18).encode('ascii')  # 18: ul4.5; 21: 6ul 37 14.5ul
    # time.sleep(5)
    # arduino.wheel()
    arduino.write()
    # time.sleep(5)

    while True:
        if time.time()-t2 > 5:
            t2 = time.time()
            arduino.write()

        if time.time()-t1 >= 180:
            break

        if time.time() - t0 > 1:
            data = arduino.stream_data()
            t0 = time.time()

            if data.shape[-1] == 2:
                print(data[0], data[1])
                print('Lick detected: ', int(data[0]), ' licks in', data[1], end='\r')

    lickdata, timestamp = arduino.transfer_data()
    print(timestamp)
    np.save('lickdata.npy', lickdata)
    arduino.stop()
    time.sleep(1)
