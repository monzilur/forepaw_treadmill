import glob, os, shutil

session_folders = glob.glob('/home/monzy/Log_openfield/**/**/**/')
# session_folders = glob.glob('/home/monzy/Dropbox/Test_Codes/Transfer/**/**/**/')

for ii, session in enumerate(session_folders):
    # if ii ==1:
    #     break
    print(ii, session)
    files = glob.glob(session + '*.*')
    logandsync_folder = session + 'logandsync'
    if not os.path.isdir(logandsync_folder):
        os.mkdir(logandsync_folder)
    for file in files:
        filename = os.path.split(file)[-1]
        shutil.move(file, logandsync_folder + '/' + filename)

