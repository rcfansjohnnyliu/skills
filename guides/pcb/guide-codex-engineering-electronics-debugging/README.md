[← PCB 与电子](../../../docs/pcb.md)　/　排查电路板故障　·　[全部分类](../../../README.md)

# 板子上电不工作，先量哪里？

按故障现象安排测点，说明每个测量结果能排除什么问题。

**第三方指南** · `guide-codex-engineering-electronics-debugging`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--electronics-debugging) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 原理图和测量波形 | 故障假设与测点 |

本包是中文操作指南。实际执行需要 `codex-engineering:electronics-debugging` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![电源波形异常 启动后 6 ms，复位信号变化 启动后 8 ms。两次变化相隔 2 ms。](../../../docs/examples/codex-engineering--electronics-debugging.svg)

将波形放到同一时间基准，核对触发条件。事件先后只能给出排查顺序，不能单独证明因果。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--electronics-debugging)选择「下载指南」，解压并保留整个 `guide-codex-engineering-electronics-debugging` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-codex-engineering-electronics-debugging`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 对照上电波形和复位网络，列出可能导致反复复位的原因并按证据排序。

## 工具与来源

此功能由 codex-engineering 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回PCB 与电子](../../../docs/pcb.md)　·　[查电路板上容易产生干扰的地方](../../../guides/pcb/guide-emc/README.md) · [安排单片机任务，避免互相阻塞](../../../guides/pcb/guide-codex-engineering-embedded-systems-engineering/README.md)
