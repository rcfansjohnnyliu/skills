[← PCB 与电子](../../../docs/pcb.md)　/　画板与检查电路　·　[全部分类](../../../README.md)

# 打板前检查 KiCad 原理图和 PCB

把连接、封装或布局问题定位到元件编号，方便回到图上修改。

**第三方指南** · `guide-kicad`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#kicad) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 原理图与 PCB 文件 | 按位号定位的问题表 |

本包是中文操作指南。实际执行需要 `kicad` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 间距还差 0.08 mm

[![示例板上两条走线净距 0.12 mm，低于项目要求的 0.20 mm](../../../docs/media/pcb.png)](https://rcfansjohnnyliu.github.io/workflows.html#example-pcb)

[打开交互演示](https://rcfansjohnnyliu.github.io/workflows.html#example-pcb) · 示例数据。切换两档净距查看判定。这里演示一条规则，完整设计需在 KiCad 内检查。

将两条线的边缘净距改成 0.24 mm 后，这一项满足示例规则。完整工程还要按项目的网络类别执行 DRC。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#kicad)选择「下载指南」，解压并保留整个 `guide-kicad` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-kicad`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 按项目的 0.20 mm 最小净距检查板上的相邻走线。给出网络名、位置、实际净距和差额。把 0.12 mm 调整到 0.24 mm 后还要检查什么？若没有执行 DRC，请注明。

## 工具与来源

请下载原作者仓库，解压后查找 kicad，按原作者说明安装。 保留同一版工程和自定义库。没有执行 ERC 或 DRC 时应注明。

[aklofas/kicad-happy](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/kicad) · [原项目 ZIP](https://github.com/aklofas/kicad-happy/archive/6b9767e19979cdef91631573753b1547efdbeab9.zip)

---

[← 返回PCB 与电子](../../../docs/pcb.md)　·　[在嘉立创 EDA 里修改原理图和 PCB](../../../guides/pcb/guide-easyeda-agent/README.md) · [确认板上的接口能对准外壳开口](../../../guides/pcb/guide-text-to-cad-pcb/README.md)
