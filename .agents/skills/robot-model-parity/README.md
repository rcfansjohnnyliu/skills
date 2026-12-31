[← 机器人与控制](../../../docs/robot.md)　/　从仿真到实机　·　[全部分类](../../../README.md)

# 模型导入仿真后，重心或转向变了

逐个零件对比质量、重心和关节正方向，找出导出差异。

**自建技能** · `robot-model-parity`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#robot-model-parity) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 两份刚体与关节表 | 质量、质心、惯量和关节轴的逐项差异 |

## 样例运行结果

![源模型总质量 2 kg，目标模型总质量 2 kg。质量一致后继续核对质心和轴向。](../../../docs/examples/robot-model-parity.svg)

两份输入声明的总质量均为 2 kg。样例的质心、惯量与关节轴比较未检出超差。

先把固定关节合并到同一刚体组，再比对各自的局部坐标和惯量参考点。质量相同仍可能出现转向相反。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#robot-model-parity)选择「下载技能」，解压并保留整个 `robot-model-parity` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `robot-model-parity`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 对齐 CAD 与 URDF 刚体组。先检查单位和固定关节合并，再比较质心、惯量和关节正方向，把未提供的碰撞数据单列。

## 复现仓库里的样例

进入解压后的技能文件夹，用 Python 运行自带的合成数据。脚本只做离线分析，不连接硬件。

```sh
python -B scripts/check.py references/example.json
```

[样例数据](references/example.json) · [输入字段与判据](references/check.md) · [检查脚本](scripts/check.py)

机器人相关选题参考 [LocoWiki](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff)。

---

[← 返回机器人与控制](../../../docs/robot.md)　·　[重置一台仿真机器人，其他机器人也跳动](../../../.agents/skills/robot-rl-task-check/README.md) · [训练分数提高，动作却越来越差](../../../.agents/skills/robot-rl-triage/README.md)
