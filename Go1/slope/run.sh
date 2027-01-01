#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
source /opt/ros/humble/setup.bash
source /usr/share/gazebo/setup.sh
ROOT="$(dirname "$PWD")"
(cd "$ROOT" && python3 prepare.py)
export GAZEBO_PLUGIN_PATH="$PWD:$ROOT:$GAZEBO_PLUGIN_PATH"
export HZ=3 KD=3 WALK=7.5 LIFT=.026 STRIDE=.036 ANGLE=8
export GAZEBO_IP=127.0.0.1 ROS_DOMAIN_ID=72 ROS_LOCALHOST_ONLY=1 GAZEBO_MASTER_URI=http://localhost:11472 GAZEBO_MODEL_DATABASE_URI=""
if [[ slope.cc -nt libslope.so ]]; then
  g++ -shared -fPIC slope.cc -o libslope.so $(pkg-config --cflags --libs gazebo) -std=c++17
fi
python3 terrain.py
pause=""
if [[ "$1" == gui ]]; then pause="-u"; fi
: > pose.csv
gzserver $pause --seed "${SEED:-17}" --verbose -s libgazebo_ros_init.so slope.world > server.log 2>&1 &
server=$!
trap 'kill -INT "$server" 2>/dev/null || true; sleep 1; kill -KILL "$server" 2>/dev/null || true; wait "$server" 2>/dev/null || true' EXIT
if [[ "$1" == gui ]]; then
  source "$ROOT/render.sh"; gzclient --verbose > client.log 2>&1
else
  timeout 45 ros2 topic echo /joint_states sensor_msgs/msg/JointState --once --no-daemon > joints.txt
  for i in {1..300}; do
    if [[ $(wc -l < pose.csv) -gt 245 ]]; then break; fi
    sleep .2
  done
  python3 metrics.py
fi
