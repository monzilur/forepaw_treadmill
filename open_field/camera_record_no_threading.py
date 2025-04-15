import cv2
from datetime import date, datetime, timedelta
import os
import multiprocessing
import time
import numpy as np


def record(stop_signal,storeFilePath, camera_ID = 0, write=0, set_fps=10, set_width=640, set_height=480):
    capture = cv2.VideoCapture(camera_ID, cv2.CAP_V4L2)
    capture.set(cv2.CAP_PROP_FRAME_WIDTH, set_width)
    capture.set(cv2.CAP_PROP_FRAME_HEIGHT, set_height)
    set_width = capture.get(cv2.CAP_PROP_FRAME_WIDTH)
    set_height = capture.get(cv2.CAP_PROP_FRAME_HEIGHT)
    acquisition_fourcc = 'MJPG'
    capture.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*acquisition_fourcc))
    print(f'Camera capturing {set_width}x{set_height} {acquisition_fourcc} at {set_fps} FPS ...')
    if write:
        fourcc = cv2.VideoWriter_fourcc(*'x264')
        videoWriter = cv2.VideoWriter(storeFilePath, fourcc,
                set_fps, (int(set_width), int(set_height)))

    frame_delay = 1 / set_fps
    t1 = time.time()
    t3 = time.time()
    _, frame = capture.read()
    session_timings = []
    first_frame_timestamp = ''
    frame_number = 1
    frame_timings = []
    while True:
        if first_frame_timestamp == '':
            first_frame_timestamp = datetime.now()
            session_timings.append((str(first_frame_timestamp), 'first_frame_timestamp'))
            t0 = time.time()
        else:
            if stop_signal.value == 1 or cv2.waitKey(1) == 27:
                break
        if time.time() - t1 > frame_delay:
            ret, frame = capture.read(image=frame)
            t1 = time.time()
            if ret:
                if write:
                    time_frame = time.time() - t0
                    frame_timings.append(time_frame)
                    videoWriter.write(frame)
                    timestamp_frame_string = []
                    # for ii in range(len(time_frame)):
                    timestamp_frame_string.append(str(first_frame_timestamp + timedelta(seconds=time_frame)))#time_frame[ii])))
                    timestamp_frame_string.append(str(frame_number) + ':' + str(time_frame))#time_frame[ii]))
                    session_timings.append(tuple(timestamp_frame_string))
                    frame_number += 1
                if time.time() - t3 > 0.1:
                    cv2.imshow('30Hz Camera', frame)
                    t3 = time.time()

    stop_signal.value = 1
    time.sleep(1)
    if write:
        videoWriter.release()
        session_timings.append((str(datetime.now()), 'session_end'))
        print(f'Camera{camera_ID} recorded for {(time.time() - t0) / 60:0.0f} mins {((time.time() - t0) % 60):0.2f} secs')
        video_log = np.array([session_timings, frame_timings], dtype=object)
        storeFilePath = storeFilePath.split('/')
        storeFilePath[-1] = 'video_log_cam_' + str(camera_ID) + '.npy'
        storeFilePath = '/'.join(storeFilePath)
        np.save(storeFilePath, video_log)
    time.sleep(2)
    capture.release()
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
    record(stop_signal, storeFilePath, camera_ID=3, write=0)

