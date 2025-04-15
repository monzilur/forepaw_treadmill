import time
from datetime import datetime
from datetime import date
import os
from serial import Serial
import numpy as np
from multiprocessing import Value


def send_trigger(stop_signal,storePath, mouse_ID = '00_test', session_ID = '01',
              pre_trial_wait = 1*60, trial_number = 1, trial_interval=90, serialPort = '/dev/ttyACM0'):
    session_log = []
    trial_duration = 90
    # novel_task_binary: 2 backward, 3 fast, 4 slow

    exp_duration = pre_trial_wait + trial_number*(trial_interval + trial_duration)
    # Display instructions on the screen
    print(f'Experiment duration: {exp_duration:.2f} s')

    arduino = Serial(serialPort, 115200, timeout=.1)
    write_string = chr(124).encode('ascii')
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
        if stop_signal.value == 1:
            break
        print(f'Trial: {trial_counter}   ')
        trial_log = []
        t1 = time.time()
        trial_log.append((str(datetime.now()), 'trial_start'))

        print('Run forward at usual speed')
        arduino.write(write_string)
        trial_log.append((str(datetime.now()), 'sent_usb_trigger_F'))

        while True:
            if stop_signal.value == 1:
                break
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
    send_trigger(stop_signal,storePath, mouse_ID=mouse_ID, session_ID=session_ID,
              pre_trial_wait=pre_trial_wait, trial_number=trial_number)
