[← 机器人与控制](../../../docs/robot.md)　/　从仿真到实机　·　[全部分类](../../../README.md)

# 重置一台仿真机器人，其他机器人也跳动

比较重置前后的数据，找到被意外影响的训练环境。

**自建技能** · `robot-rl-task-check`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#robot-rl-task-check) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 观测、动作和重置快照 | 重置环境、未选中环境与意外状态变化清单 |

## 样例运行结果

![环境 a 执行重置，环境 b 状态保持。样例没有出现跨环境联动。](../../../docs/examples/robot-rl-task-check.svg)

只重置了环境 a。环境 b 保持不变，未发现意外联动。

比较同一仿真步前后的状态切片。只要未选中环境的动作缓冲被清零，就需要检查批量索引。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#robot-rl-task-check)选择「下载技能」，解压并保留整个 `robot-rl-task-check` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `robot-rl-task-check`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 对比局部重置前后两个环境的观测和动作，检查未重置环境是否变化，再区分任务终止和时间截断。

## 复现仓库里的样例

进入解压后的技能文件夹，用 Python 运行自带的合成数据。脚本只做离线分析，不连接硬件。

```sh
python -B scripts/check.py references/example.json
```

[样例数据](references/example.json) · [输入字段与判据](references/check.md) · [检查脚本](scripts/check.py)

机器人相关选题参考 [LocoWiki](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff)。

---

[← 返回机器人与控制](../../../docs/robot.md)　·　[模型导入仿真后，重心或转向变了](../../../.agents/skills/robot-model-parity/README.md) · [训练分数提高，动作却越来越差](../../../.agents/skills/robot-rl-triage/README.md)
