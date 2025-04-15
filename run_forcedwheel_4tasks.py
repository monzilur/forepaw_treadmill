import multiprocessing
import forced_wheel_task.motor_script as ms
import forced_wheel_task.camera_record as cr
import forced_wheel_task.camera_record_no_threading as cr_no_thread
from forced_wheel_task.auxiliary_functions import create_storage_folder
import time
from nidaq.PythonServerClient import PythonServer

# ===== Experiment parameters =======
# Modify these for every experiment
testRun = 1
mouse_ID = 'SCPO_25'
session_ID = '01'
pre_trial_wait = 5*60
trial_number = 15

random = 2 # 0 not random, 1 random, 2 only forward, 3 only novel
novel_task_binary = b'1' #b'2' - backward,  b'3' - fast,  b'4' - slow
trial_interval = 15
leftcamera_ID = 2
rightcamera_ID = 4
# frontcamera_ID = 4
serial_port = '/dev/ttyACM0'
logfolder_path = '~/Log/'
# ============ End ==================

if testRun:
    mouse_ID = '00_test'
    session_ID = '00'
    pre_trial_wait = 0.1 * 60
    trial_number = 1
    random = 2
    trial_interval = 5


def motor(stop_signal, storePath):
    ms.run_motor(stop_signal, storePath, mouse_ID=mouse_ID,
                 session_ID=session_ID, pre_trial_wait=pre_trial_wait,
                 trial_number=trial_number, trial_interval = trial_interval,
                 random=random, novel_task_binary=novel_task_binary,
                 serialPort=serial_port)


if __name__ == '__main__':
    print('Mouse treadmill experiment')
    storePath, videoFilePath = create_storage_folder(logfolder_path=logfolder_path,
                                                     mouse_ID=mouse_ID, testRun=testRun, session_ID=session_ID)

    CC = PythonServer()
    CC.write_data('storePath', storePath)

    read_data = CC.read_data('storePath')
    print('StorePath send to DAQ recorder: ', read_data)

    CC.write_data('recording_command', True)
    read_data = CC.read_data('recording_command')
    print('Recording command: ', read_data)
    time.sleep(2)

    read_data = CC.read_data('recording')
    print('Recording state: ', read_data)
    CC.close()

    print(f'Mouse ID: {mouse_ID}')
    print(f'Session: {session_ID}')
    print(f'Log data will be saved in: {storePath}')
    print(f'Video file will be saved in: {videoFilePath}')
    stop_signal = multiprocessing.Value('i', 5)
    camera_ID = (leftcamera_ID, rightcamera_ID)
    p1 = multiprocessing.Process(
        name='p1',
        target=cr.record,
        args=(stop_signal, videoFilePath, camera_ID)
    )
    p2 = multiprocessing.Process(
        name='p2',
        target=motor,
        args=(stop_signal, storePath)
    )
    p1.start()
    p2.start()
    time.sleep(2)
    if 'frontcamera_ID' in globals():
        videoFilePath2 = videoFilePath.split('.')
        videoFilePath2[-2] += '_cam2'
        videoFilePath2 = '.'.join(videoFilePath2)
        p3 = multiprocessing.Process(
            name='p3',
            target=cr_no_thread.record,
            args=(stop_signal, videoFilePath2, frontcamera_ID, 1, 10, 640, 480)
        )
        p3.start()

    p2.join()
    CC = PythonServer()
    CC.write_data('recording_command', False)
    read_data = CC.read_data('recording_command')
    print('Recording command: ', read_data)
    time.sleep(5)

    read_data = CC.read_data('recording')
    print('Recording state: ', read_data)
    CC.close()

