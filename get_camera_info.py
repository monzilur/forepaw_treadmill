from camera_test import camera_test
import multiprocessing

if __name__ == '__main__':
    stop_signal = multiprocessing.Value('i', 0)
    p = []
    for ii in range(5):
        p.append(multiprocessing.Process(name='p1', target=camera_test, args=(stop_signal, 2*ii)))
        p[ii].start()

