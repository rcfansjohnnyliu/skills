[← PCB 与电子](../../../docs/pcb.md)　/　画板与检查电路　·　[全部分类](../../../README.md)

# 确认板上的接口能对准外壳开口

核对电路板外形、安装孔和连接器位置，标出结构冲突。

**第三方指南** · `guide-text-to-cad-pcb`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--pcb) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| KiCad 工程 | 接口位置与检查记录 |

本包是中文操作指南。实际执行需要 `text-to-cad:pcb` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![窗口中心 X 32.0 mm，USB 中心 X 33.2 mm。连接器向右偏了 1.2 mm。](../../../docs/examples/text-to-cad--pcb.svg)

确保两份图的原点与观察面一致。中心偏差需要与开口余量、外壳厚度和插头插入空间一起判断。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--pcb)选择「下载指南」，解压并保留整个 `guide-text-to-cad-pcb` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-text-to-cad-pcb`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 对照板框和外壳窗口核对 USB 插座与固定孔位置，列出需要测量的器件高度。

## 工具与来源

请下载原作者仓库，解压后查找 pcb，按原作者说明安装。

[earthtojake/text-to-cad](https://github.com/earthtojake/text-to-cad/tree/main/skills/pcb) · [原项目 ZIP](https://github.com/earthtojake/text-to-cad/archive/refs/heads/main.zip)

---

[← 返回PCB 与电子](../../../docs/pcb.md)　·　[在嘉立创 EDA 里修改原理图和 PCB](../../../guides/pcb/guide-easyeda-agent/README.md) · [打板前检查 KiCad 原理图和 PCB](../../../guides/pcb/guide-kicad/README.md)
