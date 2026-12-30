import xml.etree.ElementTree as E
from pathlib import Path
r=E.parse('go1.urdf').getroot()
for node in list(r):
    if node.tag in ('gazebo','transmission'): r.remove(node)
for m in r.iter('mesh'):
    m.set('filename','file://' + str(Path.cwd()/m.get('filename').split('go1_description/')[1]))
g=E.SubElement(r,'gazebo')
E.SubElement(g,'plugin',name='go1_pd',filename='libgo1.so')
s=E.SubElement(g,'plugin',name='go1_states',filename='libgazebo_ros_joint_state_publisher.so')
E.SubElement(s,'update_rate').text='50'
for j in r.findall('joint'):
    if j.get('type')=='revolute': E.SubElement(s,'joint_name').text=j.get('name')
E.ElementTree(r).write('sim.urdf')


import subprocess
model=E.fromstring(subprocess.check_output(['gz','sdf','-p','sim.urdf'])).find('model')
E.SubElement(model,'pose').text='0 0 0.326 0 0 0'
world=E.parse('/usr/share/gazebo-11/worlds/empty.world')
world.getroot().set('version','1.7')
world.find('world').append(model)
physics=E.SubElement(world.find('world'),'physics',type='ode',name='fine')
E.SubElement(physics,'max_step_size').text='0.00025'
E.SubElement(physics,'real_time_update_rate').text='0'
ode=E.SubElement(physics,'ode')
E.SubElement(E.SubElement(ode,'solver'),'type').text='world'
gui=E.SubElement(world.find('world'),'gui')
cam=E.SubElement(gui,'camera',name='user_camera')
E.SubElement(cam,'pose').text='1.25 -1.72 0.79 0 0.29 2.02'
# Rubber feet with finite contact stiffness and damping.
for c in model.iter('collision'):
    if '_foot_collision' in c.get('name',''):
        surf=E.SubElement(c,'surface')
        contact=E.SubElement(E.SubElement(surf,'contact'),'ode')
        E.SubElement(contact,'kp').text='100000'
        E.SubElement(contact,'kd').text='120'
        friction=E.SubElement(E.SubElement(surf,'friction'),'ode')
        for axis in ['mu','mu2']: E.SubElement(friction,axis).text='0.6'
# Visual-only distance marks, 10 cm spacing and longer ticks every half metre.
track=E.SubElement(world.find('world'),'model',name='metre_scale')
E.SubElement(track,'static').text='true'
link=E.SubElement(track,'link',name='marks')
def mark(x,y,length,width,color):
    v=E.SubElement(link,'visual',name='v'+str(len(link)))
    E.SubElement(v,'pose').text=f'{x} {y} 0.001 0 0 0'
    E.SubElement(E.SubElement(E.SubElement(v,'geometry'),'box'),'size').text=f'{length} {width} 0.001'
    mat=E.SubElement(v,'material')
    for tag in ['ambient','diffuse']: E.SubElement(mat,tag).text=color
for side in [-1,1]:
    mark(.45,.38*side,2.3,.012,'0.05 0.33 0.54 1')
    for i in range(-6,16):
        mark(.1*i,.42*side,.012,.086 if i%5==0 else .04,'0.05 0.16 0.22 1')
world.write('flat.world')
