[← 机器人与控制](../../../docs/robot.md)　/　选电机与减速器　·　[全部分类](../../../README.md)

# 电机动作总慢半拍，慢在哪里？

用两段测试记录估算响应延迟、增益和摩擦，再检查预测误差。

**自建技能** · `actuator-log-identification`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#actuator-log-identification) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 指令、角速度与力矩 | 最佳时移、拟合系数与独立留出段误差 |

## 样例运行结果

![采样周期 2 ms，最佳对齐偏移 1 个采样点。对应指令时延 2 ms。](../../../docs/examples/actuator-log-identification.svg)

最优时延为 1 个采样点，即 2 ms。拟合增益约为 1.20。留出段误差接近零是合成信号的结果。

把反馈向前对齐一个采样周期，再看拟合增益与留出段误差。换成实测记录时，先查两端时间戳是否同源。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#actuator-log-identification)选择「下载技能」，解压并保留整个 `actuator-log-identification` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `actuator-log-identification`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 用第一段轨迹辨识指令时延、增益和摩擦，第二段仅用于验证。报告留出误差和激励不足的参数。

## 复现仓库里的样例

进入解压后的技能文件夹，用 Python 运行自带的合成数据。脚本只做离线分析，不连接硬件。

```sh
python -B scripts/check.py references/example.json
```

[样例数据](references/example.json) · [输入字段与判据](references/check.md) · [检查脚本](scripts/check.py)

机器人相关选题参考 [LocoWiki](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff)。

---

[← 返回机器人与控制](../../../docs/robot.md)　·　[这台电机能带动我的关节吗？](../../../.agents/skills/joint-actuator-sizing/README.md) · [机器人走路拖脚，先查哪条腿？](../../../.agents/skills/legged-contact-review/README.md)
