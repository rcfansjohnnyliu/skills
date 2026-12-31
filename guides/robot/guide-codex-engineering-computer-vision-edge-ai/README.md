[← 机器人与控制](../../../docs/robot.md)　/　排查通信和传感器　·　[全部分类](../../../README.md)

# 摄像头识别模型放到小板上跑得动吗？

在同样的图像上比较识别精度和处理一帧所需的时间。

**第三方指南** · `guide-codex-engineering-computer-vision-edge-ai`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--computer-vision-edge-ai) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 图像集和目标硬件 | 精度和延迟对照 |

本包是中文操作指南。实际执行需要 `codex-engineering:computer-vision-edge-ai` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![模型 A 延迟 18 ms，模型 B 延迟 26 ms。B 每帧多用 8 ms。](../../../docs/examples/codex-engineering--computer-vision-edge-ai.svg)

固定分辨率、设备和预热轮数，再按光照条件比较漏检。延迟更低不代表弱光下更合适。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--computer-vision-edge-ai)选择「下载指南」，解压并保留整个 `guide-codex-engineering-computer-vision-edge-ai` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-codex-engineering-computer-vision-edge-ai`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 比较两版检测器在同一设备上的漏检和延迟，按光照条件拆分失败样本。

## 工具与来源

此功能由 codex-engineering 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回机器人与控制](../../../docs/robot.md)　·　[能看到设备却收不到 ROS 2 消息](../../../.agents/skills/ros2-runtime-triage/README.md) · [雷达转弯时把一面墙扫成两面](../../../.agents/skills/lio-log-audit/README.md)
