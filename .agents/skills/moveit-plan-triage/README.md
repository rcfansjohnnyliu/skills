[← 机器人与控制](../../../docs/robot.md)　/　查运动与控制异常　·　[全部分类](../../../README.md)

# 机械臂能抓住，为什么抬不起来？

从接近到抬升逐步检查，定位首次失败和可能的碰撞。

**自建技能** · `moveit-plan-triage`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#moveit-plan-triage) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 规划阶段与场景快照 | 分阶段规划场景、工件附着情况与首个可见失败 |

## 样例运行结果

![接近阶段 未附着，抬升阶段 已附着 part。夹取状态切换符合样例预期。](../../../docs/examples/moveit-plan-triage.svg)

接近时没有附着工件，抬升时已附着 part。样例中的两个阶段都没有观察到失败。

按接近、闭合、抬升分别保存规划场景。若夹爪闭合后物体仍留在世界物体列表，先查附着事件。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#moveit-plan-triage)选择「下载技能」，解压并保留整个 `moveit-plan-triage` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `moveit-plan-triage`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 比较空夹具和附着工件后的规划记录。找到首次失败的阶段，区分逆解、碰撞与时间参数化，并列出最小复现输入。

## 复现仓库里的样例

进入解压后的技能文件夹，用 Python 运行自带的合成数据。脚本只做离线分析，不连接硬件。

```sh
python -B scripts/check.py references/example.json
```

[样例数据](references/example.json) · [输入字段与判据](references/check.md) · [检查脚本](scripts/check.py)

机器人相关选题参考 [LocoWiki](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff)。

---

[← 返回机器人与控制](../../../docs/robot.md)　·　[机器人走路拖脚，先查哪条腿？](../../../.agents/skills/legged-contact-review/README.md) · [控制动作跟不上，哪一步先超时？](../../../.agents/skills/control-loop-replay/README.md)
