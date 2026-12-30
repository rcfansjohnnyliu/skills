---
name: guide-text-to-cad-robot-simulation
description: "用于机器人描述文件的任务指南。根据关节方向、尺寸与质量生成 URDF 或 MJCF 描述。配合对应工具使用。"
---

# 把连杆和关节整理成仿真模型

这份独立任务指南用于整理输入和复核结果。实际执行依赖 `text-to-cad:robot-simulation` 或兼容工具，指南不含原程序、账户或访问权限。

## 任务步骤

1. 围绕本次问题整理连杆和关节参数，指出资料里会改变结论的缺口。
2. 根据可用资料和工具，检查坐标与运动链。先统一时间基准、坐标系和通道名称。按时间给出最早出现异常的日志行，分开直接证据和待复核的假设。
3. 输出URDF 或 MJCF。根据关节方向、尺寸与质量生成 URDF 或 MJCF 描述。如果原工具不可用，先返回根据现有资料能确认的内容和下一步操作，明确标出未执行的步骤。

请下载原作者仓库，解压后查找 robot-simulation，按原作者说明安装。

## 试用请求

按附件两连杆机构建立 URDF，核对轴向和关节限位，缺少的惯量标成待补。

上游项目 https://github.com/earthtojake/text-to-cad/tree/main/skills/robot-simulation
