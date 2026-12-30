import xml.etree.ElementTree as E
import math,os
w=E.parse('../flat.world')
root=w.find('world')
root.find('model/plugin').set('filename','libstairs.so')
root.remove(root.find("model[@name='metre_scale']"))
root.find('gui/camera/pose').text='1.72 -2.65 1.08 0 0.27 1.87'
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

start=.35
depth=.27
height=float(os.getenv('RISE','.025'))
for i in range(4):
    x=start+i*depth
    length=depth if i<3 else 1.3
    h=(i+1)*height
    color=['0.10 0.31 0.52 1','0.14 0.46 0.68 1','0.12 0.36 0.58 1','0.13 0.52 0.41 1'][i]
    box(f'step_{i+1}',x+length/2,0,h/2,f'{length} 1.0 {h}',0,color)
    box(f'lip_{i+1}',x+.012,0,h+.0006,'.022 1.0 .001',0,'1 .68 .12 1',False)
w.write('stairs.world')
