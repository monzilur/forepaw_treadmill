import arduinocommunication as AC
import time
import numpy as np
import struct
from collections import deque
from scipy.signal import fftconvolve

if __name__ == '__main__':
    continuous_datapoint_thres = 0.8
    displacement_thres = 50 #1000  #900#0.3
    running_duration = 1
    conv_filt = np.ones((3), dtype=np.int16)

    arduino = AC.ArduinoDataStream(serialPort='/dev/ttyACM0', name='MotionSensorData')
    arduino.write_string = chr(127).encode('ascii')
    arduino.write()
    arduino.device.flush()
    arduino.struct_format = '<IhH'
    arduino.bytesize = 11
    arduino.lickdata = np.empty((0, 4))
    arduino.data = np.zeros((1, 4))
    arduino.motion_data_datapoint = round(running_duration * 1000/25) # datapoints in 5s - check it by actually recording data
    arduino.motion_data = deque(np.zeros((arduino.motion_data_datapoint,), dtype=np.int16))
    arduino.start()
    time.sleep(1)

    t1 = time.time()
    t0 = time.time()
    t2 = time.time()
    lick = 0

    trigger_dur = [18, 21, 37]
    reward_amount = [4.5, 6, 14.5]
    arduino.reward_string = chr(24).encode('ascii')  # 18: ul4.5; 21: 6ul 37 14.5ul
    # time.sleep(5)
    # arduino.wheel()

    kk = 1
    t2 = time.time()
    t3 = time.time()
    arduino.reward()
    time.sleep(2)
    while True:
        if time.time()-t1 >= 15:
            break
        if time.time() - t3 > 11:
            t3 = time.time()
            arduino.reward()
        if time.time() - t2 > 0.05:
            t2 = time.time()
            data = arduino.stream_data()
            data_copy = list(arduino.motion_data)
            motion_arr = np.array(data_copy)
            motion_avg = motion_arr.copy()
            motion_avg[motion_avg < 0] = 0
            motion_avg = fftconvolve(motion_avg, conv_filt, mode='same')
            if (motion_avg > 0).sum() == arduino.motion_data_datapoint and \
                    motion_arr.sum() > displacement_thres:
                # arduino.reward()
                print('Reward given')
                break
            else:
                print('Waiting ', (motion_avg > 0).sum(), ' ', motion_arr.sum(), '\r')
            kk += 1

            print(data)

    motiondata = arduino.transfer_data()
    np.save('motiondata.npy', motiondata)
    arduino.stop()
    time.sleep(1)

