[← 机器人与控制](../../../docs/robot.md)　/　排查通信和传感器　·　[全部分类](../../../README.md)

# 雷达转弯时把一面墙扫成两面

对照点云和惯性传感器的时间戳，找出数据空缺。

**自建技能** · `lio-log-audit`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#lio-log-audit) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 扫描时间与 IMU 序列 | 逐帧 IMU 覆盖范围、首尾缺口与内部空窗 |

## 样例运行结果

![扫描开始 10 ms，扫描结束 50 ms。这一帧有完整的 IMU 时间覆盖。](../../../docs/examples/lio-log-audit.svg)

第 0 帧扫描覆盖 10 至 50 ms。IMU 在首尾均无短缺，窗口内没有记录到空窗。

检查扫描区间首尾缺口和中间最大采样空窗。即便都覆盖，也还要核对点内相对时间、外参与单位。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#lio-log-audit)选择「下载技能」，解压并保留整个 `lio-log-audit` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `lio-log-audit`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 核对每帧扫描的起止时间和 IMU 覆盖，找出最大空窗，说明哪些证据支持时间同步异常。

## 复现仓库里的样例

进入解压后的技能文件夹，用 Python 运行自带的合成数据。脚本只做离线分析，不连接硬件。

```sh
python -B scripts/check.py references/example.json
```

[样例数据](references/example.json) · [输入字段与判据](references/check.md) · [检查脚本](scripts/check.py)

机器人相关选题参考 [LocoWiki](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff)。

---

[← 返回机器人与控制](../../../docs/robot.md)　·　[能看到设备却收不到 ROS 2 消息](../../../.agents/skills/ros2-runtime-triage/README.md) · [总线数据是丢了还是堵在队列里？](../../../.agents/skills/robot-bus-trace/README.md)
