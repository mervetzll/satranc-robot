#!/usr/bin/env bash
# YEDEK TASARIM (eski 5 eksenli kol + uzun çeneli gripper) Gazebo simülasyonu.
# İlk kez: bash scripts/yedek_kur.sh
export GALLIUM_DRIVER=d3d12
source /opt/ros/lyrical/setup.bash
source ~/yedek_ws/install/setup.bash
ros2 launch satranc_robotu gazebo.launch.py "$@" 2>&1 | tee /tmp/yedek_gazebo.log
