import multiprocessing
import freewheel_break_task.ems_break_script as bs
import freewheel_reward_task.camera_record_reward_task as cr
import forced_wheel_task.camera_record_no_threading as cr_no_thread
from forced_wheel_task.auxiliary_functions import create_storage_folder

# ===== Experiment parameters =======
# Modify these for every experiment
testRun = 0
mouse_ID = 'SCPO_16'
session_ID = '01'
pre_trial_wait = 3*60

trial_number = 36
trial_interval = 15
leftcamera_ID = 0
rightcamera_ID = 2
frontcamera_ID = 4
serial_port = '/dev/ttyACM0'
logfolder_path = '~/Log/'
# ============ End ==================

if testRun:
    mouse_ID = '01_test'
    session_ID = '03'
    pre_trial_wait = 0.1 * 60
    trial_number = 10
    trial_interval = 15


def task(stop_signal, storePath, speed_shared):
    bs.resistive_torque_task(stop_signal, storePath, speed_shared, mouse_ID=mouse_ID,
                 session_ID=session_ID, pre_trial_wait=pre_trial_wait,
                 trial_number=trial_number, mean_trial_interval = trial_interval,
                 serialPort=serial_port)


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
    num_points = 30
    speed_shared = multiprocessing.RawArray('d', num_points)
    p1 = multiprocessing.Process(
        name='p1',
        target=cr.record,
        args=(stop_signal, videoFilePath, speed_shared, camera_ID)
    )
    p2 = multiprocessing.Process(
        name='p2',
        target=task,
        args=(stop_signal, storePath, speed_shared)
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
            args=(stop_signal, videoFilePath2, frontcamera_ID, 1)
        )
        p3.start()

