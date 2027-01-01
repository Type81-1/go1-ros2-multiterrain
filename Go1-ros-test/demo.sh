#!/usr/bin/env bash
# Slow playback. GO1_RENDER=software restores CPU rendering.
set -e
here="$(cd "$(dirname "$0")" && pwd)"
src="${1:-$here/Go1}"
if [[ $# == 0 && ! -d "$src" ]]; then src="$here/../Go1"; fi
source /opt/ros/humble/setup.bash
if [[ -f "$here/env.sh" ]]; then
  source "$here/env.sh"
else
  source /usr/share/gazebo/setup.sh
fi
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
source "$root/combined/route.sh"
if [[ combined.cc -nt libcombined.so ]]; then
  g++ -shared -fPIC combined.cc -o libcombined.so $(pkg-config --cflags --libs gazebo) -std=c++17
fi
python3 terrain.py
out="$(mktemp -d "$here/demo-XXXXXX")"
touch "$out/stairs-first.flag"
echo "Logs: $out"
# 1600 updates/s at 0.25 ms per step gives at most 0.4x playback.
sed 's|<real_time_update_rate>0<|<real_time_update_rate>1600<|' combined.world > "$out/demo.world"
cd "$out"
gzserver -u --seed "${SEED:-17}" --verbose -s libgazebo_ros_init.so demo.world >server.log 2>&1 &
pid=$!
cleanup() {
  set +e
  if [[ -n "${monitor:-}" ]]; then kill "$monitor" 2>/dev/null; wait "$monitor" 2>/dev/null; fi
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
echo "FSM: simulation time (s), body X (m), state"
tail -n +2 -s 0.2 --pid="$pid" -F states.csv 2>/dev/null &
monitor=$!
echo "Press Space in Gazebo to play. Close the window to finish."
source "$root/render.sh"
gzclient --verbose >client.log 2>&1
