import time
import numpy as np
import keyboard

gap = 20
session = 30
number_of_sessions = 2

t1 = time.time()
pre_ss = 0
jj = 0
remaining_time = gap

while True:
    elapsed_time = (time.time() - t1) / 60
    ss = np.floor(elapsed_time / (gap + session)) + 1

    if keyboard.is_pressed("q"):
        print('Skip 1 min ... ')
        t1 -= 60
    elif keyboard.is_pressed("a"):
        print('Rewind 1 min ... ')
        t1 += 60

    if ss >= number_of_sessions + 1:
        print('Behavior experiment finished! Do a structural scan if you have not done it already ... ')
        break

    if elapsed_time < ss * gap + (ss-1) * session:
        if ss - pre_ss >= 1:
            print("                                                    ", end='\r')
            print('Gap', str(ss), ':')
            jj = 1
        remaining_time = (ss * gap + (ss-1) * session - elapsed_time)
        print('Gap time remaining ' + '%.2f' % remaining_time + ' mins. Press q or a to skip or rewind the clock', end='\r')
    elif elapsed_time < ss * (gap + session):
        if jj:
            print("                                                    ", end='\r')
            print('Session', str(ss), ':')
            jj = 0
        remaining_time = (ss * (gap + session) - elapsed_time)
        print('Session time remaining ' + '%.2f' % remaining_time + ' mins. Press q or a to skip or rewind the clock', end='\r')

    pre_ss = ss
    time.sleep(0.1)
