# 运行指南

从仓库根目录执行命令。源码在 Go1，批测和演示脚本在 Go1-ros-test，实验记录在 data。请保留这三个目录的相对位置。建议使用英文、无空格路径。

## 仿真环境

Ubuntu 22.04、ROS 2 Humble、Gazebo Classic 11、C++17 和 Python 3。Windows 可用 WSL 2，图形演示需 WSLg。已配置 ROS 软件源时，可按需安装以下依赖。

~~~bash
sudo apt update
sudo apt install build-essential pkg-config python3 gazebo libgazebo-dev ros-humble-desktop ros-humble-gazebo-ros-pkgs
~~~

## 先登阶再上坡

~~~bash
bash Go1-ros-test/demo.sh
~~~

按空格开始慢速演示，终端输出状态、仿真时间和机身位置。若图形驱动不兼容，可用 GO1_RENDER=software bash Go1-ros-test/demo.sh。关闭窗口后再启动下一次，避免占用同一端口。

下面的命令分别运行四个场景测试和一次延迟起步对照。单场脚本在场景目录写入数据，再次运行会覆盖上次输出。需要保留记录时先复制结果或使用批测。

~~~bash
bash Go1/run.sh
bash Go1/slope/run.sh
bash Go1/stairs/run.sh
bash Go1/combined/run.sh
GO1_STAND_SEC=3 bash Go1/combined/run.sh
~~~

## 四场景批测

~~~bash
bash Go1-ros-test/run_all.sh
~~~

输出保存在 Go1-ros-test 下带时间戳的 results-* 目录。若启动失败且已经有位姿但缺少关节消息，批测会保留第一次记录并重跑该场景一次。可检查场景下的 run.log、server.log 和 exit-code.txt。

## 离线核验

下面的命令只依赖 Python 3 标准库，无需启动 Gazebo。

~~~bash
python3 Go1-ros-test/verify_all.py data/batch
python3 Go1-ros-test/verify_all.py data/retest
python3 Go1/combined/verify.py data/fsm/standard
python3 Go1/combined/verify.py data/fsm/delayed
~~~

组合场景的 pose.csv、feet.csv 和 states.csv 分别记录机身位姿、足端位置和状态事件。重新绘图还需要 NumPy、Matplotlib 和中文字体。进入 Go1/combined 后运行 python3 plot.py 可绘制本次仿真轨迹。

[返回项目首页](README.md)
