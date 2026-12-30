# 课题 1　基于 ROS 的四足机器人多地形运动实践

先看 combined/preview.png 场景图和 combined/course.png 实测曲线。完整演示从平地起步，通过 8° 坡道、过渡平台和四级 2.5 cm 台阶，最后在绿色平台停稳。

## 快速启动

完整解压到英文且无空格的路径，例如 C:\Go1Demo\Go1。保留整个目录结构。Windows 用户在包含 go1.urdf 的文件夹打开 PowerShell，使用装有 ROS 的 WSL 2 Ubuntu 22.04 执行以下命令。

    wsl.exe -d Ubuntu-22.04 -- bash combined/run.sh gui

Ubuntu 用户在同一目录的终端执行以下任一命令，每次运行一个场景。

    bash combined/run.sh gui
    bash run.sh gui
    bash slope/run.sh gui
    bash stairs/run.sh gui

依次为组合、平地、斜坡、台阶。首次运行自动编译，请等待加载完成，点击 Gazebo 左下角播放。关闭窗口后可重新启动。省略 gui 可无窗口测试，组合场景结束时应显示 PASS。没有图形桌面也可以先运行无窗口测试。

## 环境

Ubuntu 22.04，ROS 2 Humble，Gazebo Classic 11，Python 3，C++17。WSL 图形演示需要 WSLg。请先配置 ROS 2 Humble 和软件源。已配置 ROS 软件源的同学如缺少依赖，可以在 Ubuntu 运行

    sudo apt update
    sudo apt install build-essential pkg-config python3 gazebo libgazebo-dev ros-humble-desktop ros-humble-gazebo-ros-pkgs

检查 /opt/ros/humble/setup.bash 和 /usr/share/gazebo/setup.sh 是否存在。若 WSL 发行版名称不同，用 wsl.exe -l -v 查看并替换命令中的名称。图形模式使用软件渲染，速度可能慢于实际时间。遇到启动问题查看当前场景下的 server.log 和 client.log。

## 文件与数据

- go1.urdf 和 meshes 为宇树 Go1 模型，来源 https://github.com/unitreerobotics/unitree_ros/tree/master/robots/go1_description 。prepare.py 转换模型并生成平地场景。
- go1.cc 为平地控制器。其他场景目录中的 terrain.py 生成地形，.cc 文件实现控制器，README.md 说明参数。ROS 2 发布 /joint_states，Gazebo 插件驱动关节。
- flat-test1.csv 和 flat-test2.csv 为平地记录。其余场景各有两次复测存档。组合场景可执行 python3 combined/verify.py combined/run17 复核。重绘图表需在 combined 目录执行 python plot.py，另需 NumPy、Matplotlib 和微软雅黑字体。
- 此项目用于已知地形的仿真教学，步态切换时机预设，姿态反馈依赖仿真真值。请勿直接用于真机。没有打包操作系统、ROS、Gazebo 或个人配置。
