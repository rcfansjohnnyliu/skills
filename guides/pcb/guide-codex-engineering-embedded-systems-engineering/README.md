[← PCB 与电子](../../../docs/pcb.md)　/　排查电路板故障　·　[全部分类](../../../README.md)

# 安排单片机任务，避免互相阻塞

明确各任务的执行周期、接口和时间预算。

**第三方指南** · `guide-codex-engineering-embedded-systems-engineering`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--embedded-systems-engineering) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 实时任务和资源限制 | 调度和接口清单 |

本包是中文操作指南。实际执行需要 `codex-engineering:embedded-systems-engineering` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![控制任务周期 2 ms，一次日志写入 5 ms。同步写入可能拖慢控制。](../../../docs/examples/codex-engineering--embedded-systems-engineering.svg)

检查日志写入时是否持有共享锁，再用调度记录看控制任务实际何时得到执行。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--embedded-systems-engineering)选择「下载指南」，解压并保留整个 `guide-codex-engineering-embedded-systems-engineering` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-codex-engineering-embedded-systems-engineering`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 为采样、控制和日志任务画出时间线，说明哪些操作可能阻塞高优先级任务。

## 工具与来源

此功能由 codex-engineering 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回PCB 与电子](../../../docs/pcb.md)　·　[查电路板上容易产生干扰的地方](../../../guides/pcb/guide-emc/README.md) · [板子上电不工作，先量哪里？](../../../guides/pcb/guide-codex-engineering-electronics-debugging/README.md)
