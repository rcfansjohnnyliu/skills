[← 机器人与控制](../../../docs/robot.md)　/　从仿真到实机　·　[全部分类](../../../README.md)

# 训练分数提高，动作却越来越差

在相同训练步数上对照分数和跟踪误差，定位异常开始的阶段。

**自建技能** · `robot-rl-triage`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#robot-rl-triage) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 训练曲线与评估记录 | 同一步数下的奖励与误差差值、数值异常位置 |

## 样例运行结果

![第 500 步奖励差 +1.00，第 500 步误差差值 −0.05。同一步上，奖励上升且误差下降。](../../../docs/examples/robot-rl-triage.svg)

第 500 步候选组相对基线的奖励增加 1，误差减少 0.05。这是同一步的比较，不能外推到整轮训练。

横轴使用相同训练步数，比较候选组减基线的结果。再检查多次运行的波动，单个点不能代表整条训练曲线。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#robot-rl-triage)选择「下载技能」，解压并保留整个 `robot-rl-triage` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `robot-rl-triage`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 按相同训练步数比较两次运行的奖励和跟踪误差，定位首次非有限值，提出下一轮只改一个变量的实验。

## 复现仓库里的样例

进入解压后的技能文件夹，用 Python 运行自带的合成数据。脚本只做离线分析，不连接硬件。

```sh
python -B scripts/check.py references/example.json
```

[样例数据](references/example.json) · [输入字段与判据](references/check.md) · [检查脚本](scripts/check.py)

机器人相关选题参考 [LocoWiki](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff)。

---

[← 返回机器人与控制](../../../docs/robot.md)　·　[模型导入仿真后，重心或转向变了](../../../.agents/skills/robot-model-parity/README.md) · [重置一台仿真机器人，其他机器人也跳动](../../../.agents/skills/robot-rl-task-check/README.md)
