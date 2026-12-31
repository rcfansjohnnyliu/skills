[← 仓库首页](../README.md) · [全部条目](../DIRECTORY.md) · [安装说明](start.md)

# 我的 AI 工作流

我把自己开发的技能和在已有工具上扩展的专题分开列出。第三方原版工具的使用指南收在[完整清单](../DIRECTORY.md)中。

[在个人主页按任务搜索](https://rcfansjohnnyliu.github.io/library.html) · [English portfolio](https://rcfansjohnnyliu.github.io/library-en.html)

## 27 项自建技能

从工作中整理出的步骤、检查表和离线脚本。

### 机械与 CAD

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [从照片估算两个孔之间的距离](../.agents/skills/image-to-cad/README.md) | 照片标尺、估计孔距、误差来源与补拍建议 | 自建技能 |
| [把扫描件还原成能修改的零件](../.agents/skills/mesh-to-cad/README.md) | 拟合几何、误差记录与待补测特征表 | 自建技能 |
| [图纸和实物尺寸不一致，按哪个做？](../.agents/skills/measured-reconstruction/README.md) | 按基准整理的尺寸证据表与尺寸链疑点 | 自建技能 |
| [手上几版图纸，先用哪一版？](../.agents/skills/design-intake/README.md) | 文件版本索引、冲突记录和开工前的问题清单 | 自建技能 |
| [根据电机铭牌找对安装图](../.agents/skills/autonomous-research/README.md) | 型号后缀、安装尺寸、页码和原厂资料入口 | 自建技能 |
| [比较丝杆和连杆，选出合适的传动方式](../.agents/skills/mechanical-design-automation/README.md) | 传动方案对照、估算前提与样机测量计划 | 自建技能 |
| [设计方便换电池的外壳](../.agents/skills/product-enclosure-design/README.md) | 分壳方案、固定方式、走线与拆装检查表 | 自建技能 |
| [提前检查零件装在一起会不会碰撞](../.agents/skills/assembly-layout/README.md) | 实例位置、姿态和优先复查的干涉零件对 | 自建技能 |
| [换了电机，支架该改哪里？](../.agents/skills/mechanical-cad-workflow/README.md) | 变更范围、保护尺寸和原生文件复核计划 | 自建技能 |
| [改了板宽，自动跟着移动安装孔](../.agents/skills/parametric-part-design/README.md) | 可编辑的零件定义、孔位约束和几何预期 | 自建技能 |
| [在 Fusion 里做能继续修改的零件](../.agents/skills/fusion-native-build/README.md) | 原生建模作业、保存路径和重开后的尺寸记录 | 自建技能 |
| [交付换电脑也能打开的装配体](../.agents/skills/solidworks-native-build/README.md) | 零件与装配的引用关系、重开结果和未测项 | 自建技能 |
| [改了两个孔，其他孔有没有移位？](../.agents/skills/cad-geometry-validation/README.md) | 按特征编号列出的基准、偏差与公差判定 | 自建技能 |
| [导出模型后，整体尺寸有没有变？](../.agents/skills/mechanical-verification/README.md) | 外廓、体积与实例位姿的版本对照表 | 自建技能 |
| [交付前清掉旧图纸和过期模型](../.agents/skills/review-and-delivery/README.md) | 交付清单、过期待排除文件与验收缺口 | 自建技能 |

### 机器人与控制

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [这台电机能带动我的关节吗？](../.agents/skills/joint-actuator-sizing/README.md) | 逐工况电机转速、所需扭矩和最小连续余量 | 自建技能 |
| [电机动作总慢半拍，慢在哪里？](../.agents/skills/actuator-log-identification/README.md) | 最佳时移、拟合系数与独立留出段误差 | 自建技能 |
| [机器人走路拖脚，先查哪条腿？](../.agents/skills/legged-contact-review/README.md) | 按腿和接触事件排列的时间差与匹配结果 | 自建技能 |
| [机械臂能抓住，为什么抬不起来？](../.agents/skills/moveit-plan-triage/README.md) | 分阶段规划场景、工件附着情况与首个可见失败 | 自建技能 |
| [能看到设备却收不到 ROS 2 消息](../.agents/skills/ros2-runtime-triage/README.md) | 发布与订阅设置对照、超时周期和未知项 | 自建技能 |
| [雷达转弯时把一面墙扫成两面](../.agents/skills/lio-log-audit/README.md) | 逐帧 IMU 覆盖范围、首尾缺口与内部空窗 | 自建技能 |
| [模型导入仿真后，重心或转向变了](../.agents/skills/robot-model-parity/README.md) | 质量、质心、惯量和关节轴的逐项差异 | 自建技能 |
| [重置一台仿真机器人，其他机器人也跳动](../.agents/skills/robot-rl-task-check/README.md) | 重置环境、未选中环境与意外状态变化清单 | 自建技能 |
| [训练分数提高，动作却越来越差](../.agents/skills/robot-rl-triage/README.md) | 同一步数下的奖励与误差差值、数值异常位置 | 自建技能 |
| [仿真里走直线，上机后却偏航](../.agents/skills/robot-policy-parity/README.md) | 观测、原始动作和关节目标的分层误差 | 自建技能 |

### 写作与设计

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [把一个悬念写成短篇和有声开场](../.agents/skills/original-story-studio/README.md) | 短篇开篇、有声试读稿与线索揭晓时间对照 | 自建技能 |
| [简绘 UI · 用一句话设计轮足机器人手机地面站](../.agents/skills/brief-to-ui/README.md) | 支持双摇杆、姿态切换和关节读数的手机控制原型 | 自建技能 |

## 6 项个人扩展

从 codex-engineering 的个人扩展中独立整理的专题。各项保留原插件名称和单独的安装名。

### 机器人与控制

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [控制动作跟不上，哪一步先超时？](../.agents/skills/control-loop-replay/README.md) | 控制周期时间线与首个超预算阶段 | 个人扩展 |
| [无人机从哪一刻开始偏离航线？](../.agents/skills/flight-tracking-review/README.md) | 偏差放大的时间区间、相关状态与待查记录 | 个人扩展 |
| [总线数据是丢了还是堵在队列里？](../.agents/skills/robot-bus-trace/README.md) | 按帧号对齐的队列深度、时延和中断位置 | 个人扩展 |
| [没碰到物体，力传感器为什么有读数？](../.agents/skills/force-compensation-review/README.md) | 原始力、工具重力与补偿残差的分项核对 | 个人扩展 |

### 科研与论文

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [同一篇论文的两份代码，结果能直接比吗？](../.agents/skills/robot-reproduction-review/README.md) | 论文版本、复现代码和评测条件的可比性对照表 | 个人扩展 |

### 软件开发

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [赛规更新后，哪些项目需要重新验收？](../.agents/skills/competition-rules-review/README.md) | 条款变化、影响范围与需要重新执行的验收项 | 个人扩展 |
