import os
from datetime import date
import numpy as np
from scipy.stats import truncnorm


def create_storage_folder(logfolder_path='~/D_DRIVE/Video_DATA/Log/', mouse_ID='test_01', testRun=1, session_ID='01'):
    mouseFolder = os.path.expanduser(logfolder_path + 'mouse_' + mouse_ID + '/')
    dateFolder = mouseFolder + date.today().strftime("%m_%d_%Y")

    suffix = ''
    if not testRun:
        ss = int(1)
        while os.path.isdir(dateFolder + '/' + session_ID + suffix):
            suffix = '_' + str(ss)
            ss += 1

    storePath = dateFolder + '/' + session_ID + suffix + '/'
    videoFilePath = storePath + 'mouse_' + mouse_ID + '_' + \
                    date.today().strftime("%m-%d-%Y") + '_' + session_ID  + suffix + '_cam1.mkv'

    if not (os.path.isdir(mouseFolder)):
        os.mkdir(mouseFolder)

    if not (os.path.isdir(dateFolder)):
        os.mkdir(dateFolder)

    if not (os.path.isdir(storePath)):
        os.mkdir(storePath)

    return storePath, videoFilePath


def get_truncated_normal_distribution(mean_V=45, variation=10, sample_number=50, range_V=(30, 60), step_size=5):
    mean_V = mean_V / step_size
    range_V = np.array(range_V)/step_size
    scale = mean_V * (variation / 100)**0.5
    a, b = tuple((range_V - mean_V) / scale)
    return np.int8(truncnorm.rvs(a, b, size=sample_number)*scale + mean_V)*step_size

