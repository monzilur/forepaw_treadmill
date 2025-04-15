import time
import os
from datetime import datetime
from datetime import date
import numpy as np
from multiprocessing import Value, RawArray
from scipy.stats import truncnorm
from . import arduinocommunication as AC


def random_reward(stop_signal, storePath, mouse_ID='00_test', session_ID='01', pre_trial_wait=1*60,
                  trial_number=1, mean_trial_interval=90, serialPort='/dev/ttyACM0', reward_amount=21):
    session_log = []
    variation = 20
    scale = mean_trial_interval * (variation / 100)**0.5
    myclip_a, myclip_b = (int(mean_trial_interval*0.66), int(mean_trial_interval*1.33))
    a, b = (myclip_a - mean_trial_interval) / scale, (myclip_b - mean_trial_interval) / scale
    all_trial_intervals = np.int8(truncnorm.rvs(a, b, size=trial_number)*scale + mean_trial_interval)
    # Display instructions on the screen
    exp_duration = pre_trial_wait + all_trial_intervals.sum()
    print(f'Experiment duration: {exp_duration:.2f} s')

    arduino = AC.ArduinoDataStream(trigger_dur=50, serialPort=serialPort)  # Trigger duration is in ms
    print('USB connected properly!')
    arduino.write_string = chr(126).encode('ascii')
    # arduino.write()
    arduino.device.flush()
    arduino.struct_format = 'f'
    arduino.name = 'LickSensorData'
    arduino.write_string = chr(reward_amount).encode('ascii')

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

    while True:
        elapsed_time = time.time() - t0
        if elapsed_time > pre_trial_wait:
            break
        elapsed_time_in_mins = np.floor(elapsed_time / 60)
        if elapsed_time_in_mins > waiting_clock:
            waiting_clock = elapsed_time_in_mins
            print(f'{int(pre_trial_wait/60) - elapsed_time_in_mins} minutes till start of the task')

    for trial_counter in range(trial_number):
        t1 = time.time()
        print(f'Trial: {trial_counter+1}   ')
        trial_log = []
        arduino.write()
        trial_log.append((str(datetime.now()), 'SS:' + str(np.float32(time.time() - t0))))
        print('Sent USB trigger')
        t2 = time.time()
        while True:
            if time.time() - t1 >= all_trial_intervals[trial_counter]:
                break
            if time.time() - t2 >= 1: # Make sure you don't read data too often
                data = arduino.stream_data()
                if data.shape[-1] == 2:
                    print('Lick detected: ', int(data[0, 0]), ' licks in', round(data[0, 1]), ' sec', end='\r')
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


def running_dependant_reward(stop_signal, storePath, speed_shared, mouse_ID='00_test', session_ID='01', pre_trial_wait=1*60,
                  trial_number=1, mean_trial_interval=90, serialPort='/dev/ttyACM0', reward_amount=21):
    session_log = []
    speed_thres = 0.5
    continuous_movement_thres = 1200 #1000  #900#0.3

    # variation = 20
    # scale = mean_trial_interval * (variation / 100) ** 0.5
    # myclip_a, myclip_b = (int(mean_trial_interval * 0.66), int(mean_trial_interval * 1.33))
    # a, b = (myclip_a - mean_trial_interval) / scale, (myclip_b - mean_trial_interval) / scale
    # all_trial_intervals = np.int8(truncnorm.rvs(a, b, size=trial_number) * scale + mean_trial_interval)

    # Display instructions on the screen
    exp_duration = 2100
    print(f'Experiment duration: {exp_duration:.2f} s')
    print('Calibrate current sensor if necessary ... ')

    arduino = AC.ArduinoDataStream(trigger_dur=50, serialPort=serialPort)  # Trigger duration is in ms
    print('USB connected properly!')
    arduino.write_string = chr(126).encode('ascii')
    arduino.write()
    arduino.device.flush()
    arduino.struct_format = 'f'
    arduino.name = 'LickSensorData'
    arduino.write_string = chr(reward_amount).encode('ascii')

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
    while True:
        elapsed_time = time.time() - t0
        if elapsed_time > pre_trial_wait:
            break
        elapsed_time_in_mins = np.floor(elapsed_time / 60)
        if elapsed_time_in_mins > waiting_clock:
            waiting_clock = elapsed_time_in_mins
            print(f'{int(pre_trial_wait/60) - elapsed_time_in_mins} minutes till start of the task')

    trigger_speeds = []
    buffer_len = len(speed_shared)
    buffer_offset = int(8*30*((buffer_len/30)-1))
    arduino.device.flush()
    for trial_counter in range(trial_number):
        print(f'Trial: {trial_counter + 1}   ')
        trial_log = []
        print('Ready for trial')
        trial_log.append((str(datetime.now()), 'TR:' + str(np.float32(time.time() - t0))))
        t2 = time.time()
        t3 = time.time()
        while True:
            if time.time() - t2 > 0.01:
                t2 = time.time()
                speed_np = np.frombuffer(speed_shared)
                if speed_np[speed_np>0].sum() >= continuous_movement_thres or speed_np[speed_np<0].sum() <= -continuous_movement_thres:
                # if (speed_np >= speed_thres).sum() / buffer_len > continuous_movement_thres or \
                #         (speed_np <= -speed_thres).sum() / buffer_len > continuous_movement_thres:
                # if (np.abs(speed_np) >= speed_thres).sum() / len(speed_np) > continuous_movement_thres:
                    print('Distance ran: ', speed_np[speed_np>0].sum(), speed_np[speed_np<0].sum())
                    break
                if stop_signal.value == 1 or time.time() - t0 >= exp_duration:
                    print(f'Experimental session finished: {str(datetime.now())}')
                    stop_signal.value = 1
                    return
                if time.time() - t3 > 1:
                    t3 = time.time()
                    data = arduino.stream_data()
                    if data.shape[-1] == 2:
                        t3 = time.time()
                        print('Waiting for the run: ', int(data[0, 0]), ' licks in', round(data[0, 1]), ' sec', end='\r')

        arduino.device.flush()
        while True:
            speed_np = np.frombuffer(speed_shared, offset=buffer_offset)
            # print((np.abs(speed_np) < speed_thres).sum())
            if (np.abs(speed_np) < speed_thres).sum()/30 > 0.9:
                break
            if stop_signal.value == 1 or time.time() - t0 >= exp_duration:
                print(f'Experimental session finished: {str(datetime.now())}')
                stop_signal.value = 1
                return
            if time.time() - t3 > 1:
                t3 = time.time()
                data = arduino.stream_data()
                if data.shape[-1] == 2:
                    t3 = time.time()
                    print('Waiting for running to stop: ', int(data[0, 0]), ' licks in', round(data[0, 1]), ' sec', end='\r')

        arduino.write()
        trial_log.append((str(datetime.now()), 'SS:' + str(np.float32(time.time() - t0))))
        trigger_speeds.append(speed_np)
        print('Wheel was turned - sent USB trigger')
        t1 = time.time()

        arduino.device.flush()
        while True:
            if time.time() - t1 >= mean_trial_interval: #  all_trial_intervals[trial_counter]:
                break
            if stop_signal.value == 1:
                break
            if time.time() - t3 > 1:
                t3 = time.time()
                data = arduino.stream_data()
                if data.shape[-1] == 2:
                    t3 = time.time()
                    print('Trial interval: ', int(data[0, 0]), ' licks in', round(data[0, 1]), ' sec', end='\r')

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
