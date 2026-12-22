#!/usr/bin/env bash
# Yedek dalın ROS paketini ayrı bir çalışma alanında (~/yedek_ws) derler; asıl ~/satranc_robotu_ws'e dokunmaz.
set -e
DAL="$(cd "$(dirname "$0")/.." && pwd)"
source /opt/ros/lyrical/setup.bash
mkdir -p ~/yedek_ws/src
ln -sfn "$DAL/ros2_ws/src/satranc_robotu" ~/yedek_ws/src/satranc_robotu
cd ~/yedek_ws && colcon build --symlink-install
echo "Hazır: bash $DAL/scripts/yedek_baslat.sh   (hamle: bash $DAL/scripts/yedek_hamle.sh e2e4)"
