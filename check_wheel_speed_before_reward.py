import os, glob, copy, platform, sys
import numpy as np
import matplotlib.pyplot as plt

dropbox = glob.glob(os.getenv('HOME') + '/Dropbox/')[0]
sys.path.append(dropbox + 'MR_Python_Libraries/M1_DLS_behavior/')
import event_aligned_plot_functions as pf
import prettyplot as prplt

session_folder = '/home/monzy/Log/mouse_SCPO_22/03_29_2024/**/logandsync/'
session_folder = '/home/monzy/Log/mouse_SCPO_22/04_01_2024/**/'
lickdata = np.load(glob.glob(session_folder + '*lickdata.npy')[0], allow_pickle=True)
licktimestamp = np.load(glob.glob(session_folder + '*licktimestamp.npy')[0], allow_pickle=True)
explog = np.load(glob.glob(session_folder + '*session_log.npy')[0], allow_pickle=True)

lickcounts = copy.deepcopy(lickdata[200:, 2])
lick_tt = copy.deepcopy(lickdata[200:, 0])
lick_tt = np.cumsum(np.diff(lick_tt)) / 1000 + lickdata[200, 3] - 0.005
wheel_speed = copy.deepcopy(lickdata[201:, 1])

lickcounts = np.diff(lickcounts)
lickcounts = np.uint8(lickcounts)
click_tt = np.array([float(event[1][1].split(':')[1]) for event in explog[1:]])
lick_tt = lick_tt - click_tt[0]
click_tt = click_tt - click_tt[0]

wheel_speed_positive = np.zeros(wheel_speed.shape)
wheel_speed_positive[wheel_speed >= 0] = wheel_speed[wheel_speed >= 0]

nice_lick_tt = np.linspace(lick_tt[0], lick_tt[-1], int((lick_tt[-1] - lick_tt[0])/0.02))
nice_wheel_speed = np.interp(nice_lick_tt, lick_tt, wheel_speed)

tt, traces = pf.crop_traces_around_an_event(nice_wheel_speed,
                nice_lick_tt, click_tt,
                extent=[-5, 2], output_fs=20)

fig = plt.figure(figsize=(5,16))
plt.axvline(x=-2, color='gray')
for ii in range(traces.shape[0]):
    plt.plot(tt[ii], traces[ii] + ii*4)

plt.show()
print(session_folder.split('/')[4], session_folder.split('/')[5])
pf.save_figure(fig, 'Log/Figures/wheel_speed_' + session_folder.split('/')[5])
