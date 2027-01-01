import math,csv
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from pathlib import Path
font=Path('/mnt/c/Windows/Fonts/msyh.ttc')
if font.exists(): font_manager.fontManager.addfont(str(font))
plt.rcParams.update({'font.family':('Microsoft YaHei' if font.exists() else 'Noto Sans CJK JP'),'axes.unicode_minus':False,'font.size':11})
t,x,y,z,roll,pitch,yaw=np.loadtxt('pose.csv',delimiter=',',skiprows=1).T
rise=.9*math.tan(math.radians(8))
fig,(a,b)=plt.subplots(2,1,figsize=(11,6.2),gridspec_kw={'height_ratios':[1.5,1]})
fig.subplots_adjust(left=.09,right=.96,top=.81,bottom=.12,hspace=.52)
fig.text(.09,.913,'Go1  连续多地形行走',fontsize=20,color='#163349',weight='bold')
fig.text(.09,.858,'Gazebo 仿真实测    /    4 级台阶    /    8° 斜坡    /    累计爬升 22.65 cm',color='#476374')
for ax in (a,b):
    ax.spines[:].set_visible(False)
    ax.grid(axis='y',color='#dce5eb')
    ax.tick_params(length=0,pad=6,colors='#445e72')
    ax.set_axisbelow(True)
edges=[0,.35,.62,.89,1.16,1.43,1.94,2.84,3.62]
levels=[0,.025,.05,.075,.1,.1,.1,.1+rise]
for i,(l,r) in enumerate(zip(edges,edges[1:])):
    h=[.1,.1+rise] if i==6 else [levels[i]]*2
    a.fill_between([l,r],0,np.array(h)*100,color=['#334155','#ed6726','#ff9636','#ed6726','#ff9636','#334155','#138985','#334155'][i])
a.plot(x,z*100,color='#105d7b',lw=1.9)
a.set(xlim=(-.06,3.62),ylim=(-1,67),ylabel='高度 (cm)',xlabel='前进距离 (m)')
for xx,txt in [(.14,'平地'),(.89,'台阶'),(1.68,'过渡平台'),(2.39,'斜坡'),(3.22,'终点平台')]:
    a.text(xx,62,txt,ha='center',color='#334e60')
a.text(.15,21,'机身轨迹',color='#105d7b')
b.plot(t,y*100,color='#117763',lw=1.7)
b.axhline(0,color='#8096a4',lw=.65)
b.set(xlim=(0,21),ylim=(-6,6),ylabel='横向偏移 (cm)',xlabel='仿真时间 (s)')
k=np.argmax(abs(y))
b.annotate(f'最大侧偏 {abs(y[k])*100:.2f} cm',(t[k],100*y[k]),xytext=(15,3.5),arrowprops={'arrowstyle':'->','color':'#425867'},color='#23465b')
fig.savefig('course.png',dpi=145)
