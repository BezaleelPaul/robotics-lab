---
name: ros2-engineering
description: ROS 2 Lyrical Luth (Ubuntu 26.04) lightweight base setup, topics, URDF, and RViz2 debugging.
---

# ROS 2 Engineering (Ubuntu 26.04 — Lyrical Luth)

## Installation & Disk Safety
- **Always check `/` disk space (`df -h /`) before `apt install`.** Ensure > 8 GB free on `/` before installing `ros-lyrical-ros-base` and `ros-dev-tools`.
- Use `ros-lyrical-ros-base` (not full desktop) on 8 GB RAM; add `ros-lyrical-rviz2` only when needed.

## Architecture
- Standard topics: `/cmd_vel` (`geometry_msgs/Twist`), `/odom` (`nav_msgs/Odometry`), `/scan` (`sensor_msgs/Range` or `LaserScan`).
- Export URDF + collision meshes cleanly from Blender (`Phobos` or `render_*.py` `.stl` exports).
