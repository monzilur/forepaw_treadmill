import cv2
import time
import multiprocessing
import sys


def get_capture(camera_ID=1, width=640, height=480, fps=240):
    capture = cv2.VideoCapture(camera_ID, cv2.CAP_V4L2)
    capture.set(cv2.CAP_PROP_FRAME_WIDTH, int(width))
    capture.set(cv2.CAP_PROP_FRAME_HEIGHT, int(height))
    capture.set(cv2.CAP_PROP_FPS, fps)
    set_width = capture.get(cv2.CAP_PROP_FRAME_WIDTH)
    set_height = capture.get(cv2.CAP_PROP_FRAME_HEIGHT)
    set_fps = capture.get(cv2.CAP_PROP_FPS)
    set_fourcc = 'MJPG'
    capture.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*set_fourcc))
    print(f'Capturing camera {camera_ID} : {set_width}x{set_height} {set_fourcc} at {set_fps} FPS ...')
    return capture, int(set_width), int(set_height), int(set_fps)


def camera_test(stop_signal, camera_ID=1, width=640, height=480, fps=30):
    capture, set_width, set_height, set_fps = get_capture(camera_ID=camera_ID, width=width, height=height, fps=fps)
    while True:
        ret, frame = capture.read()
        if ret:
            cv2.imshow('Camera: ' + str(camera_ID), frame)
        if cv2.waitKey(1) == 27 or stop_signal.value == 1:
            stop_signal.value = 1
            break

    capture.release()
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
        camera_ID = int(sys.argv[1])
    else:
        camera_ID = 1
    p1 = multiprocessing.Process(name='p1', target=camera_test, args=(stop_signal,camera_ID))
    p2 = multiprocessing.Process(name='p2', target=stop_watch, args=(stop_signal,))
    # camera_test(camera_ID=1, width=640, height=480, fps=120)
    p1.start()
    p2.start()

