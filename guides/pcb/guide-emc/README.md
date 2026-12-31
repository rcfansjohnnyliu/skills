[← PCB 与电子](../../../docs/pcb.md)　/　排查电路板故障　·　[全部分类](../../../README.md)

# 查电路板上容易产生干扰的地方

检查回流路径和接口保护，列出优先修改的位置及测量点。

**第三方指南** · `guide-emc`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#emc) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| PCB、叠层和时钟 | 整改优先级和测点 |

本包是中文操作指南。实际执行需要 `emc` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![时钟线 CLK 跨越地平面开槽，待核查项 回流路径。先在叠层图上追踪返回电流。](../../../docs/examples/emc.svg)

标出走线所在层与对应参考面。再结合实测频谱判断，布局疑点本身不能证明干扰超标。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#emc)选择「下载指南」，解压并保留整个 `guide-emc` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-emc`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 在这块板上标出开关节点、跨分割的时钟线和外接线缆入口。每项给出风险依据、建议测点和复查方式。

## 工具与来源

请下载原作者仓库，解压后查找 emc，按原作者说明安装。 依赖 KiCad 分析数据。规则预检不能替代实验室测试。

[aklofas/kicad-happy](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/emc) · [原项目 ZIP](https://github.com/aklofas/kicad-happy/archive/6b9767e19979cdef91631573753b1547efdbeab9.zip)

---

[← 返回PCB 与电子](../../../docs/pcb.md)　·　[板子上电不工作，先量哪里？](../../../guides/pcb/guide-codex-engineering-electronics-debugging/README.md) · [安排单片机任务，避免互相阻塞](../../../guides/pcb/guide-codex-engineering-embedded-systems-engineering/README.md)
