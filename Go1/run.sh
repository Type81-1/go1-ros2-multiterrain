#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
source /opt/ros/humble/setup.bash
source /usr/share/gazebo/setup.sh
export ROS_DOMAIN_ID=71 ROS_LOCALHOST_ONLY=1 GAZEBO_MASTER_URI=http://localhost:11471 GAZEBO_MODEL_DATABASE_URI=""
ROOT="$PWD"
export GAZEBO_PLUGIN_PATH="$PWD:$ROOT:$GAZEBO_PLUGIN_PATH"
if [[ go1.cc -nt libgo1.so ]]; then
  g++ -shared -fPIC go1.cc -o libgo1.so $(pkg-config --cflags --libs gazebo) -std=c++17
fi
export HZ=3 KD=3 GAZEBO_IP=127.0.0.1
python3 prepare.py
pause=""
if [[ "$1" == gui ]]; then pause="-u"; fi
: > pose.csv
gzserver $pause --verbose -s libgazebo_ros_init.so flat.world > server.log 2>&1 &
server=$!
trap 'kill -INT "$server" 2>/dev/null || true; sleep 2; kill -KILL "$server" 2>/dev/null || true; wait "$server" 2>/dev/null || true' EXIT
if [[ "$1" == gui ]]; then source "$ROOT/render.sh"; gzclient --verbose > client.log 2>&1; else
  timeout 45 ros2 topic echo /joint_states sensor_msgs/msg/JointState --once --no-daemon > joints.txt
  for i in {1..250}; do
    if [[ $(wc -l < pose.csv) -gt 205 ]]; then break; fi
    sleep .2
  done
  python3 check.py
  test "$(wc -l < pose.csv)" -gt 205
fi
