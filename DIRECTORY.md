# 按需求浏览

[← 仓库首页](README.md) · [只看个人作品](docs/portfolio.md) · [网页搜索](https://rcfansjohnnyliu.github.io/catalog.html) · [安装说明](docs/start.md)

点击任务名称打开图文说明，其中包括需要准备的材料、示例结果、使用请求和获取入口。

## 机械与 CAD

[查看本类示例](docs/mechanical.md) · [在线浏览](https://rcfansjohnnyliu.github.io/catalog.html#mechanical)

### 把照片、图纸或扫描件变成尺寸

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [从照片估算两个孔之间的距离](.agents/skills/image-to-cad/README.md) | 照片标尺、估计孔距、误差来源与补拍建议 | 自建技能 |
| [把扫描件还原成能修改的零件](.agents/skills/mesh-to-cad/README.md) | 拟合几何、误差记录与待补测特征表 | 自建技能 |
| [图纸和实物尺寸不一致，按哪个做？](.agents/skills/measured-reconstruction/README.md) | 按基准整理的尺寸证据表与尺寸链疑点 | 自建技能 |
| [手上几版图纸，先用哪一版？](.agents/skills/design-intake/README.md) | 文件版本索引、冲突记录和开工前的问题清单 | 自建技能 |
| [根据电机铭牌找对安装图](.agents/skills/autonomous-research/README.md) | 型号后缀、安装尺寸、页码和原厂资料入口 | 自建技能 |

### 设计机构、支架与外壳

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [比较丝杆和连杆，选出合适的传动方式](.agents/skills/mechanical-design-automation/README.md) | 传动方案对照、估算前提与样机测量计划 | 自建技能 |
| [设计方便换电池的外壳](.agents/skills/product-enclosure-design/README.md) | 分壳方案、固定方式、走线与拆装检查表 | 自建技能 |
| [提前检查零件装在一起会不会碰撞](.agents/skills/assembly-layout/README.md) | 实例位置、姿态和优先复查的干涉零件对 | 自建技能 |
| [换了电机，支架该改哪里？](.agents/skills/mechanical-cad-workflow/README.md) | 变更范围、保护尺寸和原生文件复核计划 | 自建技能 |
| [检查零件强度和配合间隙](guides/mechanical/guide-codex-engineering-mechanical-design/README.md) | 强度初算与公差表 | 第三方指南 |

### 把尺寸做成可编辑的模型

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [改了板宽，自动跟着移动安装孔](.agents/skills/parametric-part-design/README.md) | 可编辑的零件定义、孔位约束和几何预期 | 自建技能 |
| [在 Fusion 里做能继续修改的零件](.agents/skills/fusion-native-build/README.md) | 原生建模作业、保存路径和重开后的尺寸记录 | 自建技能 |
| [交付换电脑也能打开的装配体](.agents/skills/solidworks-native-build/README.md) | 零件与装配的引用关系、重开结果和未测项 | 自建技能 |
| [按尺寸画出三维零件和切割轮廓](guides/mechanical/guide-text-to-cad-cad/README.md) | 三维模型与切割轮廓 | 第三方指南 |
| [给三维模型做产品展示图](guides/mechanical/guide-text-to-cad-render/README.md) | 产品图或演示视频 | 第三方指南 |

### 核对改动，准备交付

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [改了两个孔，其他孔有没有移位？](.agents/skills/cad-geometry-validation/README.md) | 按特征编号列出的基准、偏差与公差判定 | 自建技能 |
| [导出模型后，整体尺寸有没有变？](.agents/skills/mechanical-verification/README.md) | 外廓、体积与实例位姿的版本对照表 | 自建技能 |
| [交付前清掉旧图纸和过期模型](.agents/skills/review-and-delivery/README.md) | 交付清单、过期待排除文件与验收缺口 | 自建技能 |
| [把三维零件转成 PDF 工程图](guides/mechanical/guide-text-to-cad-engineering-drawing/README.md) | PDF 工程图 | 第三方指南 |
| [估算零件受力后哪里最容易变形](guides/mechanical/guide-text-to-cad-fea/README.md) | 位移与应力分布 | 第三方指南 |

### 打印、加工与材料选择

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [估算 3D 打印耗材并准备切片](guides/mechanical/guide-text-to-cad-print3d/README.md) | G-code 和用料估算 | 第三方指南 |
| [发板件去切割前查工艺问题](guides/mechanical/guide-text-to-cad-sendcutsend/README.md) | 供应商工艺问题表 | 第三方指南 |
| [判断样品适合哪种加工工艺](guides/mechanical/guide-codex-engineering-manufacturing-engineering/README.md) | 试制工艺路线 | 第三方指南 |
| [排查材料开裂或加工后失效的原因](guides/mechanical/guide-codex-engineering-materials-process-rd/README.md) | 失效假设和验证矩阵 | 第三方指南 |

## PCB 与电子

[查看本类示例](docs/pcb.md) · [在线浏览](https://rcfansjohnnyliu.github.io/catalog.html#pcb)

### 选元件、查价格

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [从几十页手册里快速查引脚和电压](guides/pcb/guide-datasheets/README.md) | 带页码的引脚与参数表 | 第三方指南 |
| [把元件清单配成立创商城的下单编号](guides/pcb/guide-lcsc/README.md) | C 编号与冲突项 | 第三方指南 |
| [给一批元件询价](guides/pcb/guide-mouser/README.md) | 缺货与价格阶梯 | 第三方指南 |
| [找有货且符合规格的元件](guides/pcb/guide-digikey/README.md) | 候选报价与手册链接 | 第三方指南 |
| [比较不同地区的元件库存](guides/pcb/guide-element14/README.md) | 分地区库存对照 | 第三方指南 |

### 画板与检查电路

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [在嘉立创 EDA 里修改原理图和 PCB](guides/pcb/guide-easyeda-agent/README.md) | 网络、几何与 DRC 记录 | 第三方指南 |
| [打板前检查 KiCad 原理图和 PCB](guides/pcb/guide-kicad/README.md) | 按位号定位的问题表 | 第三方指南 |
| [确认板上的接口能对准外壳开口](guides/pcb/guide-text-to-cad-pcb/README.md) | 接口位置与检查记录 | 第三方指南 |
| [仿真电路的增益和截止频率](guides/pcb/guide-spice/README.md) | 增益曲线和截止频率 | 第三方指南 |
| [选芯片并规划各模块怎么连接](guides/pcb/guide-codex-engineering-electronics-hardware-engineering/README.md) | 器件与接口方案 | 第三方指南 |
| [给嘉立创 EDA 写一个扩展](guides/pcb/guide-easyeda-api/README.md) | 可调试的扩展代码 | 第三方指南 |

### 准备打板和贴片

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [查物料清单里漏了哪些料号](guides/pcb/guide-bom/README.md) | BOM 与差异清单 | 第三方指南 |
| [送嘉立创贴片前核对元件和坐标](guides/pcb/guide-jlcpcb/README.md) | 贴片前核查表 | 第三方指南 |
| [给 PCBWay 准备制造和代采资料](guides/pcb/guide-pcbway/README.md) | 交付清单和待确认项 | 第三方指南 |

### 排查电路板故障

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [查电路板上容易产生干扰的地方](guides/pcb/guide-emc/README.md) | 整改优先级和测点 | 第三方指南 |
| [板子上电不工作，先量哪里？](guides/pcb/guide-codex-engineering-electronics-debugging/README.md) | 故障假设与测点 | 第三方指南 |
| [安排单片机任务，避免互相阻塞](guides/pcb/guide-codex-engineering-embedded-systems-engineering/README.md) | 调度和接口清单 | 第三方指南 |

## 机器人与控制

[查看本类示例](docs/robot.md) · [在线浏览](https://rcfansjohnnyliu.github.io/catalog.html#robot)

### 选电机与减速器

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [这台电机能带动我的关节吗？](.agents/skills/joint-actuator-sizing/README.md) | 逐工况电机转速、所需扭矩和最小连续余量 | 自建技能 |
| [电机动作总慢半拍，慢在哪里？](.agents/skills/actuator-log-identification/README.md) | 最佳时移、拟合系数与独立留出段误差 | 自建技能 |

### 查运动与控制异常

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [机器人走路拖脚，先查哪条腿？](.agents/skills/legged-contact-review/README.md) | 按腿和接触事件排列的时间差与匹配结果 | 自建技能 |
| [机械臂能抓住，为什么抬不起来？](.agents/skills/moveit-plan-triage/README.md) | 分阶段规划场景、工件附着情况与首个可见失败 | 自建技能 |
| [控制动作跟不上，哪一步先超时？](.agents/skills/control-loop-replay/README.md) | 控制周期时间线与首个超预算阶段 | 个人扩展 |
| [无人机从哪一刻开始偏离航线？](.agents/skills/flight-tracking-review/README.md) | 偏差放大的时间区间、相关状态与待查记录 | 个人扩展 |

### 排查通信和传感器

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [能看到设备却收不到 ROS 2 消息](.agents/skills/ros2-runtime-triage/README.md) | 发布与订阅设置对照、超时周期和未知项 | 自建技能 |
| [雷达转弯时把一面墙扫成两面](.agents/skills/lio-log-audit/README.md) | 逐帧 IMU 覆盖范围、首尾缺口与内部空窗 | 自建技能 |
| [总线数据是丢了还是堵在队列里？](.agents/skills/robot-bus-trace/README.md) | 按帧号对齐的队列深度、时延和中断位置 | 个人扩展 |
| [没碰到物体，力传感器为什么有读数？](.agents/skills/force-compensation-review/README.md) | 原始力、工具重力与补偿残差的分项核对 | 个人扩展 |
| [摄像头识别模型放到小板上跑得动吗？](guides/robot/guide-codex-engineering-computer-vision-edge-ai/README.md) | 精度和延迟对照 | 第三方指南 |

### 从仿真到实机

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [模型导入仿真后，重心或转向变了](.agents/skills/robot-model-parity/README.md) | 质量、质心、惯量和关节轴的逐项差异 | 自建技能 |
| [重置一台仿真机器人，其他机器人也跳动](.agents/skills/robot-rl-task-check/README.md) | 重置环境、未选中环境与意外状态变化清单 | 自建技能 |
| [训练分数提高，动作却越来越差](.agents/skills/robot-rl-triage/README.md) | 同一步数下的奖励与误差差值、数值异常位置 | 自建技能 |
| [仿真里走直线，上机后却偏航](.agents/skills/robot-policy-parity/README.md) | 观测、原始动作和关节目标的分层误差 | 自建技能 |
| [把连杆和关节整理成仿真模型](guides/robot/guide-text-to-cad-robot-simulation/README.md) | URDF 或 MJCF | 第三方指南 |

## 科研与论文

[查看本类示例](docs/research.md) · [在线浏览](https://rcfansjohnnyliu.github.io/catalog.html#research)

### 确定研究方向

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [把一个大方向拆成能完成的研究计划](guides/research/guide-academic-research-suite/README.md) | 研究路线与优先级 | 第三方指南 |
| [同一个现象有哪些可能的解释？](guides/research/guide-scientific-brainstorming/README.md) | 假设排序与判别实验 | 第三方指南 |
| [把模糊的想法改成可验证的方案](guides/research/guide-ccf-idea-optimizer/README.md) | 可检验的方案草图 | 第三方指南 |
| [判断一个选题值不值得继续做](guides/research/guide-ccf-idea-reviewer/README.md) | 取舍意见与主要风险 | 第三方指南 |
| [新建论文项目的目录和配置](guides/research/guide-ccf-project-scaffolder/README.md) | 项目骨架与配置 | 第三方指南 |
| [安排从选题到投稿的整个流程](guides/research/guide-ccf-pipeline-orchestrator/README.md) | 分阶段任务表 | 第三方指南 |

### 找论文与技术资料

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [用论文回答一个具体问题](guides/research/guide-scholarqa-research/README.md) | 带出处的回答 | 第三方指南 |
| [跨数据库搜论文并去掉重复条目](guides/research/guide-nature-academic-search/README.md) | 规范题录与冲突清单 | 第三方指南 |
| [把一批论文整理成文献综述](guides/research/guide-literature-review/README.md) | 筛选记录与研究矩阵 | 第三方指南 |
| [找和自己方法最接近的对照实验](guides/research/guide-ccf-literature-searcher/README.md) | 相关工作和基准矩阵 | 第三方指南 |
| [只看上次检索后新出的论文](guides/research/guide-ccf-literature-monitor/README.md) | 新论文与影响摘要 | 第三方指南 |
| [找技术白皮书和行业论文](guides/research/guide-firecrawl-research-papers/README.md) | 来源表和方法对照 | 第三方指南 |
| [同一篇论文的两份代码，结果能直接比吗？](.agents/skills/robot-reproduction-review/README.md) | 论文版本、复现代码和评测条件的可比性对照表 | 个人扩展 |
| [查一项设计有没有相似专利](guides/research/guide-codex-engineering-patent-research/README.md) | 特征对照与原文入口 | 第三方指南 |

### 做实验与数据分析

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [验证改进究竟来自哪个模块](guides/research/guide-ccf-experiment-designer/README.md) | 消融矩阵与指标表 | 第三方指南 |
| [把论文里的实验步骤落实到代码](guides/research/guide-ccf-research-engineer/README.md) | 最小改动和验证脚本 | 第三方指南 |
| [两组实验有差别，差别有多大？](guides/research/guide-statistical-analysis/README.md) | 效应量、区间与诊断 | 第三方指南 |
| [分析工程测试中的误差](guides/research/guide-codex-engineering-engineering-data-analysis/README.md) | 效应与误差图表 | 第三方指南 |
| [把实验过程和结论做成报告](guides/research/guide-openai-templates-experiment-analysis/README.md) | 实验报告 | 第三方指南 |

### 起草论文与制作图表

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [把实验结果整理成论文初稿](guides/research/guide-nature-writing/README.md) | 文章提纲与章节初稿 | 第三方指南 |
| [把方法和实验表写进计算机论文](guides/research/guide-ccf-paper-writer/README.md) | 带表格引用的初稿 | 第三方指南 |
| [把实验数据画成论文图](guides/research/guide-ccf-visual-composer/README.md) | 图表、图注与绘图代码 | 第三方指南 |
| [把一篇论文做成组会 PPT](guides/research/guide-nature-paper2ppt/README.md) | 中文幻灯片与讲稿 | 第三方指南 |
| [拆解好论文是怎么组织段落的](guides/research/guide-ccf-paper-to-exemplar/README.md) | 写作范例卡 | 第三方指南 |
| [精简英文论文里的长句](guides/research/guide-nature-polishing/README.md) | 精简稿和修改理由 | 第三方指南 |
| [让论文表述更符合实际证据](guides/research/guide-ccf-humanization/README.md) | 修改建议与保留条件 | 第三方指南 |

### 投稿、审稿与返修

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [检查摘要和表格里的数字能否对上](guides/research/guide-ccf-integrity-auditor/README.md) | 冲突位置和复算依据 | 第三方指南 |
| [投稿前模拟期刊审稿](guides/research/guide-nature-reviewer/README.md) | 主要与次要审稿意见 | 第三方指南 |
| [从计算机会议评审角度检查稿件](guides/research/guide-ccf-paper-reviewer/README.md) | 按严重程度排序的评审 | 第三方指南 |
| [提交前检查格式和匿名要求](guides/research/guide-ccf-submission-checker/README.md) | 逐条合规检查表 | 第三方指南 |
| [写论文的数据和代码获取说明](guides/research/guide-nature-data/README.md) | 可用性声明与元数据缺口 | 第三方指南 |
| [把期刊审稿意见变成逐条回复信](guides/research/guide-nature-response/README.md) | 回复信与修订索引 | 第三方指南 |
| [在会议回复字数限制内回答质疑](guides/research/guide-ccf-rebuttal-writer/README.md) | 逐点回复与修改台账 | 第三方指南 |

### 维护论文工具和共享模板

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [统一系列论文的术语和格式](guides/research/guide-nature-shared/README.md) | 一致的术语与格式 | 第三方指南 |
| [查 CCF 系列技能需要准备什么](guides/research/guide-ccf-common/README.md) | 所需输入和后续入口 | 第三方指南 |
| [给科研助手补一项新流程](guides/research/guide-ccf-skill-forger/README.md) | 修订建议与回归用例 | 第三方指南 |

## 写作与设计

[查看本类示例](docs/create.md) · [在线浏览](https://rcfansjohnnyliu.github.io/catalog.html#create)

### 写故事、做海报与插图

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [把一个悬念写成短篇和有声开场](.agents/skills/original-story-studio/README.md) | 短篇开篇、有声试读稿与线索揭晓时间对照 | 自建技能 |
| [做一张留白多的拼贴海报](guides/create/guide-gc-minimal-zine-poster-v0-3/README.md) | 海报构图和生成提示 | 第三方指南 |
| [把自己的照片改成杂志风插画](guides/create/guide-scene-distillation-zine-v1-3/README.md) | 场景插画与版面方案 | 第三方指南 |
| [生成图片或局部修改现有照片](guides/create/guide-imagegen/README.md) | 图像素材 | 第三方指南 |

### 设计网站和软件界面

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [简绘 UI · 用一句话设计轮足机器人手机地面站](.agents/skills/brief-to-ui/README.md) | 支持双摇杆、姿态切换和关节读数的手机控制原型 | 自建技能 |
| [为产品选一套字体、配色和控件样式](guides/create/guide-ui-ux-pro-max/README.md) | 界面规范与状态示例 | 第三方指南 |
| [搭建一个可预览的展示网站](guides/create/guide-sites-sites/README.md) | 站点预览 | 第三方指南 |
| [保留原内容，给已有网站换版式](guides/create/guide-sites-sites-remix/README.md) | 新站点预览 | 第三方指南 |
| [把设计稿做成能操作的网页](guides/create/guide-agent-skills-frontend-ui-engineering/README.md) | 可操作页面 | 第三方指南 |

### 音视频与桌面宠物

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [为演示做旁白和音效](guides/create/guide-audiogen-generate-audio/README.md) | 音频片段 | 第三方指南 |
| [快速找到视频中某件事发生的时间](guides/create/guide-video-tool-video-understanding/README.md) | 带时间码的记录 | 第三方指南 |
| [把角色动作排成桌面宠物图集](guides/create/guide-hatch-pet/README.md) | 动作图集与检查清单 | 第三方指南 |
| [从角色设定制作桌面宠物](guides/create/guide-work-pets-create-pet/README.md) | 宠物预览 | 第三方指南 |
| [查看和切换已有桌面宠物](guides/create/guide-work-pets-pets/README.md) | 宠物目录 | 第三方指南 |
| [只修改桌面宠物的一组动作](guides/create/guide-work-pets-update-pet/README.md) | 修订预览 | 第三方指南 |

## 文档与办公

[查看本类示例](docs/office.md) · [在线浏览](https://rcfansjohnnyliu.github.io/catalog.html#office)

### 转换和编辑文件

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [把 PDF 里的标题、正文和表格提取出来](guides/office/guide-docling/README.md) | Markdown 与结构数据 | 第三方指南 |
| [检查 PDF 分页、表格和文字是否被裁切](guides/office/guide-pdf-pdf/README.md) | PDF 与问题清单 | 第三方指南 |
| [把一份草稿排成正式 Word 文档](guides/office/guide-documents-documents/README.md) | 可编辑文稿 | 第三方指南 |
| [核对已有 Word 文件的段落和修订](guides/office/guide-docx/README.md) | 修订稿或检查结果 | 第三方指南 |
| [根据提纲制作一套汇报 PPT](guides/office/guide-presentations-presentations/README.md) | 演示文稿 | 第三方指南 |
| [把一堆数据做成能自动计算的 Excel](guides/office/guide-spreadsheets-spreadsheets/README.md) | 可编辑工作簿 | 第三方指南 |
| [在当前打开的 Excel 里核对公式](guides/office/guide-spreadsheets-excel-live-control/README.md) | 工作表检查结果 | 第三方指南 |

### 预算、销售与经营分析

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [让每月业务数据自动汇总成看板](guides/office/guide-openai-templates-analytics-dashboard/README.md) | 分析工作簿 | 第三方指南 |
| [跟踪预算还剩多少](guides/office/guide-openai-templates-financial-budget/README.md) | 预算工作簿 | 第三方指南 |
| [联动预测利润、资产和现金流](guides/office/guide-openai-templates-three-statement-forecast/README.md) | 预测工作簿 | 第三方指南 |
| [看清每笔销售机会进展到哪一步](guides/office/guide-openai-templates-sales-pipeline/README.md) | 销售工作簿 | 第三方指南 |
| [把季度业绩整理成复盘汇报](guides/office/guide-openai-templates-business-review/README.md) | 复盘演示稿 | 第三方指南 |
| [做一份市场趋势汇报](guides/office/guide-openai-templates-market-trends-report/README.md) | 趋势报告幻灯片 | 第三方指南 |
| [回顾运营问题和改进进度](guides/office/guide-openai-templates-operating-review/README.md) | 运营复盘演示稿 | 第三方指南 |
| [把数据做成能筛选的交互图表](guides/office/guide-visualize-visualize/README.md) | 交互图表 | 第三方指南 |

### 安排项目与团队协作

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [从任务看板找出谁在等谁](guides/office/guide-manage-taskboard/README.md) | 阻塞清单与变更草案 | 第三方指南 |
| [准备项目启动会](guides/office/guide-openai-templates-project-kickoff/README.md) | 启动会演示稿 | 第三方指南 |
| [做一张项目进度跟踪表](guides/office/guide-openai-templates-project-tracker/README.md) | 跟踪工作簿 | 第三方指南 |
| [按日期安排活动和交付计划](guides/office/guide-openai-templates-operating-calendar/README.md) | 日历工作簿 | 第三方指南 |
| [开会前先把团队意见对齐](guides/office/guide-openai-templates-team-alignment/README.md) | 团队沟通演示稿 | 第三方指南 |
| [把会议记录写成团队共享页面](guides/office/guide-pages-write-page/README.md) | 页面草稿 | 第三方指南 |
| [逐条处理共享文档里的评论](guides/office/guide-pages-page-comments/README.md) | 回复草稿 | 第三方指南 |
| [整理杂乱的共享资料目录](guides/office/guide-pages-organize-space/README.md) | 建议目录树 | 第三方指南 |
| [找出团队资料里过期的内容](guides/office/guide-pages-maintain-space/README.md) | 更新建议 | 第三方指南 |
| [安排共享页面的定期更新](guides/office/guide-pages-manage-schedules/README.md) | 更新计划草案 | 第三方指南 |

### 挑一份能复用的文档模板

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [把设计方案整理成评审报告](guides/office/guide-openai-templates-design-report/README.md) | 设计报告 | 第三方指南 |
| [把项目材料浓缩成评议备忘录](guides/office/guide-openai-templates-investment-committee-memo/README.md) | 评议备忘录 | 第三方指南 |
| [把事件资料整理给法律专业人士审阅](guides/office/guide-openai-templates-legal-memorandum/README.md) | 审阅用备忘录 | 第三方指南 |
| [做一份简洁的正式信笺](guides/office/guide-openai-templates-minimal-letterhead/README.md) | 正式信笺 | 第三方指南 |
| [套用深色背景演示模板](guides/office/guide-openai-templates-simple-dark-mode/README.md) | 深色幻灯片 | 第三方指南 |
| [套用浅色背景演示模板](guides/office/guide-openai-templates-simple-light-mode/README.md) | 浅色幻灯片 | 第三方指南 |
| [把几种方案写成决策备忘录](guides/office/guide-openai-templates-strategy-memorandum/README.md) | 策略备忘录 | 第三方指南 |
| [整理系统设计说明书](guides/office/guide-openai-templates-system-design/README.md) | 系统设计文档 | 第三方指南 |
| [把已有文档做成可反复填的模板](guides/office/guide-template-creator-template-creator/README.md) | 可填充模板 | 第三方指南 |

## 软件开发

[查看本类示例](docs/dev.md) · [在线浏览](https://rcfansjohnnyliu.github.io/catalog.html#dev)

### 把需求整理成开发计划

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [说不清需求，先让助手问几个关键问题](guides/dev/guide-agent-skills-interview-me/README.md) | 已确认需求清单 | 第三方指南 |
| [想做一个产品，第一版该做哪些功能？](guides/dev/guide-agent-skills-idea-refine/README.md) | 方案取舍与原型范围 | 第三方指南 |
| [动手前先列出不能碰的限制](guides/dev/guide-agent-skills-constraint-driven-development/README.md) | 约束检查表 | 第三方指南 |
| [把口头需求写成可验收的规格](guides/dev/guide-agent-skills-spec-driven-development/README.md) | 可验收规格 | 第三方指南 |
| [把一项大改动拆成小任务](guides/dev/guide-agent-skills-planning-and-task-breakdown/README.md) | 有序工作清单 | 第三方指南 |
| [先交付最小可运行版本](guides/dev/guide-agent-skills-incremental-implementation/README.md) | 可运行的阶段成果 | 第三方指南 |
| [拿不准技术选型，先找反例](guides/dev/guide-agent-skills-doubt-driven-development/README.md) | 争议点与验证方案 | 第三方指南 |
| [同时涉及结构、电路和软件，谁先做？](guides/dev/guide-codex-engineering-engineering-router/README.md) | 专业分工与检查顺序 | 第三方指南 |
| [赛规更新后，哪些项目需要重新验收？](.agents/skills/competition-rules-review/README.md) | 条款变化、影响范围与需要重新执行的验收项 | 个人扩展 |

### 读代码与改接口

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [改一个文件，会影响哪些模块？](guides/dev/guide-graphify/README.md) | 依赖路径和关键文件 | 第三方指南 |
| [第一次看一个项目，应该先读哪些文件？](guides/dev/guide-agent-skills-context-engineering/README.md) | 项目阅读顺序 | 第三方指南 |
| [给两个程序设计通信接口](guides/dev/guide-agent-skills-api-and-interface-design/README.md) | 接口契约 | 第三方指南 |
| [替换旧接口时怎样避免影响现有用户？](guides/dev/guide-agent-skills-deprecation-and-migration/README.md) | 迁移步骤与测试 | 第三方指南 |
| [记录为什么选择这一种技术方案](guides/dev/guide-agent-skills-documentation-and-adrs/README.md) | 决策文档 | 第三方指南 |
| [按官方文档实现一个功能](guides/dev/guide-agent-skills-source-driven-development/README.md) | 带来源的实现建议 | 第三方指南 |
| [把重复代码整理得更容易维护](guides/dev/guide-agent-skills-code-simplification/README.md) | 等价重构方案 | 第三方指南 |

### 复现错误、测试与代码审查

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [程序突然报错，先从哪查？](guides/dev/guide-agent-skills-debugging-and-error-recovery/README.md) | 最小复现和修复路径 | 第三方指南 |
| [让浏览器重复一串点击操作](guides/dev/guide-agent-browser/README.md) | 截图和交互记录 | 第三方指南 |
| [按钮点了没反应，问题出在哪？](guides/dev/guide-agent-skills-browser-testing-with-devtools/README.md) | 复现步骤和截图 | 第三方指南 |
| [合并代码前检查潜在问题](guides/dev/guide-agent-skills-code-review-and-quality/README.md) | 分级问题列表 | 第三方指南 |
| [只读审查改动，先别修改文件](guides/dev/guide-review-agent/README.md) | 问题位置和影响 | 第三方指南 |
| [先写一个能复现错误的测试](guides/dev/guide-agent-skills-test-driven-development/README.md) | 回归测试和实现 | 第三方指南 |
| [页面或程序太慢，先优化哪里？](guides/dev/guide-agent-skills-performance-optimization/README.md) | 优化前后指标 | 第三方指南 |
| [发布前核对权限与配置](guides/dev/guide-agent-skills-security-and-hardening/README.md) | 加固清单 | 第三方指南 |

### 部署、上线和持续维护

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [GitHub 上有一项检查一直失败](guides/dev/guide-gh-fix-ci/README.md) | 诊断摘要与最小修复方案 | 第三方指南 |
| [弄清 GitHub Actions 配置怎么写](guides/dev/guide-github-actions-docs/README.md) | 带依据的 YAML 建议 | 第三方指南 |
| [每次提交后自动测试和打包](guides/dev/guide-agent-skills-ci-cd-and-automation/README.md) | 流水线草案 | 第三方指南 |
| [整理 Git 分支与发布版本](guides/dev/guide-agent-skills-git-workflow-and-versioning/README.md) | 提交与发布计划 | 第三方指南 |
| [正式上线前还有什么没检查？](guides/dev/guide-agent-skills-shipping-and-launch/README.md) | 发布前检查表 | 第三方指南 |
| [服务偶尔出问题，应该记录什么？](guides/dev/guide-agent-skills-observability-and-instrumentation/README.md) | 监测点和告警草案 | 第三方指南 |

## 资料与 AI 工具

[查看本类示例](docs/tools.md) · [在线浏览](https://rcfansjohnnyliu.github.io/catalog.html#tools)

### 上网查资料和核对出处

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [查一个产品最近改了什么](guides/tools/guide-tavily-research/README.md) | 版本对照与来源链接 | 第三方指南 |
| [多份资料说法不一致，怎么判断？](guides/tools/guide-firecrawl-deep-research/README.md) | 结论、分歧及待查问题 | 第三方指南 |
| [查 OpenAI 功能具体怎么用](guides/tools/guide-openai-docs/README.md) | 带链接的操作说明 | 第三方指南 |

### 找技能、装插件、调整环境

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [想做一件事，先看看有没有现成技能](guides/tools/guide-find-skills/README.md) | 候选来源与安装建议 | 第三方指南 |
| [把选中的技能装到本机](guides/tools/guide-skill-installer/README.md) | 安装清单 | 第三方指南 |
| [找能连接现有服务的插件](guides/tools/guide-plugin-management-plugin-management/README.md) | 插件与权限说明 | 第三方指南 |
| [几个助手功能相似，该先用哪个？](guides/tools/guide-agent-skills-using-agent-skills/README.md) | 技能选择顺序 | 第三方指南 |
| [在终端底部显示当前工作状态](guides/tools/guide-create-statusline/README.md) | 配置预览 | 第三方指南 |
| [根据任务调整助手设置](guides/tools/guide-match-settings-to-the-task/README.md) | 设置建议 | 第三方指南 |

### 把自己的方法做成技能

| 想做什么 | 可以得到什么 | 类型 |
| --- | --- | --- |
| [把每次都要说一遍的要求保存下来](guides/tools/guide-write-a-skill/README.md) | 技能目录与试用案例 | 第三方指南 |
| [从自己的手册中提取可执行步骤](guides/tools/guide-book-to-skill/README.md) | 技能草案和来源索引 | 第三方指南 |
| [创建新技能或改进已有技能](guides/tools/guide-skill-creator/README.md) | 可验证的技能目录 | 第三方指南 |
