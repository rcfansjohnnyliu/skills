[← 机器人与控制](../../../docs/robot.md)　/　排查通信和传感器　·　[全部分类](../../../README.md)

# 没碰到物体，力传感器为什么有读数？

分开零点误差和工具自重，检查两处是否重复扣除重力。

**个人扩展** · `force-compensation-review`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#sensor-instrumentation-engineering) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 标定与空载记录 | 原始力、工具重力与补偿残差的分项核对 |

从 `codex-engineering:sensor-instrumentation-engineering` 的个人扩展中单独整理，保留专题资料。安装这个版本不需要覆盖原插件。

## 示例结果

![驱动层 已扣工具自重，控制层 再次扣除。检查两处补偿是否重复。](../../../docs/examples/sensor-instrumentation-engineering.svg)

用两种空载姿态回放原始力和补偿后的力。残差随重力投影变化时，优先核对变换方向与补偿位置。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#sensor-instrumentation-engineering)选择「下载技能」，解压并保留整个 `force-compensation-review` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `force-compensation-review`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 对照两组空载姿态和标定矩阵，检查驱动与控制端是否重复扣除了工具自重。

**随包资料**　[force](references/force.md)

机器人相关选题参考 [LocoWiki](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff)。

---

[← 返回机器人与控制](../../../docs/robot.md)　·　[能看到设备却收不到 ROS 2 消息](../../../.agents/skills/ros2-runtime-triage/README.md) · [雷达转弯时把一面墙扫成两面](../../../.agents/skills/lio-log-audit/README.md)
