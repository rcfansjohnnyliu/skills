[← 机器人与控制](../../../docs/robot.md)　/　排查通信和传感器　·　[全部分类](../../../README.md)

# 总线数据是丢了还是堵在队列里？

按报文编号追踪采样、接收和读取，找到首次中断的位置。

**个人扩展** · `robot-bus-trace`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#embedded-engineering) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 总线帧与序列号 | 按帧号对齐的队列深度、时延和中断位置 |

从 `codex-engineering:embedded-engineering` 的个人扩展中单独整理，保留专题资料。安装这个版本不需要覆盖原插件。

## 示例结果

![连续收到帧号 61 → 62 → 63，队列深度 1 → 3 → 6。先查积压，再查丢帧。](../../../docs/examples/embedded-engineering.svg)

这三帧的序号连续，但队列持续增长。将入队与消费时间放到一条时间线上，确认最早开始等待的帧。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#embedded-engineering)选择「下载技能」，解压并保留整个 `robot-bus-trace` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `robot-bus-trace`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 从这段总线记录抽一帧，核对字节序和比例，再按序号找出第一次积压。

**随包资料**　[bus](references/bus.md)

机器人相关选题参考 [LocoWiki](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff)。

---

[← 返回机器人与控制](../../../docs/robot.md)　·　[能看到设备却收不到 ROS 2 消息](../../../.agents/skills/ros2-runtime-triage/README.md) · [雷达转弯时把一面墙扫成两面](../../../.agents/skills/lio-log-audit/README.md)
