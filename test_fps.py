import sys
import numpy as np
import cv2
import time
print('CV2 version: ', cv2.__version__)


def get_capture(camera_ID=0, width=640, height=480, fps=240):
    capture = cv2.VideoCapture(camera_ID, cv2.CAP_V4L2)
    capture.set(cv2.CAP_PROP_FRAME_WIDTH, int(width))
    capture.set(cv2.CAP_PROP_FRAME_HEIGHT, int(height))
    capture.set(cv2.CAP_PROP_FPS, fps)
    set_width = capture.get(cv2.CAP_PROP_FRAME_WIDTH)
    set_height = capture.get(cv2.CAP_PROP_FRAME_HEIGHT)
    set_fps = capture.get(cv2.CAP_PROP_FPS)
    set_fourcc = 'MJPG'
    capture.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*set_fourcc))
    print(f'Capturing {set_width}x{set_height} {set_fourcc} at {set_fps} FPS ...')
    return capture, int(set_width), int(set_height), int(set_fps)


def camera_test(stop_signal, camera_ID=(2,4), width=320, height=240, fps=204):
    capture, set_width, set_height, set_fps = get_capture(camera_ID=camera_ID[0], width=width, height=height, fps=fps)
    capture2, set_width, set_height, set_fps = get_capture(camera_ID=camera_ID[1], width=width, height=height, fps=fps)

    fourcc = cv2.VideoWriter_fourcc(*'x264')
    videoWriter = cv2.VideoWriter('video.mkv', fourcc,
                                  int(set_fps), (int(set_width), 2*int(set_height)))

    ret, frame = capture.read()
    ret2, frame2 = capture2.read()
    t1 = time.time()
    ff = 0
    dt2 = []
    while True:
        ret = capture.grab()
        ret2 = capture2.grab()
        t2 = time.time()
        _, frame = capture.retrieve(image=frame)
        _, frame2 = capture2.retrieve(image=frame2)
        dt2.append(time.time() - t2)
        if ret or ret2:
            videoWriter.write(np.concatenate([frame, frame2]))
            ff += 1
        if ff >= 2000:
            break

    print('Frame rate: ', ff / (time.time() - t1))
    print(1/np.array(dt2).mean())
    capture.release()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    stop_signal = 0
    if len(sys.argv) > 1:
        camera_ID = (int(sys.argv[1]), int(sys.argv[2]))
    else:
        camera_ID = (2, 4)
    camera_test(stop_signal, camera_ID=camera_ID)
