import time
from datetime import datetime
from datetime import date
import numpy as np
from multiprocessing import Value, RawArray
import os, sys, path
directory = path.Path(__file__).abspath()
sys.path.append(directory.parent.parent)
from freewheel_reward_task import arduinocommunication as AC


def resistive_torque_task(stop_signal, storePath, speed_shared, mouse_ID='00_test', session_ID='01', pre_trial_wait=1*60,
                  trial_number=1, mean_trial_interval=90, serialPort='/dev/ttyACM0'):
    # current sensor calibration
    I_mA = [-40, -20, 0, 20, 40, 60, 80, 100, 150, 200, 250, 300, 500, 600]
    sensor_output = [271.04, 274.13, 276.5, 279.08, 282, 285, 288.3, 291.5, 299.3, 307.63, 315.77, 324, 356.70, 374.23]
    baseline_I = -35
    break_levels = [0, 0.1, 0.45]
    session_log = []
    speed_thres = 0.5
    continuous_movement_thres = 0.9
    one_in_n_trial = 3
    # Display instructions on the screen
    exp_duration = 2100
    print(f'Experiment duration: {exp_duration:.2f} s')
    print('Calibrate current sensor if necessary ... ')

    arduino = AC.ArduinoDataStream(trigger_dur=50, serialPort=serialPort)  # Trigger duration is in ms
    arduino.bytesize = 4
    arduino.struct_format = 'f'
    arduino.start()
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

    current_mA = []
    trigger_speeds = []
    t2 = time.time()
    for trial_counter in range(trial_number):
        trial_cluster_counter = trial_counter % (one_in_n_trial * 2)
        if trial_cluster_counter == 0:
            trial_identities = np.zeros((one_in_n_trial * 2,), dtype=np.int8)
            trial_identities[[np.random.permutation(one_in_n_trial)[0], one_in_n_trial + np.random.permutation(one_in_n_trial)[0]]] = np.random.permutation(2)+1
        trial_identity = trial_identities[trial_cluster_counter]
        print(f'Trial: {trial_counter+1}   ')
        trial_log = []
        break_strength = break_levels[trial_identity]  # % 0 - 0.5
        trial_log.append((str(datetime.now()), 'Break strength: ' + str(break_strength)))
        break_pwm = round(break_strength * 63)
        while True:
            # speed_np = np.frombuffer(speed_shared).reshape((int(len(speed_shared)/2), 2))
            # if (np.abs(speed_np[:, 0]) < speed_thres).sum()/len(speed_np[:, 0]) > continuous_movement_thres:
            #     break
            speed_np = np.frombuffer(speed_shared)
            if (np.abs(speed_np) < speed_thres).sum()/len(speed_np) > continuous_movement_thres:
                break
            if stop_signal.value == 1 or time.time() - t0 >= exp_duration:
                break
        print('Ready for trial with resistive torque level: ', break_strength)
        while True:
            # speed_np = np.frombuffer(speed_shared).reshape((int(len(speed_shared) / 2), 2))
            # if (np.abs(speed_np[:, 0]) >= speed_thres).sum()/len(speed_np[:, 0]) > continuous_movement_thres:
            speed_np = np.frombuffer(speed_shared)
            if (np.abs(speed_np) >= speed_thres).sum() / len(speed_np) > continuous_movement_thres:
            # if (speed_np >= speed_thres).sum() / len(speed_np) > continuous_movement_thres \
            #     or (speed_np <= - speed_thres).sum() / len(speed_np) > continuous_movement_thres:
                break
            if stop_signal.value == 1 or time.time() - t0 >= exp_duration:
                break

        arduino.write_string = chr(break_pwm).encode('ascii')
        arduino.write()
        trial_log.append((str(datetime.now()), 'SS:' + str(np.float32(time.time() - t0))))
        trigger_speeds.append(speed_np)
        print('Wheel was turned - sent USB trigger')
        t1 = time.time()
        while True:
            if time.time() - t1 >= mean_trial_interval:
                break
            if time.time() - t2 >= 0.05:
                data = arduino.stream_data()
                try:
                    current_value = [(round(np.interp(data, sensor_output, I_mA) / 5) * 5 - baseline_I), np.float32(time.time() - t0)]
                    current_mA.append(current_value)
                    trial_log.append((str(datetime.now()), str(current_value[0]) + ':' + str(np.float32(time.time() - t0))))
                    print("Current value: ", "{:.2f}".format(current_value[0]), ' mA', end='\r')
                    t2 = time.time()
                except Exception as e:
                    print(e)
            if stop_signal.value == 1 or time.time() - t0 >= exp_duration:
                break

        trial_log.append((str(datetime.now()), 'EN:' + str(np.float32(time.time() - t0))))
        print('\n')
        session_log.append(trial_log)
        session_log.append(np.asarray(trigger_speeds, dtype=np.float16))
        np.save(storePath + 'mouse_' + mouse_ID + '_' + date.today().strftime("%m-%d-%Y") + '_' +
                session_ID + '_session_log.npy', session_log, allow_pickle=True)
        np.save(storePath + 'mouse_' + mouse_ID + '_' + date.today().strftime("%m-%d-%Y") + '_' +
                session_ID + '_current_sensor_data.npy', np.asarray(current_mA, dtype=np.uint16))
        if stop_signal.value == 1 or time.time() - t0 >= exp_duration:
            stop_signal.value = 1
            print(f'Experimental session finished: {str(datetime.now())}')
            return

    stop_signal.value = 1
    print(f'Experimental session finished: {str(datetime.now())}')


if __name__ == '__main__':
    mouse_ID = 'test_01'
    session_ID = '02'
    pre_trial_wait = 0.1*60
    trial_number = 5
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
    speed_shared = RawArray('d', 2*num_points)

    resistive_torque_task(stop_signal, storePath, speed_shared, mouse_ID=mouse_ID, session_ID=session_ID,
              pre_trial_wait=pre_trial_wait, trial_number=trial_number, mean_trial_interval=trial_interval)
