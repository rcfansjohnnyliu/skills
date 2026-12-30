# MPC、全身控制与估计器回放

## 隔离失效来源

把一次闭环迭代拆成状态采样、估计更新、模式选择、预测求解、全身控制和执行限幅。记录每个阶段的时间、输入版本与有效区间。统一浮动基座、世界系与接触系，核对法向力正向、雅可比的速度排列和广义力选择矩阵。

| 现象 | 最小对照 | 应保留的证据 |
|---|---|---|
| 触地时状态跳变 | 固定原始 IMU 和关节记录，分别用实测接触与原计划接触离线估计 | 时间对齐、创新、接触残差、重置事件 |
| 预测求解不可行 | 保存首个失败时刻的状态、相位、边界与参数。在离线副本中逐组检查约束矛盾 | 求解器状态、原始及对偶残差、最差约束和单位 |
| 求解成功但力矩尖峰 | 固定预测输入，比较全身控制映射前后与限幅前后 | 任务优先级、接触力、摩擦裕量、力矩及关节速度 |
| 尖峰只在高负载出现 | 重放相同记录，按状态年龄和执行耗时分组 | 求解开始与结束时刻、使用的解序号、可用时限 |

对估计器区分预测、校正与重置，核对协方差坐标系、离散步长以及观测相关性。恢复策略和约束调整只作离线对照，保留原始约束结果。采样式 MPC 固定随机种子、样本预算和并行后端。

## 验收样例

一帧优化结果在接触模式变化后才被消费。即使求解残差小，也应标出模式版本失配。交付事件表、最早不一致、条件化假设与复测轨迹，避免把超时归因于增益。

## 参考资料

- [MPC 集成](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/10_%E8%B6%B3%E5%BC%8F/240_legged_control%E7%B2%BE%E8%AF%BB.md?plain=1#L588)
- [WBC 集成](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/10_%E8%B6%B3%E5%BC%8F/240_legged_control%E7%B2%BE%E8%AF%BB.md?plain=1#L723)
- [Mini-MPPI 排障](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/04_%E7%A7%BB%E5%8A%A8%E6%9C%BA%E5%99%A8%E4%BA%BA%E8%A7%84%E6%8E%A7/20_%E9%87%87%E6%A0%B7%E5%BC%8FMPC/110_Mini-MPPI%E5%AE%9E%E6%88%98.md?plain=1#L1661)
- [EKF 与 InEKF](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/10_%E8%B6%B3%E5%BC%8F/130_%E8%85%BF%E8%B6%B3%E7%8A%B6%E6%80%81%E4%BC%B0%E8%AE%A1.md?plain=1#L713)

本专题独立整理，选题参考 LocoWiki 及其收录的 [Pengfei Guo（达妙科技）Robotics Tutorial](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial)。请按原文版本和具体项目核验参数与适用条件。
