#!/usr/bin/env bash
# Kullanım: bash yedek_hamle.sh e2e4
source /opt/ros/lyrical/setup.bash
source ~/yedek_ws/install/setup.bash
ros2 topic pub --once -w 2 /human_move std_msgs/msg/String "{data: $1}"
