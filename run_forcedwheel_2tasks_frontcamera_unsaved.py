import multiprocessing
import forced_wheel_task.motor_script as ms
import forced_wheel_task.camera_record as cr
import forced_wheel_task.camera_record_no_threading as cr_no_thread
from forced_wheel_task.auxiliary_functions import create_storage_folder

# ===== Experiment parameters =======
# Modify these for every experiment
testRun = 0
mouse_ID = '065'
session_ID = '1L01'
pre_trial_wait = 3*60
trial_number = 10
random = 2
trial_interval = 90
leftcamera_ID = 2
rightcamera_ID = 4
frontcamera_ID = 0
serial_port = '/dev/ttyUSB0'
logfolder_path = './Log/'
# ============ End ==================

if testRun:
    mouse_ID = '00_test'
    session_ID = '1'
    pre_trial_wait = 0.1 * 60
    trial_number = 1
    random = 2 # 0 not random, 1 random, 2 only forward, 3 only backward
    trial_interval = 5


def motor(stop_signal, storePath):
    ms.run_motor(stop_signal, storePath, mouse_ID=mouse_ID,
                 session_ID=session_ID, pre_trial_wait=pre_trial_wait,
                 trial_number=trial_number, trial_interval = trial_interval,
                 random=random, serialPort = serial_port)


if __name__ == '__main__':
    print('Mouse treadmill experiment')
    storePath, videoFilePath = create_storage_folder(logfolder_path=logfolder_path,
                                                     mouse_ID=mouse_ID, testRun=testRun, session_ID=session_ID)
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

    if 'frontcamera_ID' in globals():
        videoFilePath2 = videoFilePath.split('.')
        videoFilePath2[-2] += '_cam2'
        videoFilePath2 = '.'.join(videoFilePath2)

        p3 = multiprocessing.Process(
            name='p3',
            target=cr_no_thread.record,
            args=(stop_signal, videoFilePath2, frontcamera_ID, 0)
        )
        p3.start()

