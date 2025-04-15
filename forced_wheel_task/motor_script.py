import time
from datetime import datetime
from datetime import date
import os
from serial import Serial
import numpy as np
from multiprocessing import Value
from auxiliary_functions import get_truncated_normal_distribution
from freewheel_reward_task import arduinocommunication as AC


def run_motor(stop_signal, storePath, mouse_ID='00_test', session_ID='01', pre_trial_wait=1*60,
                  trial_number=20, mean_trial_interval=45, serialPort='/dev/ttyACM0', reward_amount=18):
    session_log = []
    trial_duration = 35
    all_trial_intervals = get_truncated_normal_distribution(mean_V=mean_trial_interval, variation=5,
                                                            sample_number=trial_number,
                                                            range_V=(35, 60))

    # Display instructions on the screen
    exp_duration = pre_trial_wait + all_trial_intervals.sum() + trial_duration * trial_number
    print(f'Experiment duration: {exp_duration:.2f} s')

    arduino = AC.ArduinoDataStream(trigger_dur=124, serialPort=serialPort,
                                   name = 'MotionSensorData')  # Trigger duration is in ms
    print('USB connected properly!')
    arduino.write_string = chr(126).encode('ascii')
    arduino.write()
    arduino.device.flush()
    arduino.struct_format = 'f'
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

def run_motor_old(stop_signal,storePath, mouse_ID = '00_test', session_ID = '01',
              pre_trial_wait = 1*60, trial_number = 1, trial_interval = 60, random=1, novel_task_binary=b'2',
              serialPort = '/dev/ttyACM0'):
    session_log = []
    trial_duration = 66
    # novel_task_binary: 2 backward, 3 fast, 4 slow

    exp_duration = pre_trial_wait + trial_number*(trial_interval + trial_duration)
    # Display instructions on the screen
    print(f'Experiment duration: {exp_duration:.2f} s')

    if random == 1:
        n_toss = int(np.ceil(trial_number/2))
        nums = np.zeros((n_toss,2))
        for toss in range(n_toss):
            if np.random.randint(0,2):
                nums[toss] = [0,1]
            else:
                nums[toss] = [1, 0]
    elif random == 0:
        blocks = int(np.ceil(trial_number/5))
        nums = np.zeros((blocks,5))
        for bb in range(blocks):
            if bb % 2 == 0:
                nums[bb] = np.ones((1,5))*5
            else:
                continue
    elif random == 2:
        nums = np.ones((1, trial_number))
    elif random == 3:
        nums = np.zeros((1, trial_number))

    nums = nums.flatten()

    arduino = Serial(serialPort, 115200, timeout=.1)
    time.sleep(2)
    print('USB connected properly')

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
    while True:
        elapsed_time = time.time() - t0
        if elapsed_time > pre_trial_wait:
            break
        elapsed_time_in_mins = np.floor(elapsed_time / 60)
        if elapsed_time_in_mins > waiting_clock:
            waiting_clock = elapsed_time_in_mins
            print(f'{int(pre_trial_wait/60) - elapsed_time_in_mins} minutes till start of the task')

    t1 = 0
    trial_counter = 1
    while trial_counter <= trial_number:
        print(f'Trial: {trial_counter}   ')
        trial_log = []
        t1 = time.time()
        trial_log.append((str(datetime.now()), 'trial_start'))
        if nums[trial_counter-1]:
            print('Run forward at usual speed')
            arduino.write(b'1')
            trial_log.append((str(datetime.now()), 'sent_usb_trigger_F' + str(b'1')))
        else:
            print('Novel task')
            arduino.write(novel_task_binary)
            trial_log.append((str(datetime.now()), 'sent_usb_trigger_B' + str(novel_task_binary)))

        while True:
            try:
                usb_output = arduino.read(2).decode('ascii')
            except:
                print('USB read error!!!')
                usb_output = 'nan'
            if usb_output != '':
                usb_output_and_time = usb_output + ':' + str(time.time()-t1)
                print(usb_output_and_time, end='\r')
                if usb_output != 'EN' and time.time() - t1 <= trial_duration + 30:
                    trial_log.append((str(datetime.now()), usb_output_and_time))
                else:
                    trial_log.append((str(datetime.now()), usb_output_and_time))
                    arduino.flush()
                    break

        trial_counter += 1
        session_log.append(trial_log)
        np.save(storePath + 'mouse_' + mouse_ID + '_' + date.today().strftime("%m-%d-%Y") + '_' +
                session_ID + '_session_log', session_log, allow_pickle=True)

        print(f'Wait for {trial_interval} s ...   ')
        while True:
            if stop_signal.value == 1:
                print(f'Treadmill run finished: {str(datetime.now())}')
                return
            if time.time() - t1 >= trial_duration + trial_interval:
                break

    stop_signal.value = 1

    print(f'Treadmill run finished: {str(datetime.now())}')


if __name__ == '__main__':
    mouse_ID = 'test_01'
    session_ID = '01'
    pre_trial_wait = 0.1*60
    trial_number = 2
    trial_interval = 5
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
    run_motor(stop_signal,storePath, mouse_ID=mouse_ID, session_ID=session_ID,
              pre_trial_wait=pre_trial_wait, trial_number=trial_number, trial_interval=trial_interval)
