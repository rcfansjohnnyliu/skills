[← 机器人与控制](../../../docs/robot.md)　/　查运动与控制异常　·　[全部分类](../../../README.md)

# 机器人走路拖脚，先查哪条腿？

逐条腿比较计划和实际触地时刻，标出提前或落后的毫秒数。

**自建技能** · `legged-contact-review`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#legged-contact-review) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 足端力与接触计划 | 按腿和接触事件排列的时间差与匹配结果 |

## 样例运行结果

![四腿计划 每腿 2 次，实际匹配 8 次接触。八个接触事件时间差均为零。](../../../docs/examples/legged-contact-review.svg)

四条腿各有两次可比较的接触事件。各次时间差为 0，未发现腿序互换。

按腿编号逐一比较计划落脚与触地记录。若只有一条腿滞后，先确认腿序与接触阈值，再判断步态问题。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#legged-contact-review)选择「下载技能」，解压并保留整个 `legged-contact-review` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `legged-contact-review`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 对齐四条腿的计划与实测接触事件，按腿列出提前或滞后的毫秒数，检查腿序是否互换。

## 复现仓库里的样例

进入解压后的技能文件夹，用 Python 运行自带的合成数据。脚本只做离线分析，不连接硬件。

```sh
python -B scripts/check.py references/example.json
```

[样例数据](references/example.json) · [输入字段与判据](references/check.md) · [检查脚本](scripts/check.py)

机器人相关选题参考 [LocoWiki](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff)。

---

[← 返回机器人与控制](../../../docs/robot.md)　·　[机械臂能抓住，为什么抬不起来？](../../../.agents/skills/moveit-plan-triage/README.md) · [控制动作跟不上，哪一步先超时？](../../../.agents/skills/control-loop-replay/README.md)
