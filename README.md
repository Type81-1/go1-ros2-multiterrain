# Go1 四足机器人多地形运动仿真

Go1 从平地起步，先登上四级台阶，在箭头平台上调整步态，再爬过 8° 斜坡，越过格纹线后停稳。全程累计爬升 **22.65 cm**。

![Gazebo 实录：Go1 先登阶、再上坡并停车](images/go1-stairs-ramp.gif)

Gazebo Classic 11 实录 · 20 帧/秒 · ROS 2 Humble · [运行指南](QUICKSTART.md)

## 运行演示

在装有 ROS 2 Humble 和 Gazebo Classic 11 的 Ubuntu 22.04 中，从仓库根目录运行以下命令。首次启动会编译插件。窗口打开后按空格开始，关闭窗口结束演示。

~~~bash
bash Go1-ros-test/demo.sh
~~~

无图形界面时，运行以下命令完成组合路线仿真并检查结果。

~~~bash
bash Go1/combined/run.sh
~~~

## 在哪里切换步态

[控制器](Go1/combined/combined.cc) 读取 Gazebo 世界坐标系中的机身中心 X。前足在机身前方，所以控制器会提前准备登阶和爬坡。下表将地形边界和[状态触发位置](Go1/combined/route.sh)分开列出。

| 路段 | 地形范围 X（m） | 控制动作 |
| --- | --- | --- |
| 起步与登阶 | 台阶 0.35～1.43 | 站立 2 s 后起步，X 达到 0.08 m 进入登阶状态。步频 3.6 Hz，抬腿 36 mm |
| 平台 | 1.43～1.94 | 在 1.45～1.70 m 内逐步降低步频和抬腿高度，短暂后摆时保留过渡进度 |
| 上坡 | 1.94～2.84 | 从 1.70 m 开始使用 3 Hz、26 mm 的爬坡步态 |
| 停车 | 2.84～4.14 | 3.080 m 进入终点区，3.405 m 触发停车，维持关节反馈 |

每级台阶高 2.5 cm、进深 27 cm。斜坡水平投影长 0.90 m，抬升约 12.65 cm。状态机适用于沿 X 轴单向前进的已知路线。调整[地形尺寸](Go1/combined/terrain.py)时，需要同步修改触发阈值和校验条件。

## 四场景实验

| 场景 | 末帧 X（m） | 最大侧偏（cm） | 最大横滚 | 最大俯仰 |
| --- | ---: | ---: | ---: | ---: |
| 平地 | 0.7847 | 1.33 | 1.82° | 0.97° |
| 斜坡 | 1.7289 | 2.19 | 3.32° | 11.86° |
| 台阶 | 1.7278 | 3.26 | 6.69° | 11.67° |
| 组合 | 3.4092 | 3.26 | 6.69° | 11.67° |

[主实验](data/batch/summary.txt)和[独立复测](data/retest/summary.txt)均通过四场景检查。组合实验的横滚和俯仰峰值均出现在登阶段。主实验从触发停车到停稳又向前移动约 4.2 mm，末尾 2 s 的最大水平漂移为 0.010 mm。

![组合路线机身高度和横向偏移](images/course.png)

### 晚起步一秒会怎样？

将初始站立从 2 s 延长到 3 s，[标准组](data/fsm/standard/states.csv)和[延迟组](data/fsm/delayed/states.csv)分别在 16.64575 s 和 17.45850 s 触发停车，触发位置均约为 3.40502 m。两组最终停在 3.4092 m 和 3.4028 m，相差约 6.4 mm。

![两种起步时间下的状态切换位置](data/fsm/comparison.png)

[校验脚本](Go1-ros-test/verify_all.py)检查姿态、漂移、轨迹采样、足端落点和状态顺序。足端靠近地表只能说明位置符合要求，不能直接判断承重或打滑。每次批测保存一帧关节消息，用于核对 12 个关节的数据完整性。

## 模型来源

Go1 的 URDF 和网格来自 [Unitree Robotics](https://github.com/unitreerobotics/unitree_ros/tree/master/robots/go1_description)，模型使用条款见 [BSD 3-Clause 许可](Go1/UNITREE-LICENSE.txt)和[来源说明](NOTICE.txt)。
