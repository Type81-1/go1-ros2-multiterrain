# Go1 四足机器人多地形运动仿真

在 ROS 2 Humble 和 Gazebo Classic 11 中，宇树 Go1 从平地起步，爬上 8° 斜坡，经过 78 cm 的过渡平台，再连续登上四级 2.5 cm 台阶，最后停在绿色平台。

![Go1 在 Gazebo 中从平地出发，爬过斜坡和四级台阶，在绿色平台停稳](combined/go1-demo.gif)

[查看仿真动图](combined/go1-demo.gif) · [静态场景图](combined/preview.png) · [实测轨迹](combined/course.png)

## 运行演示

适用于 Ubuntu 22.04 或带 WSLg 的 WSL 2。请先按[环境配置与启动说明](QUICKSTART.md)安装 ROS 2 Humble、Gazebo Classic 11 和编译依赖。建议将仓库放在不含空格的英文路径下。

```bash
git clone https://github.com/Type81-1/go1-ros2-multiterrain.git
cd go1-ros2-multiterrain
bash combined/run.sh gui
```

首次启动会编译 C++ 插件。场景加载完毕后，点击 Gazebo 左下角的播放按钮。运行前请先关闭上一次演示。省略 `gui` 可执行无窗口测试。

| 场景 | 启动命令 | 控制器 |
| --- | --- | --- |
| 平地起步、前进和停止 | `bash run.sh gui` | [go1.cc](go1.cc) |
| [斜坡](slope/) | `bash slope/run.sh gui` | [slope.cc](slope/slope.cc) |
| [连续台阶](stairs/) | `bash stairs/run.sh gui` | [stairs.cc](stairs/stairs.cc) |
| [组合路线](combined/) | `bash combined/run.sh gui` | [combined.cc](combined/combined.cc) |

## 控制方法与实测结果

控制器以对角步态规划足端轨迹，通过逆运动学求取关节目标角，再向 12 个关节施加限幅 PD 力矩。在过渡平台上，步频由 3 Hz 连续调整至 3.6 Hz，抬脚高度指令从 26 mm 增至 40 mm。ROS 2 通过 `/joint_states` 发布关节状态。

两次存档仿真均通过组合路线。水平位移约 3.41 m，累计爬升 22.65 cm，最大侧偏 4.39 cm，终点偏离中线约 0.75 cm。以下命令直接复核存档，无需启动 Gazebo。

```bash
python3 combined/verify.py combined/run17
python3 combined/verify.py combined/run43
```

![机身高度与横向偏移曲线](combined/course.png)

本项目用于固定路线的仿真实验。控制器使用 Gazebo 位姿真值和预设切换时间，未验证未知地形或真机部署。详见[实验设置与判定方法](combined/README.md)。

## 四场景复测与慢速演示

[复测说明与结果](validation/) 包含两轮 VirtualBox 实测数据、四个阶段的 Gazebo 截图，以及批量测试和慢速演示脚本。以下命令在仓库根目录执行。

```bash
# 离线核验两轮存档，只需 Python 3.8+
python3 validation/verify_all.py validation/vm-run
python3 validation/verify_all.py validation/vm-repeat

# 配置好 ROS 2 与 Gazebo 后，任选一种方式运行
bash validation/run_all.sh    # 顺序运行四种地形，保存数据并检查
bash validation/demo.sh       # 以不超过 0.4 倍实时速度演示组合路线
```

## 模型来源

Go1 的 URDF 和网格来自 [Unitree Robotics / unitree_ros](https://github.com/unitreerobotics/unitree_ros/tree/master/robots/go1_description)，随附[原始 BSD 3-Clause 许可证](UNITREE-LICENSE.txt)。
