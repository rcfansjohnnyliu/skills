[← 机器人与控制](../../../docs/robot.md)　/　选电机与减速器　·　[全部分类](../../../README.md)

# 这台电机能带动我的关节吗？

比较不同减速比，标出扭矩余量最小的转速和可能过载的时段。

**自建技能** · `joint-actuator-sizing`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#joint-actuator-sizing) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 负载轨迹与电机曲线 | 逐工况电机转速、所需扭矩和最小连续余量 |

## 第二个工况更接近连续上限

[![在机器人演示中加重 20%，第二个工况超出连续扭矩上限 0.089 N·m](../../../docs/media/robot.png)](https://rcfansjohnnyliu.github.io/workflows.html#example-robot)

[打开交互演示](https://rcfansjohnnyliu.github.io/workflows.html#example-robot) · 示例数据。上图加重 20%，下方脚本使用原负载。

在 600 rpm 和 1,200 rpm 两个工况点，连续扭矩余量分别是 0.344 和 0.059 N·m。第二点余量更小，输出中的热验证状态仍为 not_evaluated。

给定减速比 6 和效率 90%，第二点输出 4 N·m 需要约 0.741 N·m 电机扭矩。曲线在这里允许 0.8 N·m，剩余约 0.059 N·m。还需单独评估温升。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#joint-actuator-sizing)选择「下载技能」，解压并保留整个 `joint-actuator-sizing` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `joint-actuator-sizing`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 按减速比 6、效率 90% 比较两个工况的扭矩余量。保持转速不变，把负载加重 20% 后重算，指出最先越界的点和还缺的热验证数据。

## 复现仓库里的样例

进入解压后的技能文件夹，用 Python 运行自带的合成数据。脚本只做离线分析，不连接硬件。

```sh
python -B scripts/check.py references/example.json
```

[样例数据](references/example.json) · [输入字段与判据](references/check.md) · [检查脚本](scripts/check.py)

机器人相关选题参考 [LocoWiki](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff)。

---

[← 返回机器人与控制](../../../docs/robot.md)　·　[电机动作总慢半拍，慢在哪里？](../../../.agents/skills/actuator-log-identification/README.md) · [机器人走路拖脚，先查哪条腿？](../../../.agents/skills/legged-contact-review/README.md)
