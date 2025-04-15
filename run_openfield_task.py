import multiprocessing
import free_wheel_task.trigger_script as ts
import open_field.camera_record_no_threading as cr_no_thread
from forced_wheel_task.auxiliary_functions import create_storage_folder


# ===== Experiment parameters =======
# Modify these for every experiment
testRun = 0
mouse_ID = 'SCPO_25'
session_ID = '01'
pre_trial_wait = 3*60

trial_number = 10
trial_interval = 90
frontcamera_ID = 2
serial_port = '/dev/ttyACM0'
logfolder_path = '~/Log_openfield/'
# ============ End ==================

if testRun:
    mouse_ID = '00_test'
    session_ID = '00'
    pre_trial_wait = 0.1 * 60
    trial_number = 1
    random = 1
    trial_interval = 5


def trigger(stop_signal, storePath):
    ts.send_trigger(stop_signal, storePath, mouse_ID=mouse_ID,
                 session_ID=session_ID, pre_trial_wait=pre_trial_wait,
                 trial_number=trial_number, trial_interval=trial_interval,
                 serialPort=serial_port)


if __name__ == '__main__':
    print('Mouse treadmill experiment')
    storePath, videoFilePath = create_storage_folder(logfolder_path=logfolder_path,
                                                     mouse_ID=mouse_ID, testRun=testRun, session_ID=session_ID)
    print(f'Mouse ID: {mouse_ID}')
    print(f'Session: {session_ID}')
    print(f'Log data will be saved in: {storePath}')
    print(f'Video file will be saved in: {videoFilePath}')
    stop_signal = multiprocessing.Value('i', 4)
    videoFilePath2 = videoFilePath.split('.')
    videoFilePath2[-2] += '_cam2'
    videoFilePath2 = '.'.join(videoFilePath2)

    p3 = multiprocessing.Process(
        name='p3',
        target=cr_no_thread.record,
        args=(stop_signal, videoFilePath2, frontcamera_ID, 1, 30)
    )
    p3.start()

    p2 = multiprocessing.Process(
        name='p2',
        target=trigger,
        args=(stop_signal, storePath)
    )

    p2.start()

