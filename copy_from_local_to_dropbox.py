import glob, shutil

dest_parent = '/home/monzy/Dropbox/Test_Codes/Transfer/'
date_folders = date_folders = glob.glob('/home/monzy/Log_openfield/**/05_14_2024')
# date_folders = glob.glob('/home/monzy/Log_openfield/mouse_SCPO_[1][7-9]/12_19_2023') + \
#                   glob.glob('/home/monzy/Log_openfield/mouse_SCPO_[2][0-5]/12_19_2023')

for folder in date_folders:
    dest = dest_parent + '/'.join(folder.split('/')[-2:])
    print(folder, ' to ', dest)
    shutil.copytree(folder, dest)

