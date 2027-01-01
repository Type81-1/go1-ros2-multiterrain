#!/usr/bin/env bash
# Usage: bash run_all.sh /path/to/Go1 [new-output-directory]
set -eo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
src="$(cd "${1:-$here/../Go1}" && pwd)"
out="${2:-$here/results-$(date +%Y%m%d-%H%M%S)}"
mkdir "$out"
out="$(cd "$out" && pwd)"
for file in /opt/ros/humble/setup.bash /usr/share/gazebo/setup.sh "$src/go1.urdf"; do
  if [[ ! -f "$file" ]]; then echo "Missing $file"; exit 2; fi
done
source /opt/ros/humble/setup.bash
source /usr/share/gazebo/setup.sh
{
  date -Is
  grep PRETTY_NAME /etc/os-release
  echo "ROS $ROS_DISTRO"
  command -v ros2 gzserver g++ python3
  pkg-config --modversion gazebo
  ros2 pkg prefix gazebo_ros
  ros2 pkg prefix gazebo_plugins
  echo "SEED=${SEED:-17} for slope, stairs and combined"
} | tee "$out/environment.txt"
failed=0
for scene in combined flat slope stairs; do
  dir="$src/$scene"
  if [[ $scene == flat ]]; then dir="$src"; fi
  dest="$out/$scene"
  echo "Starting $scene"
  for attempt in 1 2; do
    mkdir "$dest"
    if [[ $scene == combined ]]; then
      touch "$dest/stairs-first.flag"
      cp "$src/combined/route.sh" "$dest/route.sh"
    fi
    touch "$dest/start"
    rc=0
    timeout --kill-after=10 300 bash "$dir/run.sh" > "$dest/run.log" 2>&1 || rc=$?
    echo "$rc" > "$dest/exit-code.txt"
    for item in pose.csv feet.csv joints.txt states.csv server.log; do
      if [[ -f "$dir/$item" && "$dir/$item" -nt "$dest/start" ]]; then
        cp "$dir/$item" "$dest/"
      fi
    done
    # Restart both DDS endpoints once if physics ran but ROS never delivered a sample.
    if [[ $attempt == 1 && $rc != 0 && -s "$dest/pose.csv" && ! -s "$dest/joints.txt" ]]; then
      echo "Missing ROS sample for $scene; keeping failed attempt and retrying once."
      mv "$dest" "$dest-first-attempt"
    else
      break
    fi
  done
  if [[ $rc -ne 0 ]]; then
    failed=1
    echo "$scene exited with $rc"
    tail -n 8 "$dest/run.log"
    if [[ -f "$dest/server.log" ]]; then tail -n 6 "$dest/server.log"; fi
  else
    echo "$scene finished"
  fi
done
python3 "$here/verify_all.py" "$out" | tee "$out/summary.txt" || failed=1
exit "$failed"
