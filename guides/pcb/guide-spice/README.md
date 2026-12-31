[← PCB 与电子](../../../docs/pcb.md)　/　画板与检查电路　·　[全部分类](../../../README.md)

# 仿真电路的增益和截止频率

把仿真曲线与手算结果放在一起，发现参数设置或单位错误。

**第三方指南** · `guide-spice`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#spice) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 阻容参数和电路连接 | 增益曲线和截止频率 |

本包是中文操作指南。实际执行需要 `spice` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![RC 参数 10 kΩ × 10 nF，理想截止频率 1.59 kHz。在幅频曲线上找下降约 3 dB 的点。](../../../docs/examples/spice.svg)

一阶无负载模型按 1/(2πRC) 计算。仿真若偏离，先核对电容单位，再看信号源和负载阻抗。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#spice)选择「下载指南」，解压并保留整个 `guide-spice` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-spice`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 对附件里的 10 kΩ 与 10 nF 一阶低通电路做交流扫描，用手算核对截止频率，说明负载阻抗对结果的影响。

## 工具与来源

请下载原作者仓库，解压后查找 spice，按原作者说明安装。 需可用的 ngspice、LTspice 或 Xyce。标清模型来源和近似条件。

[aklofas/kicad-happy](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/spice) · [原项目 ZIP](https://github.com/aklofas/kicad-happy/archive/6b9767e19979cdef91631573753b1547efdbeab9.zip)

---

[← 返回PCB 与电子](../../../docs/pcb.md)　·　[在嘉立创 EDA 里修改原理图和 PCB](../../../guides/pcb/guide-easyeda-agent/README.md) · [打板前检查 KiCad 原理图和 PCB](../../../guides/pcb/guide-kicad/README.md)
