import cv2
from datetime import date, datetime, timedelta
import os
from . import webcamvideostream as CS
import multiprocessing
import time
import numpy as np


def record(stop_signal,storeFilePath, camera_ID = (0, ), width=320, height=240, fps=200):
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
    frame_delay = 0.1
    first_frame_timestamp = ''
    while True:
        if first_frame_timestamp == '':
            first_frame_timestamp = capture.first_frame_timestamp
            session_timings.append((str(first_frame_timestamp), 'first_frame_timestamp'))
        else:
            if stop_signal.value == 1 or cv2.waitKey(1) == 27:
                frame_timings = capture.dt
                break

            if time.time() - t1 > frame_delay:
                ret, frame, frame_number, time_frame = capture.read()
                if ret:
                    t1 = time.time()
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
    record(stop_signal, storeFilePath, camera_ID=(2, 4))

