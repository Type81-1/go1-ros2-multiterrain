import xml.etree.ElementTree as E
import math,os
w=E.parse('../flat.world')
root=w.find('world')
root.find('model/plugin').set('filename','libslope.so')
root.remove(root.find("model[@name='metre_scale']"))
root.find('gui/camera/pose').text='1.72 -2.65 1.08 0 0.27 1.87'
angle=math.radians(float(os.getenv('ANGLE',8)))
x0=.34
span=.9
rise=span*math.tan(angle)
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
d=.035
box('ramp',x0+span/2+d*math.sin(angle),0,rise/2-d*math.cos(angle),f'{span/math.cos(angle)} 1.12 {2*d}',-angle,'0.035 0.56 0.56 1')
box('landing',x0+span+.72,0,rise/2,f'1.44 1.12 {rise}',0,'0.095 0.13 0.19 1')
for side in [-1,1]:
    for i in range(10):
        box(f'tick{side}_{i}',x0+i*.1,.49*side,i*.1*math.tan(angle)+.001,'.015 .113 .001',-angle,'0.98 0.96 0.84 1',False)
    box(f'edge{side}',x0+span+.72,.51*side,rise+.001,'1.42 .018 .001',0,'1 1 1 1',False)
w.write('slope.world')
