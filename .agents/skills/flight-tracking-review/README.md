[← 机器人与控制](../../../docs/robot.md)　/　查运动与控制异常　·　[全部分类](../../../README.md)

# 无人机从哪一刻开始偏离航线？

对齐计划航线与飞行记录，区分规划、模型和跟踪误差。

**个人扩展** · `flight-tracking-review`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#uav-px4-autopilot-engineering) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 参考轨迹和仿真日志 | 偏差放大的时间区间、相关状态与待查记录 |

从 `codex-engineering:uav-px4-autopilot-engineering` 的个人扩展中单独整理，保留专题资料。安装这个版本不需要覆盖原插件。

## 示例结果

![12.4 秒 跟踪误差平稳，12.6 秒 横向误差扩大。回放两条轨迹之间的转折段。](../../../docs/examples/uav-px4-autopilot-engineering.svg)

对齐仿真参考和估计的坐标系、时间源与采样率。若姿态变化早于位置偏差，从对应区间补取日志。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#uav-px4-autopilot-engineering)选择「下载技能」，解压并保留整个 `flight-tracking-review` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `flight-tracking-review`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 对齐参考轨迹和仿真日志，标出跟踪误差首次放大的时刻，列出需要核对的模型参数。

**随包资料**　[flight](references/flight.md)

机器人相关选题参考 [LocoWiki](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff)。

---

[← 返回机器人与控制](../../../docs/robot.md)　·　[机器人走路拖脚，先查哪条腿？](../../../.agents/skills/legged-contact-review/README.md) · [机械臂能抓住，为什么抬不起来？](../../../.agents/skills/moveit-plan-triage/README.md)
