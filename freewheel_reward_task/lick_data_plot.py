import numpy as np
import matplotlib.pyplot as plt
import glob


lickdata = np.load(glob.glob('/home/monzy/Dropbox/Cornell_Postdoc/Technology/github_repo_forepaw_running_linux/' + \
                   'Log/mouse_00_test/03_29_2023/00/*_lickdata.npy')[0], allow_pickle=True).item()
plt.plot(np.cumsum(lickdata['lick_timings'][1:])/1000, lickdata['lick'][1:])
plt.show()
print('Total licks: ', lickdata['lick'][1:].sum())





