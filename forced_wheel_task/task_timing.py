import numpy as np
from datetime import datetime
import platform
import glob
import matplotlib.pyplot as plt
import pandas as pd
import platform, sys


def get_time_cam(time_cam, frame_number_cam):
    t_pawData = np.array([])
    tt_pre = 0
    frame_pre = 0
    for ii in range(time_cam.shape[0]):
        time_steps = np.linspace(tt_pre, time_cam[ii], np.uint64(frame_number_cam[ii] - frame_pre))
        t_pawData = np.concatenate((t_pawData, time_steps))
        tt_pre = time_cam[ii]
        frame_pre = frame_number_cam[ii]

    return t_pawData


def get_task_timing(explog, video_log):
    # Get start and end of trial from exp log file
    start_time = []
    end_time = []
    trial_number = len(explog)-1
    for trial in range(trial_number):
        kk = 0
        while True:
            try:
                explog_string = explog[trial+1][kk][1].split(':')[0]
                if explog_string == 'SS':
                    break
            except IndexError as e:
                print(f"{e}")
                print('Setting index for SS')
                kk = 5
                break
            kk += 1
        start_time.append(explog[trial+1][kk][0])

        kk = 0
        while True:
            if explog[trial+1][kk][1].split(':')[0] == 'EN':
                break
            kk += 1
        end_time.append(explog[trial+1][kk][0])

    video_log_array = map(np.array, video_log[1])
    video_log_array = np.array(list(video_log_array))
    first_frame_time = video_log[0][0][0]
    if len(video_log_array.shape) == 1:
        video_log_array = video_log_array.reshape(-1, 1)

    def frame_number_from_time(list_of_time_stamps, first_frame_time, video_log_array_cam):
        frame_list_cam1 = []
        frame_list_cam2 = []
        time_list_cam1 = []
        time_list_cam2 = []
        for ss in list_of_time_stamps:
            time_diff = (datetime.strptime(ss, '%Y-%m-%d %H:%M:%S.%f') -
                         datetime.strptime(first_frame_time, '%Y-%m-%d %H:%M:%S.%f')).total_seconds()
            frame_list_cam1.append(np.abs(video_log_array_cam - time_diff).argmin())

        frame_list_cam1 = np.array(frame_list_cam1)

        return frame_list_cam1

    paw_data = {}
    for ii in range(video_log_array.shape[1]):
        frame_of_start_time = frame_number_from_time(start_time, first_frame_time, video_log_array[:, ii])
        frame_of_end_time = frame_number_from_time(end_time, first_frame_time, video_log_array[:, ii])

        start_time_cam = video_log_array[frame_of_start_time, 0]
        end_time_cam = video_log_array[frame_of_end_time, 0]

    #     last_frame_number = np.array([video_log_array.shape[0]])
    #     last_frame_time_cam1 = np.array([video_log_array[-1, 0]])
    #     last_frame_time_cam2 = np.array([video_log_array[-1, 1]])
    #     frame_number_cam1 = np.sort(np.concatenate((frame_of_start_time_cam1,
    #                                                 frame_of_end_time_cam1, last_frame_number)))
    #     frame_number_cam2 = np.sort(np.concatenate((frame_of_start_time_cam2,
    #                                                 frame_of_end_time_cam2, last_frame_number)))
    #     time_cam1 = np.sort(np.concatenate((start_time_cam1, end_time_cam1, last_frame_time_cam1)))
    #     time_cam2 = np.sort(np.concatenate((start_time_cam2, end_time_cam2, last_frame_time_cam2)))
    #     paw_data['t_pawDataR'] = get_time_cam(time_cam1, frame_number_cam1) - start_time_cam1[0]
    #     paw_data['t_pawDataL'] = get_time_cam(time_cam2, frame_number_cam2) - start_time_cam2[0]
        if ii == 1:
            paw_data['taskStartTimeL'] = start_time_cam - start_time_cam[0]
            paw_data['taskEndTimeL'] = end_time_cam - start_time_cam[0]
            paw_data['t_pawDataL'] = video_log_array[:, ii] - start_time_cam[0]
        elif ii == 0:
            paw_data['taskStartTimeR'] = start_time_cam - start_time_cam[0]
            paw_data['taskEndTimeR'] = end_time_cam - start_time_cam[0]
            paw_data['t_pawDataR'] = video_log_array[:, ii] - start_time_cam[0]

    return paw_data


def get_timing_from_logandsync_folder(logandsync_folder):
    videolog_path = logandsync_folder + 'video*.npy'
    explog_path = logandsync_folder + '*session_log.npy'

    videolog_file = glob.glob(videolog_path)[0]
    video_log = np.load(videolog_file, allow_pickle=True)

    explog_file = glob.glob(explog_path)[0]
    explog = np.load(explog_file, allow_pickle=True)

    paw_data = get_task_timing(explog, video_log)
    t_pawDataR = paw_data['t_pawDataR']
    if 't_pawDataL' in paw_data:
        t_pawDataL = paw_data['t_pawDataL']
    else:
        t_pawDataL = t_pawDataR
    fps = int(1/np.diff(t_pawDataR).mean())
    return t_pawDataL, t_pawDataR, fps


def get_pawpositions(pawposition_file):
    pawPosition = pd.read_hdf(pawposition_file)
    DLC_keys = [key for key in pawPosition.keys()]

    likelihood_count = 0
    for ii in range(len(DLC_keys)):
        if DLC_keys[ii][2] == 'likelihood':
            likelihood_count += 1

    bodypart_number = likelihood_count

    paw_data = {}

    # Near paw data
    for ii in range(bodypart_number):
        net_name = DLC_keys[(ii - 1) * 3 + 1][0]
        bodypart_name = DLC_keys[(ii - 1) * 3 + 1][1]
        paw_data[bodypart_name + 'x'] = np.array(pawPosition[net_name, bodypart_name, 'x'])
        paw_data[bodypart_name + 'y'] = np.array(pawPosition[net_name, bodypart_name, 'y'])

        if paw_data[bodypart_name + 'x'].mean() > 240:
            paw_data[bodypart_name + 'x'] = np.abs(640 - paw_data[bodypart_name + 'x'])

        paw_data[bodypart_name + 'x'][np.where(paw_data[bodypart_name + 'x'] > 240)[0]] = np.nan

    return paw_data



if __name__ == '__main__':
    if platform.system() == 'Windows':
        remote_drive = 'K:/'
    else:
        remote_drive = '/home/monzy/Imaging_Computer/'

    data_folder = mouse_folder = remote_drive + 'SPD_Project/SPD_08/Photometry/SPD_08_093022_16/'
    print(data_folder)
    videolog_path = data_folder + 'logandsync/' + 'video*.npy'
    explog_path = data_folder + 'logandsync/' + '*session_log.npy'

    videolog_file = glob.glob(videolog_path)[0]
    video_log = np.load(videolog_file, allow_pickle=True)

    explog_file = glob.glob(explog_path)[0]
    explog = np.load(explog_file, allow_pickle=True)

    paw_data = get_task_timing(explog, video_log)
    print(np.where(np.uint16(paw_data['t_pawDataL']) == int(0))[0])
    # print(np.diff(t_pawDataR).mean())
    plt.plot(paw_data['t_pawDataL'])
    plt.plot(paw_data['t_pawDataL_raw'])
    plt.show()


