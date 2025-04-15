import time
import os
from datetime import datetime
from datetime import date
import numpy as np
from multiprocessing import Value, RawArray
from . import arduinocommunication as AC
from forcedwheel_reward_task.forcedwheel_reward import get_truncated_normal_distribution
from collections import deque
from scipy.signal import fftconvolve


def random_reward(stop_signal, storePath, mouse_ID='00_test', session_ID='01', pre_trial_wait=1*60,
                  trial_number=1, mean_trial_interval=90, serialPort='/dev/ttyACM0', reward_amount=24):
    session_log = []
    all_trial_intervals = get_truncated_normal_distribution(mean_V=mean_trial_interval, variation=20,
                                                            sample_number=trial_number,
                                                            range_V=(35, 60))
    # Display instructions on the screen
    exp_duration = pre_trial_wait + all_trial_intervals.sum()
    print(f'Experiment duration: {exp_duration:.2f} s')

    arduino = AC.ArduinoDataStream(trigger_dur=50, serialPort=serialPort, name='MotionSensorData')  # Trigger duration is in ms
    print('USB connected properly!')
    arduino.write_string = chr(127).encode('ascii')
    arduino.write()
    arduino.device.flush()
    arduino.bytesize = 11
    arduino.struct_format = '<IhH'
    arduino.lickdata = np.empty((0, 4))
    arduino.data = np.zeros((1, 4))
    arduino.write_string = chr(reward_amount).encode('ascii')
    arduino.reward_string = chr(reward_amount).encode('ascii')
    time.sleep(1)

    # Wait for video camera to setup
    while True:
        if stop_signal.value == 4:
            break
    # Set global experiment clock
    stop_signal.value = 0
    session_log.append((str(datetime.now()), 'session_start'))
    t0 = time.time()

    # Pre trial waiting
    print(f'Record for {pre_trial_wait/60:.2f} mins without task ...')
    waiting_clock = 0

    arduino.start()
    time.sleep(2)
    print('Arduino started recording lickdata ...')
    _, licktimestamp = arduino.transfer_data()
    np.save(storePath + 'mouse_' + mouse_ID + '_' + date.today().strftime("%m-%d-%Y") + '_' +
            session_ID + '_licktimestamp.npy', licktimestamp)
    print('Arduino started recording motiondata ...')

    def display_data():
        data = arduino.stream_data()
        if len(data) == 4:
            print('Lick detected: ',
                  int(data[1]), ' displacement ', int(data[2]), ' licks in', round(data[3]), ' sec', end='\r')

    t2 = time.time()

    while True:
        elapsed_time = time.time() - t0
        if elapsed_time > pre_trial_wait:
            break
        elapsed_time_in_mins = np.floor(elapsed_time / 60)
        if elapsed_time_in_mins > waiting_clock:
            waiting_clock = elapsed_time_in_mins
            print(f'{int(pre_trial_wait/60) - elapsed_time_in_mins} minutes till start of the task')
        if time.time() - t2 >= 5:  # Make sure you don't read data too often
            display_data()
            t2 = time.time()

    for trial_counter in range(trial_number):
        t1 = time.time()
        print(f'Trial: {trial_counter+1}   ')
        trial_log = []
        time.sleep(2)
        arduino.reward()
        trial_log.append((str(datetime.now()), 'SS:' + str(np.float32(time.time() - t0))))
        trial_log.append((str(datetime.now()), 'RR:' + str(np.float32(time.time() - t0))))
        print('Sent USB trigger')
        t2 = time.time()
        while True:
            if time.time() - t1 >= all_trial_intervals[trial_counter]:
                break
            if time.time() - t2 >= 1: # Make sure you don't read data too often
                display_data()
                t2 = time.time()
            if stop_signal.value == 1:
                break
        arduino.device.flush()
        time.sleep(1)
        trial_log.append((str(datetime.now()), 'EN:' + str(np.float32(time.time() - t0))))
        session_log.append(trial_log)
        np.save(storePath + 'mouse_' + mouse_ID + '_' + date.today().strftime("%m-%d-%Y") + '_' +
                session_ID + '_session_log.npy', session_log, allow_pickle=True)
        lickdata, _ = arduino.transfer_data()
        np.save(storePath + 'mouse_' + mouse_ID + '_' + date.today().strftime("%m-%d-%Y") + '_' +
                session_ID + '_lickdata.npy', lickdata)
        if stop_signal.value == 1:
            return

    stop_signal.value = 1
    print(f'Experimental session finished: {str(datetime.now())}')
    arduino.stop()


