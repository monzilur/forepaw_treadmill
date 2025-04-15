import glob,  os
from datetime import datetime
import numpy as np

list_of_all_photometry_folders = glob.glob('/home/monzy/Dropbox/Exp_data_Cornell/DLS_data_backup/november_2023_data/mouse_*/**/**/**/*.tin')
format_str = '%y%m%d%H%M%S'  # yymmddHHMMSS
format_str_log = '%Y-%m-%d %H:%M:%S.%f'

for path in list_of_all_photometry_folders:
    date_str = path.split('/')[-1].split('-')[-2]
    time_str = path.split('/')[-1].split('-')[-1].split('.')[0]
    datetime_str = date_str + time_str
    datetime_obj_photometry = datetime.strptime(datetime_str, format_str)
    photometry_timestamp = datetime_obj_photometry.timestamp()
    try:
        path_video_log = glob.glob('/'.join(path.split('/')[:-1]) + '/logandsync/video*.npy')[0]
        video_log = np.load(path_video_log, allow_pickle=True)[0]
        datetime_obj_log = datetime.strptime(video_log[0][0], format_str_log)
        log_timestamp = datetime_obj_log.timestamp()

        if np.abs(photometry_timestamp - log_timestamp) < 500:
            continue

        path_session_log = glob.glob('/'.join(path.split('/')[:-1]) + '/logandsync/*cam1.mkv')[0]
        if np.abs(os.path.getmtime(path) - os.path.getmtime(path_session_log)) < 500:
            continue

        print(path, ' : ')
        print(str(datetime_obj_photometry),
              ' : ', str(datetime_obj_log),
              ' : ', photometry_timestamp - log_timestamp)

        print(datetime.fromtimestamp(os.path.getmtime(path)),
              ' : ', datetime.fromtimestamp(os.path.getmtime(path_session_log)),
              ' : ', os.path.getmtime(path) - os.path.getmtime(path_session_log))
    except Exception as e:
        print(path, ' : ')
        print(str(datetime_obj_photometry),
              ' : ', str(datetime_obj_log),
              ' : ', photometry_timestamp - log_timestamp)
        print(e)

