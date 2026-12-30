import xml.etree.ElementTree as E
import math,os
w=E.parse('../flat.world')
root=w.find('world')
root.find('model/plugin').set('filename','libcombined.so')
root.remove(root.find("model[@name='metre_scale']"))
root.find('gui/camera/pose').text='2.43 -4.04 1.49 0 0.28 1.74'
track=E.SubElement(root,'model',name='ascent')
E.SubElement(track,'static').text='true'
link=E.SubElement(track,'link',name='course')
def box(name,x,y,z,size,pitch,color,solid=True):
    for kind in (['visual','collision'] if solid else ['visual']):
        v=E.SubElement(link,kind,name=name+'_'+kind)
        E.SubElement(v,'pose').text=f'{x} {y} {z} 0 {pitch} 0'
        E.SubElement(E.SubElement(E.SubElement(v,'geometry'),'box'),'size').text=size
        if kind=='visual':
            m=E.SubElement(v,'material')
            for k in ['ambient','diffuse']: E.SubElement(m,k).text=color

start=float(os.getenv("STAIR_X","2.02"))
angle=math.radians(8)
rise=.9*math.tan(angle)
d=.035
box('ramp',.79+d*math.sin(angle),0,rise/2-d*math.cos(angle),f'{.9/math.cos(angle)} 1.12 .07',-angle,'0.16 0.46 0.64 1')
box('landing',(1.24+start)/2,0,rise/2,f'{start-1.24} 1.12 {rise}',0,'0.18 0.38 0.46 1')
for side in [-1,1]:
    for i in range(10):
        box(f'tick{side}_{i}',.34+i*.1,.49*side,i*.1*math.tan(angle)+.001,'.015 .113 .001',-angle,'1 .83 .3 1',False)
    box(f'edge{side}',(1.24+start)/2,.51*side,rise+.001,f'{start-1.24} .018 .001',0,'1 1 1 1',False)
depth=.27
height=float(os.getenv('RISE','.025'))
for i in range(4):
    x=start+i*depth
    length=depth if i<3 else 1.3
    h=rise+(i+1)*height
    color=['0.10 0.31 0.52 1','0.14 0.46 0.68 1','0.12 0.36 0.58 1','0.13 0.52 0.41 1'][i]
    box(f'step_{i+1}',x+length/2,0,h/2,f'{length} 1.0 {h}',0,color)
    box(f'lip_{i+1}',x+.012,0,h+.0006,'.022 1.0 .001',0,'1 .68 .12 1',False)
w.write('combined.world')
