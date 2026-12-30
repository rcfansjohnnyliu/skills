# 无人机仿真、规划与跟踪对照

## 区分模型、规划与控制

列出机型、仿真器、版本与模型参数来源、仿真倍率、风场、传感器延迟和飞控接口。采用 PX4 的项目另按本地 PX4 技能核对固件标签及消息定义。通用控制分析只处理模型和日志，保持各宿主技能原有授权边界。

| 环节 | 核对项 | 判据来源 |
|---|---|---|
| 规划 | 路径几何、时间参数化、障碍净空、曲率与速度连续性 | 任务要求和机型能力 |
| 接口 | 位置、速度、姿态或推力目标的单位、有效字段、坐标和发布时间 | 对应版本的实际接口定义 |
| 控制 | 目标、估计值、仿真真值及执行饱和分别对齐 | 记录频率及控制预算 |
| 归因 | 分离估计误差、路径误差与时间滞后 | 同一场景对照与日志 |

同一局部原点下 ENU 向量 (E,N,U) 转 NED 为 (N,E,−U)。姿态还需考虑机体系定义、变换方向和四元数顺序。距离最近路径点与同一时刻轨迹点的误差分别统计，防止时间迟滞被掩盖。固定翼另检空速、失速裕量和可实现转弯半径，旋翼机另检推力及倾角约束。

## 验收样例

在已记录的轨迹副本中引入固定时移。几何路径仍可能重合，同步跟踪误差应反映滞后。报告版本、时钟、误差分布、最坏片段、重复条件与未验证项。SITL 结果只对应给定模型和场景。

## 参考资料

- [仿真控制接口](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/04_%E7%A7%BB%E5%8A%A8%E6%9C%BA%E5%99%A8%E4%BA%BA%E8%A7%84%E6%8E%A7/70_%E6%97%A0%E4%BA%BA%E6%9C%BA/140_%E6%97%A0%E4%BA%BA%E6%9C%BA%E4%BB%BF%E7%9C%9F%E7%8E%AF%E5%A2%83.md?plain=1#L573)
- [PX4 SITL](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/04_%E7%A7%BB%E5%8A%A8%E6%9C%BA%E5%99%A8%E4%BA%BA%E8%A7%84%E6%8E%A7/70_%E6%97%A0%E4%BA%BA%E6%9C%BA/140_%E6%97%A0%E4%BA%BA%E6%9C%BA%E4%BB%BF%E7%9C%9F%E7%8E%AF%E5%A2%83.md?plain=1#L712)
- [感知与时钟](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/04_%E7%A7%BB%E5%8A%A8%E6%9C%BA%E5%99%A8%E4%BA%BA%E8%A7%84%E6%8E%A7/70_%E6%97%A0%E4%BA%BA%E6%9C%BA/130_%E7%BB%BC%E5%90%88%E5%AE%9E%E6%88%98.md?plain=1#L541)

本专题独立整理，选题参考 LocoWiki 及其收录的 [Pengfei Guo（达妙科技）Robotics Tutorial](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial)。请按原文版本和具体项目核验参数与适用条件。
