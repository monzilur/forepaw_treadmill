import time
import os
from datetime import datetime
from datetime import date
import numpy as np
from multiprocessing import Value, RawArray
from scipy.stats import truncnorm
from freewheel_reward_task import arduinocommunication as AC


def get_truncated_normal_distribution(mean_V=45, variation=10, sample_number=50, range_V=(30, 60), step_size=5):
    mean_V = mean_V / step_size
    range_V = np.array(range_V)/step_size
    scale = mean_V * (variation / 100)**0.5
    a, b = tuple((range_V - mean_V) / scale)
    return np.int8(truncnorm.rvs(a, b, size=sample_number)*scale + mean_V)*step_size


def random_reward(stop_signal, storePath, mouse_ID='00_test', session_ID='01', pre_trial_wait=1*60,
                  trial_number=20, mean_trial_interval=45, serialPort='/dev/ttyACM0', reward_amount=18):
    session_log = []
    trial_duration = 35
    all_trial_intervals = get_truncated_normal_distribution(mean_V=mean_trial_interval, variation=5,
                                                            sample_number=trial_number,
                                                            range_V=(35, 60))

    all_trial_reward_time = get_truncated_normal_distribution(mean_V=17.5, variation=5,
                                                            sample_number=trial_number,
                                                            range_V=(10, 25), step_size=1)
    static_trial_N = round(trial_number*0.1)
    static_trial = np.random.permutation(trial_number)[0:static_trial_N]
    static_trial_reward_time = trial_duration + 10 + np.round(
        (all_trial_intervals[static_trial] - 20) * np.random.rand((static_trial_N)))

    # Display instructions on the screen
    exp_duration = pre_trial_wait + all_trial_intervals.sum() + trial_duration * trial_number
    print(f'Experiment duration: {exp_duration:.2f} s')

    arduino = AC.ArduinoDataStream(trigger_dur=50, serialPort=serialPort)  # Trigger duration is in ms
    print('USB connected properly!')
    arduino.write_string = chr(126).encode('ascii')
    arduino.write()
    arduino.device.flush()
    arduino.struct_format = 'f'
    arduino.name = 'LickSensorData'
    arduino.reward_string = chr(reward_amount).encode('ascii')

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
            data = arduino.stream_data()
            if data.shape[-1] == 2:
                print('Lick detected: ',
                      int(data[0, 0]), ' licks in', round(data[0, 1]), ' sec', end='\r')
            t2 = time.time()

    for trial_counter in range(trial_number):
        t1 = time.time()
        print(f'Trial: {trial_counter+1}   ')
        trial_log = []
        arduino.wheel()
        trial_log.append((str(datetime.now()), 'SS:' + str(np.float32(time.time() - t0))))
        print('Wheel started')
        t2 = time.time()
        trial_time = time.time() - t1

        while trial_time < all_trial_reward_time[trial_counter]:
            trial_time = time.time() - t1
            if time.time() - t2 >= 1: # Make sure you don't read data too often
                data = arduino.stream_data()
                if data.shape[-1] == 2:
                    print('Run forward: ', int(trial_time), 'sec. Lick detected: ',
                          int(data[0, 0]), ' licks in', round(data[0, 1]),' sec', end='\r')
                t2 = time.time()
            if stop_signal.value == 1:
                break

        arduino.reward()
        trial_log.append((str(datetime.now()), 'RR:' + str(np.float32(time.time() - t0))))
        print('Reward given')

        while trial_time < trial_duration:
            trial_time = time.time() - t1
            if time.time() - t2 >= 1:  # Make sure you don't read data too often
                data = arduino.stream_data()
                if data.shape[-1] == 2:
                    print('After reward: ', int(trial_time), 'sec. Lick detected: ',
                          int(data[0, 0]), ' licks in', round(data[0, 1]), ' sec', end='\r')
                t2 = time.time()
            if stop_signal.value == 1:
                break

        trial_log.append((str(datetime.now()), 'EN:' + str(np.float32(time.time() - t0))))
        print('Wheel stopped')

        if trial_counter in static_trial:
            static_trial_counter = np.where(static_trial == trial_counter)[0]
            while trial_time < static_trial_reward_time[static_trial_counter]:
                trial_time = time.time() - t1
                if time.time() - t2 >= 1: # Make sure you don't read data too often
                    data = arduino.stream_data()
                    if data.shape[-1] == 2:
                        print('After trial: ', int(trial_time), 'sec. Lick detected: ',
                              int(data[0, 0]), ' licks in', round(data[0, 1]), ' sec', end='\r')
                    t2 = time.time()
                if stop_signal.value == 1:
                    break

            arduino.reward()
            trial_log.append((str(datetime.now()), 'R2:' + str(np.float32(time.time() - t0))))
            print('Reward given')

        while trial_time < trial_duration + all_trial_intervals[trial_counter]:
            trial_time = time.time() - t1
            if time.time() - t2 >= 2: # Make sure you don't read data too often
                data = arduino.stream_data()
                if data.shape[-1] == 2:
                    print('After trial: ', int(trial_time), 'sec. Lick detected: ',
                          int(data[0, 0]), ' licks in', round(data[0, 1]), ' sec', end='\r')
                if int(data[0, 0]) < 2 or int(data[0, 0]) > 2000:
                    arduino.device.flush()
                    time.sleep(1)
                t2 = time.time()
            if stop_signal.value == 1:
                break

        arduino.device.flush()
        time.sleep(1)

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
                  trial_number=20, mean_trial_interval=45, serialPort='/dev/ttyACM0', reward_amount=18):
    session_log = []
    trial_duration = 35
    all_trial_intervals = get_truncated_normal_distribution(mean_V=mean_trial_interval, variation=5,
                                                            sample_number=trial_number,
                                                            range_V=(35, 60))

    # Display instructions on the screen
    exp_duration = pre_trial_wait + all_trial_intervals.sum() + trial_duration * trial_number
    print(f'Experiment duration: {exp_duration:.2f} s')

    arduino = AC.ArduinoDataStream(trigger_dur=50, serialPort=serialPort)  # Trigger duration is in ms
    print('USB connected properly!')
    arduino.write_string = chr(126).encode('ascii')
    arduino.write()
    arduino.device.flush()
    arduino.struct_format = 'f'
    arduino.name = 'LickSensorData'
    arduino.reward_string = chr(reward_amount).encode('ascii')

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
            data = arduino.stream_data()
            if data.shape[-1] == 2:
                print('Lick detected: ',
                      int(data[0]), ' licks in', round(data[1]), ' sec', end='\r')
            t2 = time.time()

    for trial_counter in range(trial_number):
        t1 = time.time()
        print(f'Trial: {trial_counter+1}   ')
        trial_log = []
        arduino.wheel()
        trial_log.append((str(datetime.now()), 'SS:' + str(np.float32(time.time() - t0))))
        print('Wheel started')
        t2 = time.time()

        trial_time = time.time() - t1
        while trial_time < 1:
            if time.time() - t2 >= 0.15: # Make sure you don't read data too often
                data = arduino.stream_data()
                if data.shape[-1] == 2:
                    print('Run forward: ', str(round(trial_time, 2)), 'sec. Lick detected: ',
                          int(data[0]), ' licks in', round(data[1]),' sec', end='\r')
                t2 = time.time()
            if stop_signal.value == 1:
                break
            trial_time = time.time() - t1

        arduino.reward()
        trial_log.append((str(datetime.now()), 'RR:' + str(np.float32(time.time() - t0))))
        print('Reward given')

        while trial_time < trial_duration:
            trial_time = time.time() - t1
            if time.time() - t2 >= 1:  # Make sure you don't read data too often
                data = arduino.stream_data()
                if data.shape[-1] == 2:
                    print('After reward: ', int(trial_time), 'sec. Lick detected: ',
                          int(data[0]), ' licks in', round(data[1]), ' sec', end='\r')
                t2 = time.time()
            if stop_signal.value == 1:
                break

        trial_log.append((str(datetime.now()), 'EN:' + str(np.float32(time.time() - t0))))
        print('Wheel stopped')

        while trial_time < trial_duration + all_trial_intervals[trial_counter]:
            trial_time = time.time() - t1
            if time.time() - t2 >= 2: # Make sure you don't read data too often
                data = arduino.stream_data()
                if data.shape[-1] == 2:
                    print('After trial: ', int(trial_time), 'sec. Lick detected: ',
                          int(data[0]), ' licks in', round(data[1]), ' sec', end='\r')
                if int(data[0]) < 2 or int(data[0]) > 2000:
                    arduino.device.flush()
                    time.sleep(1)
                t2 = time.time()
            if stop_signal.value == 1:
                break

        arduino.device.flush()
        time.sleep(1)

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
