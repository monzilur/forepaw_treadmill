import cv2
import time
import multiprocessing
import sys
from camera_test import get_capture


def camera_test_multiCamera(stop_signal, camera_ID=(1, 2, 3), width=320, height=240, fps=30):
    capture, set_width, set_height, set_fps = get_capture(camera_ID=camera_ID[0], width=width, height=height, fps=fps)
    capture2, set_width, set_height, set_fps = get_capture(camera_ID=camera_ID[1], width=width, height=height, fps=fps)
    capture3, set_width, set_height, set_fps = get_capture(camera_ID=camera_ID[2], width=640, height=360, fps=30)
    t1 = time.time()
    while True:
        if time.time() - t1 > 0.1:
            capture.grab()
            capture2.grab()
            capture3.grab()
            t1 = time.time()
            ret, frame = capture.retrieve()
            ret2, frame2 = capture2.retrieve()
            ret3, frame3 = capture3.retrieve()
            if ret and ret2 and ret3:
                frame_combo = cv2.vconcat([cv2.hconcat([frame2, frame]), frame3])
                cv2.imshow('video', frame_combo)
            if cv2.waitKey(1) == 27:
                stop_signal.value = 1
                break

    capture.release()
    capture2.release()
    capture3.release()
    cv2.destroyAllWindows()


def stop_watch(stop_signal):
    t0 = time.time()
    elapsed_time = 0
    while True:
        print('Elasped time: ' + "{:.2f}".format(elapsed_time) + ' minutes', end='\r')
        elapsed_time = (time.time() - t0) / 60
        if stop_signal.value == 1:
            break


if __name__ == '__main__':
    stop_signal = multiprocessing.Value('i', 0)

    if len(sys.argv) > 1:
        leftcamera_ID = int(sys.argv[1])
        rightcamera_ID = int(sys.argv[2])
        frontcamera_ID = int(sys.argv[3])
    else:
        leftcamera_ID = 0
        rightcamera_ID = 4
        frontcamera_ID = 2
    camera_ID = (rightcamera_ID, leftcamera_ID, frontcamera_ID)
    p1 = multiprocessing.Process(name='p1', target=camera_test_multiCamera, args=(stop_signal,camera_ID))
    p2 = multiprocessing.Process(name='p2', target=stop_watch, args=(stop_signal,))
    p1.start()
    p2.start()

