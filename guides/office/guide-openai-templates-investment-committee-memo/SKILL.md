---
name: guide-openai-templates-investment-committee-memo
description: "用于项目评议备忘录模板的任务指南。整理依据、关键假设和仍需核实的风险。配合对应工具使用。"
---

# 把项目材料浓缩成评议备忘录

这份独立任务指南用于整理输入和复核结果。实际执行依赖 `openai-templates:artifact-template-investment-committee-memo` 或兼容工具，指南不含原程序、账户或访问权限。

## 任务步骤

1. 围绕本次问题整理项目材料与假设，指出资料里会改变结论的缺口。
2. 根据可用资料和工具，梳理依据和风险。保留原始资料的标题、数字口径和时间范围。对比修改前后关键数字、格式和缺失项，保存时保留原始版本。
3. 输出评议备忘录。整理依据、关键假设和仍需核实的风险。如果原工具不可用，先返回根据现有资料能确认的内容和下一步操作，明确标出未执行的步骤。

此功能由 openai-templates 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

## 试用请求

根据提供的项目材料撰写讨论稿，区分已证实数据与待核实假设。

对应工具入口 `openai-templates:artifact-template-investment-committee-memo`
