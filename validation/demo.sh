#!/usr/bin/env bash
# Slower playback for the VirtualBox software renderer.
set -e
here="$(cd "$(dirname "$0")" && pwd)"
src="$(cd "${1:-$here/..}" && pwd)"
source /opt/ros/humble/setup.bash
source /usr/share/gazebo/setup.sh
cd "$src"
root="$PWD"
export GAZEBO_IP=127.0.0.1 ROS_DOMAIN_ID=75 ROS_LOCALHOST_ONLY=1 GAZEBO_MODEL_DATABASE_URI=""
export GAZEBO_MASTER_URI=http://127.0.0.1:11475
if (echo >/dev/tcp/127.0.0.1/11475) 2>/dev/null; then
  echo "Gazebo port 11475 is busy. Close the previous demo first."; exit 1
fi
python3 prepare.py
cd combined
export GAZEBO_PLUGIN_PATH="$PWD:$root:$GAZEBO_PLUGIN_PATH"
export HZ=3.6 KD=3 WALK=17 LIFT=.040 STRIDE=.036 BIAS=.17 CHANGE=8.45 GOAL=3.45 STAIR_X=2.02 STEER=.07 RISE=.025
if [[ combined.cc -nt libcombined.so ]]; then
  g++ -shared -fPIC combined.cc -o libcombined.so $(pkg-config --cflags --libs gazebo) -std=c++17
fi
python3 terrain.py
out="$(mktemp -d "$here/demo-XXXXXX")"
echo "Logs: $out"
# 1600 updates/s at 0.25 ms per step gives at most 0.4x playback.
sed 's|<real_time_update_rate>0<|<real_time_update_rate>1600<|' combined.world > "$out/demo.world"
cd "$out"
gzserver -u --seed "${SEED:-17}" --verbose -s libgazebo_ros_init.so demo.world >server.log 2>&1 &
pid=$!
cleanup() {
  set +e
  # Allow the GUI to disconnect before stopping only this launcher's server.
  sleep 3
  if kill -0 "$pid" 2>/dev/null; then
    kill -INT "$pid"
    for i in {1..40}; do kill -0 "$pid" 2>/dev/null || break; sleep .1; done
  fi
  if kill -0 "$pid" 2>/dev/null; then
    kill -TERM "$pid"
    for i in {1..20}; do kill -0 "$pid" 2>/dev/null || break; sleep .1; done
  fi
  if kill -0 "$pid" 2>/dev/null; then kill -KILL "$pid"; fi
  wait "$pid"
  rc=$?
  echo "gzserver exit $rc" | tee -a shutdown.log
  if [[ $rc != 0 ]]; then exit "$rc"; fi
}
trap cleanup EXIT
for i in {1..150}; do
  if [[ -s pose.csv ]] || grep -q 'Going to publish joint' server.log; then break; fi
  if ! kill -0 "$pid" 2>/dev/null; then tail server.log; exit 1; fi
  sleep .1
done
if ! kill -0 "$pid" 2>/dev/null; then tail server.log; exit 1; fi
echo "Press Space in Gazebo to play. Close the window to finish."
LIBGL_ALWAYS_SOFTWARE=1 gzclient --verbose >client.log 2>&1
