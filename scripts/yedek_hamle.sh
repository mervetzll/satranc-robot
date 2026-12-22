#!/usr/bin/env bash
# Kullanım: bash yedek_hamle.sh e2e4
source /opt/ros/lyrical/setup.bash
source ~/yedek_ws/install/setup.bash
# Asıl tasarımın simülasyonu aynı anda açıksa karışmasın: ayrı ROS ağı ve Gazebo bölmesi
export ROS_DOMAIN_ID=42 GZ_PARTITION=yedek ROS_HOME=/tmp/yedek_ros_home
mkdir -p "$ROS_HOME"
ros2 topic pub --once -w 2 /human_move std_msgs/msg/String "{data: $1}"
