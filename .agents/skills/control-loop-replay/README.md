[← 机器人与控制](../../../docs/robot.md)　/　查运动与控制异常　·　[全部分类](../../../README.md)

# 控制动作跟不上，哪一步先超时？

把估计、求解和执行记录排在同一时间线上，找出第一个延误点。

**个人扩展** · `control-loop-replay`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#control-robotics-engineering) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 闭环回放与控制周期 | 控制周期时间线与首个超预算阶段 |

从 `codex-engineering:control-robotics-engineering` 的个人扩展中单独整理，保留专题资料。安装这个版本不需要覆盖原插件。

## 示例结果

![控制截止时间 5.0 ms，命令送达时间 6.4 ms。本周期错过截止点 1.4 ms。](../../../docs/examples/control-robotics-engineering.svg)

以本周期开始时刻为零点，依次标出估计完成、求解完成和命令到达。哪一段首次超预算，就先查那一段。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#control-robotics-engineering)选择「下载技能」，解压并保留整个 `control-loop-replay` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `control-loop-replay`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 把同一次回放的估计、求解与执行记录按时间排齐。哪一段最先错过截止时间？

**随包资料**　[bus](references/bus.md) · [flight](references/flight.md) · [force](references/force.md) · [motion](references/motion.md)

机器人相关选题参考 [LocoWiki](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff)。

---

[← 返回机器人与控制](../../../docs/robot.md)　·　[机器人走路拖脚，先查哪条腿？](../../../.agents/skills/legged-contact-review/README.md) · [机械臂能抓住，为什么抬不起来？](../../../.agents/skills/moveit-plan-triage/README.md)
