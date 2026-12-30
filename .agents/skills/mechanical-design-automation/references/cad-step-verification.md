# CAD 建模与 STEP 验证

## 建模

- 将行程、接口、定位面、孔系和标准件安装尺寸建成有含义的参数。设计零件前确认配合对象和装配坐标系。检查零件定位、运动自由度、紧固件与工具空间。沿用已有文件命名、连接方式和原生模型结构。
- 用户指定 SOLIDWORKS、Creo、Fusion 或其他项目流程时，沿用该工具链创建或修改原生零件及装配。先确认本机宿主和适配器能力。Creo 项目使用项目自己的原生工具或已提供的归档，缺少宿主时说明仍需回读的特征。采用可用的本地 CAD 工具对副本量测。只有 STEP 时，按可观察到的几何给出结果，原生特征、装配配合和设计历史从原生文件取证。
- 用脚本自动化时，先用一个代表性零件或装配验证输入、版本、单位、输出位置和错误报告，再处理批量对象。SolidWorks API 以实际安装版本、绑定和参数为准。 [SOLIDWORKS 2023 API 编程指南](https://help.solidworks.com/2023/english/api/help_list.htm?id=1.4)

## 团队协作与跨版本交付

- 先确认作者端与接收端的主版本、Service Pack、模板和所需编辑能力。团队共用同一版本最容易复核。SOLIDWORKS 2024 SP5 可作学习示例。团队已用 Autodesk Fusion（Fusion 360）协作时，记录项目、设计版本和外部组件引用，按现有权限操作。
- 保留源文件，在副本上处理兼容性。按 [SOLIDWORKS 2025 官方说明](https://help.solidworks.com/2025/english/SolidWorks/sldworks/c_Save_SW_Docs_Previous_Versions.htm)，从 2024 起，有效订阅可将零件、装配和工程图另存到前两个主版本。2025 可另存到 2024 或 2023，2022 超出该范围。实际操作核对当前版本许可与 [Previous Release Check](https://help.solidworks.com/2025/english/SolidWorks/sldworks/r_previous_release_check_dialog_box.htm)，记录不兼容特征及变更后果。
- 在目标版本重开完整引用集，重建后核对关键尺寸、配合、配置与工程图视图。无法实测时标记兼容性待验证。若只需交流几何和审图，可另交 STEP 与 PDF，并说明原生编辑能力、配合和设计历史的交付范围。
- 新项目没有既定规范时，组件及参数优先用英文与下划线，如 `left_knee_link`、`pivot_spacing_mm`。中文说明可附英文菜单名和术语。保留既有文件、引用和界面语言。

## 对比原生基准与 STEP

1. 记录原生模型版本、配置、装配实例范围、抑制和隐藏项策略、参考坐标系、导出选项及文件单位。用可信原生测量或合格样件作为基准，统一导出和回读的对象范围。
2. 取得两边的实体数、壳体或曲面数量、轴对齐包围盒的最小／最大值、每轴尺寸和体积。装配体按需要核对组件实例数量与位姿。包围盒对坐标系与姿态敏感。可用质心补充比较。质量对比需要相同的密度、材料和覆盖范围。
3. 将数据统一到同一单位和坐标系。m 到 mm 的长度比例为 1000，m³ 到 mm³ 的体积比例为 10⁹。SOLIDWORKS API 的系统单位与图面显示可能不同，读取 IMassProperty 时检查 `UseSystemUnits` 及所用坐标系。保留原始单位与换算。 [SOLIDWORKS 2023 API 质量属性](https://help.solidworks.com/2023/english/api/sldworksapiprogguide/Overview/Mass_Properties.htm?id=1.4.38) · [STEP 导出设置](https://help.solidworks.com/2023/English/solidworks/sldworks/t_exporting_step_configuration_data.htm)
4. 逐项记录基准值、测量值、差值、比较阈值及来源、结果。实体是否应合并或拆分取决于预期导出规则。用户未给阈值时给出数值差并标为待验证。总体指标可能漏掉局部孔、倒角、错位或接触。对关键特征补做尺寸、装配位置或干涉检查。

| 对象／配置 | 指标 | 原生基准 | STEP 回读 | 单位与基准 | 差值 | 阈值来源 | 结果 |
|---|---|---:|---:|---|---:|---|---|
| 记录实际对象 | 选用实际测量指标 | | | | | | |

可用现有 SolidWorks 测量、CAD 插件或本地几何读取工具取实测值。记录读取器、版本和文件。若任务已经使用原生 CAD 校核流程，并存在已配置的 `mechanical-verification` 技能，可用其执行该后端检查。
