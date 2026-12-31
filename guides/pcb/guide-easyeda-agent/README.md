[← PCB 与电子](../../../docs/pcb.md)　/　画板与检查电路　·　[全部分类](../../../README.md)

# 在嘉立创 EDA 里修改原理图和 PCB

按确认的要求操作工程副本，再读回连接和布局，列出设计规则问题。

**第三方指南** · `guide-easyeda-agent`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#easyeda-agent) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 工程副本与接口约束 | 网络、几何与 DRC 记录 |

本包是中文操作指南。实际执行需要 `easyeda-agent` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![接口 J1 向右移 2 mm，受影响区域 板边与差分线。先生成移位预览。](../../../docs/examples/easyeda-agent.svg)

用板框和安装孔建立坐标基准。修改前列出会受影响的网络，在工程副本中调整后再运行规则检查。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#easyeda-agent)选择「下载指南」，解压并保留整个 `guide-easyeda-agent` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-easyeda-agent`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 先只读检查当前工程的 USB 接口位置、相关网络和安装孔间距。给出移位建议和需要复查的规则，暂不写入工程。

## 工具与来源

请下载原作者仓库，解压后查找 easyeda-agent，按原作者说明安装。 需要专业版、easyeda CLI、守护进程和可用连接器。执行修改后应回读保存结果。

[zhoushoujianwork/easyeda-agent](https://github.com/zhoushoujianwork/easyeda-agent/tree/main/.agents/skills/easyeda-agent) · [原项目 ZIP](https://github.com/zhoushoujianwork/easyeda-agent/archive/refs/heads/main.zip)

---

[← 返回PCB 与电子](../../../docs/pcb.md)　·　[打板前检查 KiCad 原理图和 PCB](../../../guides/pcb/guide-kicad/README.md) · [确认板上的接口能对准外壳开口](../../../guides/pcb/guide-text-to-cad-pcb/README.md)
