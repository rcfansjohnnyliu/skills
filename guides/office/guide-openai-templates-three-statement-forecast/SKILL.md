---
name: guide-openai-templates-three-statement-forecast
description: "用于三表联动模板的任务指南。把假设与三张财务报表关联起来，方便检查情景变化。配合对应工具使用。"
---

# 联动预测利润、资产和现金流

这份独立任务指南用于整理输入和复核结果。实际执行依赖 `openai-templates:artifact-template-three-statement-forecast` 或兼容工具，指南不含原程序、账户或访问权限。

## 任务步骤

1. 围绕本次问题整理给定历史财务表，指出资料里会改变结论的缺口。
2. 根据可用资料和工具，连接公式和假设。保留原始资料的标题、数字口径和时间范围。对比修改前后关键数字、格式和缺失项，保存时保留原始版本。
3. 输出预测工作簿。把假设与三张财务报表关联起来，方便检查情景变化。如果原工具不可用，先返回根据现有资料能确认的内容和下一步操作，明确标出未执行的步骤。

此功能由 openai-templates 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

## 试用请求

用示例数据建立三表联动工作簿，将输入假设单独列出并检查平衡关系。

对应工具入口 `openai-templates:artifact-template-three-statement-forecast`
