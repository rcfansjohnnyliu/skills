---
name: guide-text-to-cad-sendcutsend
description: "用于板件加工预检的任务指南。按 SendCutSend 要求检查轮廓、孔和折弯位置。配合对应工具使用。"
---

# 发板件去切割前查工艺问题

这份独立任务指南用于整理输入和复核结果。实际执行依赖 `text-to-cad:sendcutsend` 或兼容工具，指南不含原程序、账户或访问权限。

## 任务步骤

1. 围绕本次问题整理DXF 或 STEP，指出资料里会改变结论的缺口。
2. 根据可用资料和工具，按材料核对限制。保留单位、基准、版本和公差。区分估算、离线计算和重新打开模型后的实测，附上能重复核对的位置。
3. 输出供应商工艺问题表。按 SendCutSend 要求检查轮廓、孔和折弯位置。如果原工具不可用，先返回根据现有资料能确认的内容和下一步操作，明确标出未执行的步骤。

请下载原作者仓库，解压后查找 sendcutsend，按原作者说明安装。

## 试用请求

核对这份折弯件的孔边距、折弯间距和厚度，标出需要供应商确认的项。

上游项目 https://github.com/earthtojake/text-to-cad/tree/main/skills/sendcutsend