def running_dependant_reward(stop_signal, storePath, mouse_ID='00_test', session_ID='01', pre_trial_wait=1*60,
                  trial_number=1, mean_trial_interval=10, serialPort='/dev/ttyACM0', reward_amount=24):
    session_log = []
    # continuous_datapoint_thres = 0.8
    # displacement_thres = 50 #150 #1000  #900#0.3
    # running_duration = 4
    continuous_datapoint_thres = 0.8
    displacement_thres = 50 #1000  #900#0.3
    running_duration = 2#1.05
    if running_duration == 1.05:
        filt_sample = 3
    else:
        filt_sample = 3
    conv_filt = np.ones((filt_sample), dtype=np.int16)

    all_trial_intervals = get_truncated_normal_distribution(mean_V=mean_trial_interval, variation=20,
                                                            sample_number=trial_number,
                                                            range_V=(5, 10), step_size=1)

    # Display instructions on the screen
    exp_duration = 1600
    print(f'Experiment duration: {exp_duration:.2f} s')
    print('Calibrate current sensor if necessary ... ')

    arduino = AC.ArduinoDataStream(trigger_dur=50, serialPort=serialPort,
                                   name='MotionSensorData')  # Trigger duration is in ms
    print('USB connected properly!')
    arduino.reward_string = chr(reward_amount).encode('ascii')
    arduino.write_string = chr(127).encode('ascii')
    arduino.write()
    arduino.device.flush()
    arduino.bytesize = 11
    arduino.struct_format = '<IhH'
    arduino.lickdata = np.empty((0, 4))
    arduino.data = np.zeros((1, 4))
    arduino.write_string = chr(reward_amount).encode('ascii')
    arduino.motion_data_datapoint = round(running_duration * 1000/25) # datapoints in 5s - check it by actually recording data
    arduino.motion_data = deque(np.zeros((arduino.motion_data_datapoint,),
                                         dtype=np.int16))
    time.sleep(1)
    run_stop_datapoint = round(1 * 1000/25)
    # Wait for video camera to setup
    while True:
        if stop_signal.value == 4:
            break
    # Set global experiment clock
    stop_signal.value = 0
    session_log.append((str(datetime.now()), 'session_start'))
    t0 = time.time()

    arduino.start()
    time.sleep(2)
    print('Arduino started recording lickdata ...')
    _, licktimestamp = arduino.transfer_data()
    np.save(storePath + 'mouse_' + mouse_ID + '_' + date.today().strftime("%m-%d-%Y") + '_' +
            session_ID + '_licktimestamp.npy', licktimestamp)

    # Pre trial waiting
    print(f'Record for {pre_trial_wait/60:.2f} mins without task ...')
    waiting_clock = 0
    t2 = time.time()
    while True:
        elapsed_time = time.time() - t0
        if elapsed_time > pre_trial_wait:
            break
        elapsed_time_in_mins = np.floor(elapsed_time / 60)
        if elapsed_time_in_mins > waiting_clock:
            waiting_clock = elapsed_time_in_mins
            print(f'{int(pre_trial_wait/60) - elapsed_time_in_mins} minutes till start of the task')
        if time.time() - t2 >= 5:  # Make sure you don't read data too often
            t2 = time.time()
            data = arduino.stream_data()
            print('Pre-trial wait: ',
                  int(data[1]), ' displacement ', int(data[2]), ' licks in', round(data[3]), ' sec', end='\r')

    for trial_counter in range(trial_number):
        print(f'Trial: {trial_counter + 1}   ')
        trial_log = []
        print('Ready for trial')
        trial_log.append((str(datetime.now()), 'TS:' + str(np.float32(time.time() - t0))))
        t2 = time.time()
        t3 = time.time()
        while True:
            if time.time() - t2 > 0.01:
                t2 = time.time()
                data_copy = list(arduino.motion_data)
                motion_arr = np.array(data_copy)
                # if (motion_arr > 0).sum() > arduino.motion_data_datapoint * continuous_datapoint_thres \
                #         and motion_arr.sum() > displacement_thres:
                motion_avg = motion_arr.copy()
                motion_avg[motion_avg < 0] = 0
                motion_avg = fftconvolve(motion_avg, conv_filt, mode='same')
                if (motion_avg > 0).sum() == arduino.motion_data_datapoint and \
                        motion_arr.sum() > displacement_thres:
                    arduino.reward()
                    print('Reward given')
                    trial_log.append((str(datetime.now()), 'RR:' + str(np.float32(time.time() - t0))))
                    trial_log.append((str(datetime.now()), 'SS:' + str(np.float32(time.time() - t0 - running_duration))))
                    with arduino.deque_lock:
                        arduino.motion_data = deque(np.zeros((arduino.motion_data_datapoint,), dtype=np.int16))
                    break

            if time.time() - t3 > 1:
                t3 = time.time()
                data = arduino.stream_data()
                print('Waiting for the run: ',
                      int(data[1]), ' displacement ', int(data[2]), ' licks in', round(data[3]), ' sec',
                      end='\r')

                if stop_signal.value == 1 or time.time() - t0 >= exp_duration:
                    print(f'Experimental session finished: {str(datetime.now())}')
                    stop_signal.value = 1
                    return

        print('Wheel was turned - sent USB trigger')
        t1 = time.time()
        while True:
            if time.time() - t3 > 1:
                t3 = time.time()
                data = arduino.stream_data()
                print('Trial interval: ',
                      int(data[1]), ' displacement ', int(data[2]), ' licks in', round(data[3]), ' sec',
                      end='\r')

                if time.time() - t1 >= all_trial_intervals[trial_counter]:
                    break
                if stop_signal.value == 1:
                    break

        while True:
            if time.time() - t2 > 0.01:
                t2 = time.time()
                data_copy = list(arduino.motion_data)
                motion_arr_stop = np.array(data_copy)#[-run_stop_datapoint:])
                if (motion_arr_stop > 0).sum() < 5:
                    with arduino.deque_lock:
                        arduino.motion_data = deque(np.zeros((arduino.motion_data_datapoint,), dtype=np.int16))
                    break

            if time.time() - t3 > 1:
                t3 = time.time()
                data = arduino.stream_data()
                print('Waiting for run stop: ',
                      int(data[1]), ' displacement ', int(data[2]), ' licks in', round(data[3]), ' sec',
                      end='\r')

            if stop_signal.value == 1 or time.time() - t0 >= exp_duration:
                print(f'Experimental session finished: {str(datetime.now())}')
                stop_signal.value = 1
                return

        trial_log.append((str(datetime.now()), 'EN:' + str(np.float32(time.time() - t0))))
        session_log.append(trial_log)
        np.save(storePath + 'mouse_' + mouse_ID + '_' + date.today().strftime("%m-%d-%Y") + '_' +
                session_ID + '_session_log.npy', session_log, allow_pickle=True)
        lickdata, _ = arduino.transfer_data()
        np.save(storePath + 'mouse_' + mouse_ID + '_' + date.today().strftime("%m-%d-%Y") + '_' +
                session_ID + '_lickdata.npy', lickdata)
        if stop_signal.value == 1 or time.time() - t0 >= 2100:
            print(f'Experimental session finished: {str(datetime.now())}')
            stop_signal.value = 1
            return

    stop_signal.value = 1
    print(f'Experimental session finished: {str(datetime.now())}')


if __name__ == '__main__':
    mouse_ID = 'test_01'
    session_ID = '02'
    pre_trial_wait = 0.1*60
    trial_number = 10
    trial_interval = 10
    mouseFolder = './Log/' + 'mouse_' + mouse_ID + '/'
    dateFolder = mouseFolder + date.today().strftime("%m_%d_%Y")

    if not (os.path.isdir(mouseFolder)):
        os.mkdir(mouseFolder)

    if not (os.path.isdir(dateFolder)):
        os.mkdir(dateFolder)

    storePath = dateFolder + '/' + session_ID + '/'
    if not (os.path.isdir(storePath)):
        os.mkdir(storePath)

    stop_signal = Value('i', 4)

    num_points = 50
    speed_shared = RawArray('d', 2 * num_points)

    random_reward(stop_signal, storePath, mouse_ID=mouse_ID, session_ID=session_ID,
              pre_trial_wait=pre_trial_wait, trial_number=trial_number, mean_trial_interval=trial_interval)
