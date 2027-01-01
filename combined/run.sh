#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
source /opt/ros/humble/setup.bash
source /usr/share/gazebo/setup.sh
ROOT="$(dirname "$PWD")"
(cd "$ROOT" && python3 prepare.py)
export GAZEBO_PLUGIN_PATH="$PWD:$ROOT:$GAZEBO_PLUGIN_PATH"
export HZ=3.6 KD=3 WALK=17 LIFT=.040 STRIDE=.036 BIAS=.17 CHANGE=8.45 GOAL=3.45 STAIR_X=2.02 STEER=.07 RISE=.025
if [[ combined.cc -nt libcombined.so ]]; then
  g++ -shared -fPIC combined.cc -o libcombined.so $(pkg-config --cflags --libs gazebo) -std=c++17
fi
export GAZEBO_IP=127.0.0.1 ROS_DOMAIN_ID=75 ROS_LOCALHOST_ONLY=1 GAZEBO_MASTER_URI=http://localhost:11475 GAZEBO_MODEL_DATABASE_URI=""
python3 terrain.py
pause=""
if [[ "$1" == gui ]]; then pause="-u"; fi
: > pose.csv
gzserver $pause --seed "${SEED:-17}" --verbose -s libgazebo_ros_init.so combined.world > server.log 2>&1 &
server=$!
trap 'kill -INT "$server" 2>/dev/null || true; sleep 1; kill -KILL "$server" 2>/dev/null || true; wait "$server" 2>/dev/null || true' EXIT
if [[ "$1" == gui ]]; then
  LIBGL_ALWAYS_SOFTWARE=1 gzclient --verbose > client.log 2>&1
else
  # Wait for this run's first pose before subscribing on a cold start.
  : > joints.txt
  for i in {1..300}; do
    kill -0 "$server" 2>/dev/null || { tail server.log; exit 1; }
    if [[ $(wc -l < pose.csv) -gt 1 ]]; then break; fi
    sleep .1
  done
  if [[ $(wc -l < pose.csv) -le 1 ]]; then echo "No simulation poses" >&2; exit 1; fi
  for attempt in 1 2; do
    if timeout 20 ros2 topic echo /joint_states sensor_msgs/msg/JointState --once --no-daemon > joints.txt && [[ -s joints.txt ]]; then
      break
    fi
    echo "Failed to capture /joint_states (attempt $attempt)" >&2
    if [[ $attempt == 2 ]]; then exit 1; fi
  done
  for i in {1..700}; do
    if [[ $(wc -l < pose.csv) -gt 425 ]]; then break; fi
    sleep .2
  done
  python3 metrics.py
  python3 verify.py
fi
