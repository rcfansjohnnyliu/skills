[← 机器人与控制](../../../docs/robot.md)　/　排查通信和传感器　·　[全部分类](../../../README.md)

# 能看到设备却收不到 ROS 2 消息

检查两端通信设置和回放时钟，定位不匹配或超时的位置。

**自建技能** · `ros2-runtime-triage`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#ros2-runtime-triage) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 端点、时钟和回调日志 | 发布与订阅设置对照、超时周期和未知项 |

## 样例运行结果

![发布端 reliable，订阅端 reliable。示例中的可靠性设置一致。](../../../docs/examples/ros2-runtime-triage.svg)

两端采用 reliable 和 volatile。样例未记录周期超时，其他通信故障仍需结合运行日志。

再比对持久性、话题名和类型。两端 QoS 配置相同，只能排除这一处差异，还要看运行时是否真的收到消息。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#ros2-runtime-triage)选择「下载技能」，解压并保留整个 `ros2-runtime-triage` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `ros2-runtime-triage`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 检查雷达发布端和订阅端的可靠性与持久性，再对照回放时钟、TF 时间窗和回调周期，指出第一处异常。

## 复现仓库里的样例

进入解压后的技能文件夹，用 Python 运行自带的合成数据。脚本只做离线分析，不连接硬件。

```sh
python -B scripts/check.py references/example.json
```

[样例数据](references/example.json) · [输入字段与判据](references/check.md) · [检查脚本](scripts/check.py)

机器人相关选题参考 [LocoWiki](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff)。

---

[← 返回机器人与控制](../../../docs/robot.md)　·　[雷达转弯时把一面墙扫成两面](../../../.agents/skills/lio-log-audit/README.md) · [总线数据是丢了还是堵在队列里？](../../../.agents/skills/robot-bus-trace/README.md)
