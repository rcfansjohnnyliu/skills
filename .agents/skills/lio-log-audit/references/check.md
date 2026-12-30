# 激光雷达与 IMU 数据核对的离线输入

全部时间用相对同一起点的秒数。imu_s 为 IMU 时刻，max_gap_s 为允许的最大采样间隔，lidar_to_imu_s 定义为 IMU 时刻减去对应激光时刻。scans 含 start_s、duration_s 和扫描起点后的逐点时间 point_dt_s。先转换以包尾或包中为基准的数据。rotation 可提供从雷达系转向 IMU 系的 3×3 旋转矩阵，rotation_atol 指定正交性与行列式容差。

示例换到 IMU 时基后的扫描窗口为 0.01 至 0.05 秒。工具核对覆盖、空窗和点时间范围。旋转矩阵即使正交也可能方向相反，静止片段不能单独验证时间偏移或平移外参。

## 工程数据补充说明

每帧 start_shortfall_s 和 end_shortfall_s 分别给出扫描起止时刻超过 IMU 覆盖边界的距离，单位秒。若先计算了全部逐点相对时间的极值，只能用极值代替数组检查跨度和越界，须记录点数、时基及处理过程。用观测末点定义时长时，不能据此独立验证扫描上限。gaps 为与扫描窗口重叠且超过设定阈值的采样间隔，多个窗口可能共享同一间隔。

## 使用示例

在技能目录运行 `python scripts/check.py references/example.json`。索引从 0 开始。输入是 UTF-8 JSON。数值按列约定完成换算，样例参数只代表合成数据。对每个结论附上源文件、通道、单位、时段和判据出处。

## 按需核实

- [LIO-SAM](https://github.com/TixiaoShan/LIO-SAM)
- [多传感器 §39.3 时空标定](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/03_SLAM/30_%E7%B3%BB%E7%BB%9F%E7%B2%BE%E8%AF%BB/10_%E5%A4%9A%E4%BC%A0%E6%84%9F%E5%99%A8%E6%9E%B6%E6%9E%84%E8%AE%BE%E8%AE%A1.md?plain=1#L552)
- [Mini-LIO 去畸变](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/03_SLAM/40_%E7%BB%BC%E5%90%88%E9%A1%B9%E7%9B%AE/10_Mini-LIO.md?plain=1#L773)
- [Mini-LIO 调试](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/03_SLAM/40_%E7%BB%BC%E5%90%88%E9%A1%B9%E7%9B%AE/10_Mini-LIO.md?plain=1#L2048)
- [rosbag2 与 MCAP](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/02_C%2B%2B%E5%9F%BA%E7%A1%80%E4%B8%8E%E8%BF%9B%E9%98%B6/50_ROS2%E5%B7%A5%E7%A8%8B%E5%8C%96/50_CLI%E8%B0%83%E8%AF%95%E4%B8%8E%E6%80%A7%E8%83%BD%E5%B7%A5%E5%85%B7.md?plain=1#L671)

本技能独立编写。选题参考 LocoWiki 收录的 [Pengfei Guo（达妙科技）Robotics Tutorial](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial) 及所列项目。原教程目录标注 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。示例数据为合成，实际参数、接口和行为以项目版本及一手资料为准。
