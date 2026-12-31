[← PCB 与电子](../../../docs/pcb.md)　/　画板与检查电路　·　[全部分类](../../../README.md)

# 选芯片并规划各模块怎么连接

根据供电、信号和接口要求整理候选器件与连接方案。

**第三方指南** · `guide-codex-engineering-electronics-hardware-engineering`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--electronics-hardware-engineering) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 供电与接口需求 | 器件与接口方案 |

本包是中文操作指南。实际执行需要 `codex-engineering:electronics-hardware-engineering` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![采样峰值 90 mA，写入峰值 160 mA。同时发生时合计 250 mA。](../../../docs/examples/codex-engineering--electronics-hardware-engineering.svg)

把传感器采样和存储写入标在同一时间轴。峰值是否同时出现会改变支路预算，还要计入其余负载。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--electronics-hardware-engineering)选择「下载指南」，解压并保留整个 `guide-codex-engineering-electronics-hardware-engineering` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-codex-engineering-electronics-hardware-engineering`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 为便携数据记录仪整理电源树与传感器接口，注明各支路的峰值预算。

## 工具与来源

此功能由 codex-engineering 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回PCB 与电子](../../../docs/pcb.md)　·　[在嘉立创 EDA 里修改原理图和 PCB](../../../guides/pcb/guide-easyeda-agent/README.md) · [打板前检查 KiCad 原理图和 PCB](../../../guides/pcb/guide-kicad/README.md)
