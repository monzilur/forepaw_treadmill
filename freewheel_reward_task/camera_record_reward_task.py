import cv2
from datetime import date, datetime, timedelta
import os, sys, path
directory = path.Path(__file__).abspath()
sys.path.append(directory.parent.parent)
from forced_wheel_task import webcamvideostream as CS
import multiprocessing
import time
import numpy as np


def record(stop_signal,storeFilePath, speed_shared, camera_ID = (0, ), width=320, height=240, fps=200):
    session_timings = []
    if type(camera_ID) != tuple:
        camera_ID = tuple(camera_ID)
    if len(camera_ID) == 1:
        camera = CS.WebcamVideoStream(src=camera_ID, storeFilePath=storeFilePath,
                                       width=width, height=height,fps=fps)
    elif len(camera_ID) == 2:
        camera = CS.WebcamVideoStreamMultiCamera(src=camera_ID, storeFilePath=storeFilePath,
                             width=width, height=height, fps=fps)

    # Wait until motor script sends signal to start recording
    if stop_signal.value != 0:
        stop_signal.value = 4
    while True:
        if stop_signal.value == 0:
            session_timings.append((str(datetime.now()), 'session_start'))
            capture = camera.start()
            break

    t0 = time.time()
    t1 = 0
    t2 = 0
    frame_delay = 0.1
    first_frame_timestamp = ''

    mask = np.load('/home/monzy/Dropbox/Cornell_Postdoc/Dendritic_Learning_Project/DLS_data_analysis/mask.npy')
    one_mask = (mask[0]) | (mask[1])
    ret, frame, frame_number, time_frame = capture.read()
    prev_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # speed = np.zeros((int(len(speed_shared)/2), 2))
    # speed_np = np.frombuffer(speed_shared).reshape((int(len(speed_shared)/2), 2))
    kk = 0
    # jj = 0
    # speed_saved = np.empty((0, 2))
    speed = np.zeros((len(speed_shared), ))
    speed_np = np.frombuffer(speed_shared)
    while True:
        if first_frame_timestamp == '':
            first_frame_timestamp = capture.first_frame_timestamp
            session_timings.append((str(first_frame_timestamp), 'first_frame_timestamp'))
        else:
            if stop_signal.value == 1 or cv2.waitKey(1) == 27:
                frame_timings = capture.dt
                break

            if time.time() - t2 > 0.01:
                ret, frame, frame_number, time_frame = capture.read()
                if ret:
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    flow = cv2.calcOpticalFlowFarneback(prev_gray, gray, None,
                                                        0.5, 3, 15, 3, 5, 1.2, 0)
                    speed = np.roll(speed, -1, axis=0)
                    speed[-1] = (flow[mask[0], 0].mean() - flow[mask[1], 0].mean())
                    # speed[-1] = [(flow[mask[0], 0].mean() - flow[mask[1], 0].mean()), frame_number]
                    prev_gray = gray
                kk = (kk + 1) % 5
                if kk == 0:
                    np.copyto(speed_np, speed)
                # jj = (jj + 1) % len(speed)
                # if jj == 0:
                #     speed_saved = np.concatenate([speed_saved, speed])

            if time.time() - t1 > frame_delay:
                ret, frame, frame_number, time_frame = capture.read()
                if ret:
                    t1 = time.time()
                    # frame[~one_mask, :] = 0
                    cv2.imshow('Camera', frame)
                    timestamp_frame_string = []
                    # for ii in range(len(time_frame)):
                    timestamp_frame_string.append(str(first_frame_timestamp + timedelta(seconds=time_frame)))#time_frame[ii])))
                    timestamp_frame_string.append(str(frame_number) + ':' + str(time_frame))#time_frame[ii]))
                    session_timings.append(tuple(timestamp_frame_string))


    capture.stop()
    stop_signal.value = 1
    session_timings.append((str(datetime.now()), 'session_end'))
    print(f'Camera{camera_ID} recorded for {(time.time() - t0) / 60:0.0f} mins {((time.time() - t0) % 60):0.2f} secs')
    video_log = np.array([session_timings, frame_timings], dtype=object)
    storeFilePath = storeFilePath.split('/')
    storeFilePath[-1] = 'video_log_cam_' + str(camera_ID) + '.npy'
    storeFilePath = '/'.join(storeFilePath)
    np.save(storeFilePath, video_log)
    # np.save('/'.join(storeFilePath.split('/')[:-1]) + '/wheel_speed_online.npy', np.float16(speed_saved))
    time.sleep(2)
    cv2.destroyAllWindows()


if __name__ == '__main__':
    mouse_ID = 'test_01'
    session_ID = '01'
    mouseFolder = './Log/' + 'mouse_' + mouse_ID + '/'
    dateFolder = mouseFolder + date.today().strftime("%m_%d_%Y")

    if not (os.path.isdir(mouseFolder)):
        os.mkdir(mouseFolder)

    if not (os.path.isdir(dateFolder)):
        os.mkdir(dateFolder)

    storePath = dateFolder + '/' + session_ID + '/'
    if not (os.path.isdir(storePath)):
        os.mkdir(storePath)

    storeFilePath = storePath + 'mouse_' + mouse_ID + '_' + date.today().strftime("%m-%d-%Y") + '_' + session_ID + '.mkv'
    stop_signal = multiprocessing.Value('i', 0)

    num_points = 50
    speed_shared = multiprocessing.RawArray('d', (2*num_points))

    record(stop_signal, storeFilePath, speed_shared, camera_ID=(4, 2))

