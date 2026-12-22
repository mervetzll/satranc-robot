#!/usr/bin/env bash
# YEDEK TASARIM (eski 5 eksenli kol + uzun çeneli gripper) Gazebo simülasyonu.
# İlk kez: bash scripts/yedek_kur.sh
export GALLIUM_DRIVER=d3d12
source /opt/ros/lyrical/setup.bash
source ~/yedek_ws/install/setup.bash
# Asıl tasarımın simülasyonu aynı anda açıksa karışmasın: ayrı ROS ağı ve Gazebo bölmesi
export ROS_DOMAIN_ID=42 GZ_PARTITION=yedek ROS_HOME=/tmp/yedek_ros_home
mkdir -p "$ROS_HOME"
ros2 launch satranc_robotu gazebo.launch.py "$@" 2>&1 | tee /tmp/yedek_gazebo.log
