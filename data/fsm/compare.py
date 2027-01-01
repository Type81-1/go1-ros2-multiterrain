from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import MultipleLocator
import numpy as np
root=Path(__file__).resolve().parent
font=Path('/mnt/c/Windows/Fonts/msyh.ttc')
if font.exists(): font_manager.fontManager.addfont(str(font))
plt.rcParams.update({'font.family':('Microsoft YaHei' if font.exists() else 'Noto Sans CJK JP'),'font.size':10,'axes.unicode_minus':False,'text.color':'#23364B','axes.labelcolor':'#23364B','xtick.color':'#45596A','ytick.color':'#45596A'})
fig,ax=plt.subplots(figsize=(10,5.2))
fig.subplots_adjust(left=.105,right=.86,bottom=.15,top=.78)
fig.text(.1,.902,'Go1  |  起步延迟对状态切换的影响',size=18,weight='bold')
fig.text(.1,.834,'圆点标记机身越过阈值的时刻。延迟起步后，各状态切换时间随之变化，触发位置保持一致。',size=10)
for folder,name,c in [('standard','站立 2 秒','#007C78'),('delayed','站立 3 秒','#D76021')]:
    data=np.loadtxt(root/folder/'pose.csv',delimiter=',',skiprows=1)
    ax.plot(data[:,0],data[:,1],color=c,label=name,lw=2.0)
    with (root/folder/'states.csv').open() as f: events=list(csv.DictReader(f))[2:]
    ax.scatter([float(r['t']) for r in events],[float(r['x']) for r in events],color=c,s=52,edgecolor='white',zorder=4)
for x,label in zip([.08,1.45,1.70,3.08,3.405],['登阶准备','平台过渡','爬坡准备','终点区','停止']):
    ax.axhline(x,color='#b2c0cd',ls='--',lw=.7,zorder=0)
    ax.text(20.25,x,f'{label}   {x:g} m',va='center',fontsize=9)
ax.set(xlim=(0,20),ylim=(-.18,3.7),xlabel='仿真时间 (s)',ylabel='机身 X 坐标 (m)')
ax.xaxis.set_major_locator(MultipleLocator(2))
ax.spines[['right','top']].set_visible(False)
ax.legend(loc='upper left',ncol=2,frameon=False)
fig.savefig(root/'comparison.png',dpi=160)
