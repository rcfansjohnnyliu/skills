[← 所有分类](../README.md) · [个人作品](portfolio.md) · [安装说明](start.md)

# 机器人与控制

选电机时先看工况，动作异常时对齐日志，仿真与实机表现不一致时逐层核对模型、观测和动作。

**16 项**　 [按关键词查找](https://rcfansjohnnyliu.github.io/catalog.html#robot)　·　[给关节电机增加 20% 负载](../.agents/skills/joint-actuator-sizing/README.md)

[![给关节电机增加 20% 负载](../docs/media/robot.png)](../.agents/skills/joint-actuator-sizing/README.md)

## 选电机与减速器

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [这台电机能带动我的关节吗？](../.agents/skills/joint-actuator-sizing/README.md) | 逐工况电机转速、所需扭矩和最小连续余量 | 自建技能 |
| [电机动作总慢半拍，慢在哪里？](../.agents/skills/actuator-log-identification/README.md) | 最佳时移、拟合系数与独立留出段误差 | 自建技能 |

## 查运动与控制异常

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [机器人走路拖脚，先查哪条腿？](../.agents/skills/legged-contact-review/README.md) | 按腿和接触事件排列的时间差与匹配结果 | 自建技能 |
| [机械臂能抓住，为什么抬不起来？](../.agents/skills/moveit-plan-triage/README.md) | 分阶段规划场景、工件附着情况与首个可见失败 | 自建技能 |
| [控制动作跟不上，哪一步先超时？](../.agents/skills/control-loop-replay/README.md) | 控制周期时间线与首个超预算阶段 | 个人扩展 |
| [无人机从哪一刻开始偏离航线？](../.agents/skills/flight-tracking-review/README.md) | 偏差放大的时间区间、相关状态与待查记录 | 个人扩展 |

## 排查通信和传感器

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [能看到设备却收不到 ROS 2 消息](../.agents/skills/ros2-runtime-triage/README.md) | 发布与订阅设置对照、超时周期和未知项 | 自建技能 |
| [雷达转弯时把一面墙扫成两面](../.agents/skills/lio-log-audit/README.md) | 逐帧 IMU 覆盖范围、首尾缺口与内部空窗 | 自建技能 |
| [总线数据是丢了还是堵在队列里？](../.agents/skills/robot-bus-trace/README.md) | 按帧号对齐的队列深度、时延和中断位置 | 个人扩展 |
| [没碰到物体，力传感器为什么有读数？](../.agents/skills/force-compensation-review/README.md) | 原始力、工具重力与补偿残差的分项核对 | 个人扩展 |
| [摄像头识别模型放到小板上跑得动吗？](../guides/robot/guide-codex-engineering-computer-vision-edge-ai/README.md) | 精度和延迟对照 | 第三方指南 |

## 从仿真到实机

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [模型导入仿真后，重心或转向变了](../.agents/skills/robot-model-parity/README.md) | 质量、质心、惯量和关节轴的逐项差异 | 自建技能 |
| [重置一台仿真机器人，其他机器人也跳动](../.agents/skills/robot-rl-task-check/README.md) | 重置环境、未选中环境与意外状态变化清单 | 自建技能 |
| [训练分数提高，动作却越来越差](../.agents/skills/robot-rl-triage/README.md) | 同一步数下的奖励与误差差值、数值异常位置 | 自建技能 |
| [仿真里走直线，上机后却偏航](../.agents/skills/robot-policy-parity/README.md) | 观测、原始动作和关节目标的分层误差 | 自建技能 |
| [把连杆和关节整理成仿真模型](../guides/robot/guide-text-to-cad-robot-simulation/README.md) | URDF 或 MJCF | 第三方指南 |

[← 返回仓库首页](../README.md) · [完整清单](../DIRECTORY.md)
