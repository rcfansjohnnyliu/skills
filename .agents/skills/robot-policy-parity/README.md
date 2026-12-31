[← 机器人与控制](../../../docs/robot.md)　/　从仿真到实机　·　[全部分类](../../../README.md)

# 仿真里走直线，上机后却偏航

逐帧比对输入和动作，找出部署程序第一次算出不同结果的位置。

**自建技能** · `robot-policy-parity`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#robot-policy-parity) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 同帧输入和分层输出 | 观测、原始动作和关节目标的分层误差 |

## 样例运行结果

![检查范围 3 层 × 4 个值，最大绝对差 0。12 个数值均对齐。](../../../docs/examples/robot-policy-parity.svg)

观测、原始动作与目标值各比较了 4 个数，共 12 个。每一层的最大绝对差为 0。

从观测、原始动作到目标关节逐层对比。若只在最后一层出现差异，检查关节排序、缩放和裁剪。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#robot-policy-parity)选择「下载技能」，解压并保留整个 `robot-policy-parity` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `robot-policy-parity`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 用一段非对称输入比较训练端与部署端的观测、原始动作和关节目标。报告首次差异，区分归一化、关节顺序与输出裁剪。

## 复现仓库里的样例

进入解压后的技能文件夹，用 Python 运行自带的合成数据。脚本只做离线分析，不连接硬件。

```sh
python -B scripts/check.py references/example.json
```

[样例数据](references/example.json) · [输入字段与判据](references/check.md) · [检查脚本](scripts/check.py)

机器人相关选题参考 [LocoWiki](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff)。

---

[← 返回机器人与控制](../../../docs/robot.md)　·　[模型导入仿真后，重心或转向变了](../../../.agents/skills/robot-model-parity/README.md) · [重置一台仿真机器人，其他机器人也跳动](../../../.agents/skills/robot-rl-task-check/README.md)
