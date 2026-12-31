[← 机器人与控制](../../../docs/robot.md)　/　从仿真到实机　·　[全部分类](../../../README.md)

# 把连杆和关节整理成仿真模型

根据关节方向、尺寸与质量生成 URDF 或 MJCF 描述。

**第三方指南** · `guide-text-to-cad-robot-simulation`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--robot-simulation) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 连杆和关节参数 | URDF 或 MJCF |

本包是中文操作指南。实际执行需要 `text-to-cad:robot-simulation` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![两段连杆 1 个转动关节，模型条目 轴向与限位。缺少惯量时先核对运动学。](../../../docs/examples/text-to-cad--robot-simulation.svg)

用已知角度验证父子连杆的相对运动，区分角度与弧度。未记录惯量的连杆暂不用于动力学结论。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--robot-simulation)选择「下载指南」，解压并保留整个 `guide-text-to-cad-robot-simulation` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-text-to-cad-robot-simulation`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 按附件两连杆机构建立 URDF，核对轴向和关节限位，缺少的惯量标成待补。

## 工具与来源

请下载原作者仓库，解压后查找 robot-simulation，按原作者说明安装。

[earthtojake/text-to-cad](https://github.com/earthtojake/text-to-cad/tree/main/skills/robot-simulation) · [原项目 ZIP](https://github.com/earthtojake/text-to-cad/archive/refs/heads/main.zip)

---

[← 返回机器人与控制](../../../docs/robot.md)　·　[模型导入仿真后，重心或转向变了](../../../.agents/skills/robot-model-parity/README.md) · [重置一台仿真机器人，其他机器人也跳动](../../../.agents/skills/robot-rl-task-check/README.md)
