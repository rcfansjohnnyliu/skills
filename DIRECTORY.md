# 按需求浏览

[打开分级目录](https://rcfansjohnnyliu.github.io/catalog.html) · [安装与运行](README.md)

## 机械与 CAD

### 把照片、图纸或扫描件变成尺寸

| 任务 | 结果 | 获取 |
|---|---|---|
| [从照片估算两个孔之间的距离](https://rcfansjohnnyliu.github.io/catalog.html#image-to-cad) | 给一条已知长度的边，就能估出孔距，并知道还要补拍哪个角度。 | [个人技能](.agents/skills/image-to-cad) |
| [把扫描件还原成能修改的零件](https://rcfansjohnnyliu.github.io/catalog.html#mesh-to-cad) | 找出能重建的平面和圆柱，标明缺损区域与拟合误差。 | [个人技能](.agents/skills/mesh-to-cad) |
| [图纸和实物尺寸不一致，按哪个做？](https://rcfansjohnnyliu.github.io/catalog.html#measured-reconstruction) | 把标注尺寸、实际测量值和允许偏差分开，找出需要补测的位置。 | [个人技能](.agents/skills/measured-reconstruction) |
| [手上几版图纸，先用哪一版？](https://rcfansjohnnyliu.github.io/catalog.html#design-intake) | 按零件和版本整理资料，列出可靠尺寸与开工前要问的问题。 | [个人技能](.agents/skills/design-intake) |
| [根据电机铭牌找对安装图](https://rcfansjohnnyliu.github.io/catalog.html#autonomous-research) | 核对型号后缀，找到对应的安装孔距、定位尺寸和原厂出处。 | [个人技能](.agents/skills/autonomous-research) |

### 设计机构、支架与外壳

| 任务 | 结果 | 获取 |
|---|---|---|
| [比较丝杆和连杆，选出合适的传动方式](https://rcfansjohnnyliu.github.io/catalog.html#mechanical-design-automation) | 根据负载、行程和动作时间比较方案，列出样机要测的关键数据。 | [个人技能](.agents/skills/mechanical-design-automation) |
| [设计方便换电池的外壳](https://rcfansjohnnyliu.github.io/catalog.html#product-enclosure-design) | 比较从侧面和底部拆装的空间，检查螺丝、线束和工具是否会被挡住。 | [个人技能](.agents/skills/product-enclosure-design) |
| [提前检查零件装在一起会不会碰撞](https://rcfansjohnnyliu.github.io/catalog.html#assembly-layout) | 排好关节轴线和零件位置，筛出不同姿态下可能干涉的部位。 | [个人技能](.agents/skills/assembly-layout) |
| [换了电机，支架该改哪里？](https://rcfansjohnnyliu.github.io/catalog.html#mechanical-cad-workflow) | 保留原来的安装面和轴线，列出要改的零件以及改完必查的尺寸。 | [个人技能](.agents/skills/mechanical-cad-workflow) |
| [检查零件强度和配合间隙](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--mechanical-design) | 给出初步受力计算和公差表，列出还需复核的条件。 | [中文指南](guides/mechanical/guide-codex-engineering-mechanical-design) |

### 把尺寸做成可编辑的模型

| 任务 | 结果 | 获取 |
|---|---|---|
| [改了板宽，自动跟着移动安装孔](https://rcfansjohnnyliu.github.io/catalog.html#parametric-part-design) | 用边距控制孔位，改宽后重新算出孔坐标与零件体积。 | [个人技能](.agents/skills/parametric-part-design) |
| [在 Fusion 里做能继续修改的零件](https://rcfansjohnnyliu.github.io/catalog.html#fusion-native-build) | 生成 F3D 后重新打开，核对孔径、厚度和装配位置。 | [个人技能](.agents/skills/fusion-native-build) |
| [交付换电脑也能打开的装配体](https://rcfansjohnnyliu.github.io/catalog.html#solidworks-native-build) | 生成 SOLIDWORKS 零件和装配文件，找出丢失的引用或错位的零件。 | [个人技能](.agents/skills/solidworks-native-build) |
| [按尺寸画出三维零件和切割轮廓](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--cad) | 把外形、孔位和厚度变成三维模型及平面加工轮廓。 | [中文指南](guides/mechanical/guide-text-to-cad-cad) · [上游](https://github.com/earthtojake/text-to-cad/tree/main/skills/cad) |
| [给三维模型做产品展示图](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--render) | 从现有模型选择视角和材质，输出产品图或演示视频。 | [中文指南](guides/mechanical/guide-text-to-cad-render) · [上游](https://github.com/earthtojake/text-to-cad/tree/main/skills/render) |

### 核对改动，准备交付

| 任务 | 结果 | 获取 |
|---|---|---|
| [改了两个孔，其他孔有没有移位？](https://rcfansjohnnyliu.github.io/catalog.html#cad-geometry-validation) | 按同一基准逐孔比对，列出超差和未测的尺寸。 | [个人技能](.agents/skills/cad-geometry-validation) |
| [导出模型后，整体尺寸有没有变？](https://rcfansjohnnyliu.github.io/catalog.html#mechanical-verification) | 核对模型版本、外形、体积和装配位置，分开预测值与实测值。 | [个人技能](.agents/skills/mechanical-verification) |
| [交付前清掉旧图纸和过期模型](https://rcfansjohnnyliu.github.io/catalog.html#review-and-delivery) | 列出有效文件、待签字项目和还没做的试装检查。 | [个人技能](.agents/skills/review-and-delivery) |
| [把三维零件转成 PDF 工程图](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--engineering-drawing) | 选择看得清结构的视图，标注关键尺寸，供加工前核对。 | [中文指南](guides/mechanical/guide-text-to-cad-engineering-drawing) · [上游](https://github.com/earthtojake/text-to-cad/tree/main/skills/engineering-drawing) |
| [估算零件受力后哪里最容易变形](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--fea) | 给定材料、固定位置和载荷，查看应力和位移分布。 | [中文指南](guides/mechanical/guide-text-to-cad-fea) · [上游](https://github.com/earthtojake/text-to-cad/tree/main/skills/fea) |

### 打印、加工与材料选择

| 任务 | 结果 | 获取 |
|---|---|---|
| [估算 3D 打印耗材并准备切片](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--print3d) | 按打印机配置生成打印路径和用料估算，打印前仍需预览。 | [中文指南](guides/mechanical/guide-text-to-cad-print3d) · [上游](https://github.com/earthtojake/text-to-cad/tree/main/skills/print3d) |
| [发板件去切割前查工艺问题](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--sendcutsend) | 按 SendCutSend 要求检查轮廓、孔和折弯位置。 | [中文指南](guides/mechanical/guide-text-to-cad-sendcutsend) · [上游](https://github.com/earthtojake/text-to-cad/tree/main/skills/sendcutsend) |
| [判断样品适合哪种加工工艺](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--manufacturing-engineering) | 结合数量、材料和精度，列出试制步骤和检验点。 | [中文指南](guides/mechanical/guide-codex-engineering-manufacturing-engineering) |
| [排查材料开裂或加工后失效的原因](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--materials-process-rd) | 把可疑材料和工艺条件排成一组能逐项验证的实验。 | [中文指南](guides/mechanical/guide-codex-engineering-materials-process-rd) |

## PCB 与电子

### 选元件、查价格

| 任务 | 结果 | 获取 |
|---|---|---|
| [从几十页手册里快速查引脚和电压](https://rcfansjohnnyliu.github.io/catalog.html#datasheets) | 标出每个参数的页码、测试条件和适用型号。 | [中文指南](guides/pcb/guide-datasheets) · [上游](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/datasheets) |
| [把元件清单配成立创商城的下单编号](https://rcfansjohnnyliu.github.io/catalog.html#lcsc) | 逐项核对封装和规格，把同名但不能替换的型号标出来。 | [中文指南](guides/pcb/guide-lcsc) · [上游](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/lcsc) |
| [给一批元件询价](https://rcfansjohnnyliu.github.io/catalog.html#mouser) | 按采购数量整理 Mouser 的价格、缺货项和分档报价。 | [中文指南](guides/pcb/guide-mouser) · [上游](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/mouser) |
| [找有货且符合规格的元件](https://rcfansjohnnyliu.github.io/catalog.html#digikey) | 在 DigiKey 比较候选料号、单价和数据手册。 | [中文指南](guides/pcb/guide-digikey) · [上游](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/digikey) |
| [比较不同地区的元件库存](https://rcfansjohnnyliu.github.io/catalog.html#element14) | 对照同一料号在各地区的库存和报价，保留地区与币种。 | [中文指南](guides/pcb/guide-element14) · [上游](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/element14) |

### 画板与检查电路

| 任务 | 结果 | 获取 |
|---|---|---|
| [在嘉立创 EDA 里修改原理图和 PCB](https://rcfansjohnnyliu.github.io/catalog.html#easyeda-agent) | 按确认的要求操作工程副本，再读回连接和布局，列出设计规则问题。 | [中文指南](guides/pcb/guide-easyeda-agent) · [上游](https://github.com/zhoushoujianwork/easyeda-agent/tree/main/.agents/skills/easyeda-agent) |
| [打板前检查 KiCad 原理图和 PCB](https://rcfansjohnnyliu.github.io/catalog.html#kicad) | 把连接、封装或布局问题定位到元件编号，方便回到图上修改。 | [中文指南](guides/pcb/guide-kicad) · [上游](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/kicad) |
| [确认板上的接口能对准外壳开口](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--pcb) | 核对电路板外形、安装孔和连接器位置，标出结构冲突。 | [中文指南](guides/pcb/guide-text-to-cad-pcb) · [上游](https://github.com/earthtojake/text-to-cad/tree/main/skills/pcb) |
| [仿真电路的增益和截止频率](https://rcfansjohnnyliu.github.io/catalog.html#spice) | 把仿真曲线与手算结果放在一起，发现参数设置或单位错误。 | [中文指南](guides/pcb/guide-spice) · [上游](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/spice) |
| [选芯片并规划各模块怎么连接](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--electronics-hardware-engineering) | 根据供电、信号和接口要求整理候选器件与连接方案。 | [中文指南](guides/pcb/guide-codex-engineering-electronics-hardware-engineering) |
| [给嘉立创 EDA 写一个扩展](https://rcfansjohnnyliu.github.io/catalog.html#easyeda-api) | 查出需要调用的接口，整理可调试的示例代码和验证步骤。 | [中文指南](guides/pcb/guide-easyeda-api) · [上游](https://github.com/easyeda/easyeda-api-skill) |

### 准备打板和贴片

| 任务 | 结果 | 获取 |
|---|---|---|
| [查物料清单里漏了哪些料号](https://rcfansjohnnyliu.github.io/catalog.html#bom) | 从原理图整理用料，指出缺失型号、数量变化和重复项。 | [中文指南](guides/pcb/guide-bom) · [上游](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/bom) |
| [送嘉立创贴片前核对元件和坐标](https://rcfansjohnnyliu.github.io/catalog.html#jlcpcb) | 对照物料表与贴片位置表，标出位号、封装或方向疑点。 | [中文指南](guides/pcb/guide-jlcpcb) · [上游](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/jlcpcb) |
| [给 PCBWay 准备制造和代采资料](https://rcfansjohnnyliu.github.io/catalog.html#pcbway) | 检查发给工厂的文件是否齐全，列出需要确认的工艺选项。 | [中文指南](guides/pcb/guide-pcbway) · [上游](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/pcbway) |

### 排查电路板故障

| 任务 | 结果 | 获取 |
|---|---|---|
| [查电路板上容易产生干扰的地方](https://rcfansjohnnyliu.github.io/catalog.html#emc) | 检查回流路径和接口保护，列出优先修改的位置及测量点。 | [中文指南](guides/pcb/guide-emc) · [上游](https://github.com/aklofas/kicad-happy/tree/6b9767e19979cdef91631573753b1547efdbeab9/skills/emc) |
| [板子上电不工作，先量哪里？](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--electronics-debugging) | 按故障现象安排测点，说明每个测量结果能排除什么问题。 | [中文指南](guides/pcb/guide-codex-engineering-electronics-debugging) |
| [安排单片机任务，避免互相阻塞](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--embedded-systems-engineering) | 明确各任务的执行周期、接口和时间预算。 | [中文指南](guides/pcb/guide-codex-engineering-embedded-systems-engineering) |

## 机器人与控制

### 选电机与减速器

| 任务 | 结果 | 获取 |
|---|---|---|
| [这台电机能带动我的关节吗？](https://rcfansjohnnyliu.github.io/catalog.html#joint-actuator-sizing) | 比较不同减速比，标出扭矩余量最小的转速和可能过载的时段。 | [个人技能](.agents/skills/joint-actuator-sizing) |
| [电机动作总慢半拍，慢在哪里？](https://rcfansjohnnyliu.github.io/catalog.html#actuator-log-identification) | 用两段测试记录估算响应延迟、增益和摩擦，再检查预测误差。 | [个人技能](.agents/skills/actuator-log-identification) |

### 查运动与控制异常

| 任务 | 结果 | 获取 |
|---|---|---|
| [机器人走路拖脚，先查哪条腿？](https://rcfansjohnnyliu.github.io/catalog.html#legged-contact-review) | 逐条腿比较计划和实际触地时刻，标出提前或落后的毫秒数。 | [个人技能](.agents/skills/legged-contact-review) |
| [机械臂能抓住，为什么抬不起来？](https://rcfansjohnnyliu.github.io/catalog.html#moveit-plan-triage) | 从接近到抬升逐步检查，定位首次失败和可能的碰撞。 | [个人技能](.agents/skills/moveit-plan-triage) |
| [控制动作跟不上，哪一步先超时？](https://rcfansjohnnyliu.github.io/catalog.html#control-robotics-engineering) | 把估计、求解和执行记录排在同一时间线上，找出第一个延误点。 | [个人扩展](.agents/skills/control-loop-replay) |
| [无人机从哪一刻开始偏离航线？](https://rcfansjohnnyliu.github.io/catalog.html#uav-px4-autopilot-engineering) | 对齐计划航线与飞行记录，区分规划、模型和跟踪误差。 | [个人扩展](.agents/skills/flight-tracking-review) |

### 排查通信和传感器

| 任务 | 结果 | 获取 |
|---|---|---|
| [能看到设备却收不到 ROS 2 消息](https://rcfansjohnnyliu.github.io/catalog.html#ros2-runtime-triage) | 检查两端通信设置和回放时钟，定位不匹配或超时的位置。 | [个人技能](.agents/skills/ros2-runtime-triage) |
| [雷达转弯时把一面墙扫成两面](https://rcfansjohnnyliu.github.io/catalog.html#lio-log-audit) | 对照点云和惯性传感器的时间戳，找出数据空缺。 | [个人技能](.agents/skills/lio-log-audit) |
| [总线数据是丢了还是堵在队列里？](https://rcfansjohnnyliu.github.io/catalog.html#embedded-engineering) | 按报文编号追踪采样、接收和读取，找到首次中断的位置。 | [个人扩展](.agents/skills/robot-bus-trace) |
| [没碰到物体，力传感器为什么有读数？](https://rcfansjohnnyliu.github.io/catalog.html#sensor-instrumentation-engineering) | 分开零点误差和工具自重，检查两处是否重复扣除重力。 | [个人扩展](.agents/skills/force-compensation-review) |
| [摄像头识别模型放到小板上跑得动吗？](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--computer-vision-edge-ai) | 在同样的图像上比较识别精度和处理一帧所需的时间。 | [中文指南](guides/robot/guide-codex-engineering-computer-vision-edge-ai) |

### 从仿真到实机

| 任务 | 结果 | 获取 |
|---|---|---|
| [模型导入仿真后，重心或转向变了](https://rcfansjohnnyliu.github.io/catalog.html#robot-model-parity) | 逐个零件对比质量、重心和关节正方向，找出导出差异。 | [个人技能](.agents/skills/robot-model-parity) |
| [重置一台仿真机器人，其他机器人也跳动](https://rcfansjohnnyliu.github.io/catalog.html#robot-rl-task-check) | 比较重置前后的数据，找到被意外影响的训练环境。 | [个人技能](.agents/skills/robot-rl-task-check) |
| [训练分数提高，动作却越来越差](https://rcfansjohnnyliu.github.io/catalog.html#robot-rl-triage) | 在相同训练步数上对照分数和跟踪误差，定位异常开始的阶段。 | [个人技能](.agents/skills/robot-rl-triage) |
| [仿真里走直线，上机后却偏航](https://rcfansjohnnyliu.github.io/catalog.html#robot-policy-parity) | 逐帧比对输入和动作，找出部署程序第一次算出不同结果的位置。 | [个人技能](.agents/skills/robot-policy-parity) |
| [把连杆和关节整理成仿真模型](https://rcfansjohnnyliu.github.io/catalog.html#text-to-cad--robot-simulation) | 根据关节方向、尺寸与质量生成 URDF 或 MJCF 描述。 | [中文指南](guides/robot/guide-text-to-cad-robot-simulation) · [上游](https://github.com/earthtojake/text-to-cad/tree/main/skills/robot-simulation) |

## 科研与论文

### 确定研究方向

| 任务 | 结果 | 获取 |
|---|---|---|
| [把一个大方向拆成能完成的研究计划](https://rcfansjohnnyliu.github.io/catalog.html#academic-research-suite) | 从要回答的问题出发，排好调研、实验和写作的先后顺序。 | [中文指南](guides/research/guide-academic-research-suite) · [上游](https://github.com/Imbad0202/academic-research-skills) |
| [同一个现象有哪些可能的解释？](https://rcfansjohnnyliu.github.io/catalog.html#scientific-brainstorming) | 给出几个能用实验区分的假设，按验证成本排序。 | [中文指南](guides/research/guide-scientific-brainstorming) · [上游](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/scientific-brainstorming) |
| [把模糊的想法改成可验证的方案](https://rcfansjohnnyliu.github.io/catalog.html#ccf-idea-optimizer) | 明确比较对象、改进指标和最小可行实验。 | [中文指南](guides/research/guide-ccf-idea-optimizer) · [上游](https://github.com/mikubaka88/CCFA-Skills) |
| [判断一个选题值不值得继续做](https://rcfansjohnnyliu.github.io/catalog.html#ccf-idea-reviewer) | 检查与现有工作的差别，指出最可能卡住的地方。 | [中文指南](guides/research/guide-ccf-idea-reviewer) · [上游](https://github.com/mikubaka88/CCFA-Skills) |
| [新建论文项目的目录和配置](https://rcfansjohnnyliu.github.io/catalog.html#ccf-project-scaffolder) | 分好数据、实验记录与论文文件，方便多人维护。 | [中文指南](guides/research/guide-ccf-project-scaffolder) · [上游](https://github.com/mikubaka88/CCFA-Skills) |
| [安排从选题到投稿的整个流程](https://rcfansjohnnyliu.github.io/catalog.html#ccf-pipeline-orchestrator) | 逐阶段列出谁做什么、需要哪些材料以及何时能进入下一步。 | [中文指南](guides/research/guide-ccf-pipeline-orchestrator) · [上游](https://github.com/mikubaka88/CCFA-Skills) |

### 找论文与技术资料

| 任务 | 结果 | 获取 |
|---|---|---|
| [用论文回答一个具体问题](https://rcfansjohnnyliu.github.io/catalog.html#scholarqa-research) | 把每个结论对应到研究证据，标出证据不足或有分歧之处。 | [中文指南](guides/research/guide-scholarqa-research) |
| [跨数据库搜论文并去掉重复条目](https://rcfansjohnnyliu.github.io/catalog.html#nature-academic-search) | 合并同一篇论文的不同记录，整理可引用的作者、年份与出处。 | [中文指南](guides/research/guide-nature-academic-search) · [上游](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-academic-search) |
| [把一批论文整理成文献综述](https://rcfansjohnnyliu.github.io/catalog.html#literature-review) | 记录为何选入每篇论文，用表格比较方法、数据和结论。 | [中文指南](guides/research/guide-literature-review) · [上游](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/literature-review) |
| [找和自己方法最接近的对照实验](https://rcfansjohnnyliu.github.io/catalog.html#ccf-literature-searcher) | 列出相关论文用过的数据集、指标和对比方法。 | [中文指南](guides/research/guide-ccf-literature-searcher) · [上游](https://github.com/mikubaka88/CCFA-Skills) |
| [只看上次检索后新出的论文](https://rcfansjohnnyliu.github.io/catalog.html#ccf-literature-monitor) | 整理新增文献，并解释哪些结果可能影响当前选题。 | [中文指南](guides/research/guide-ccf-literature-monitor) · [上游](https://github.com/mikubaka88/CCFA-Skills) |
| [找技术白皮书和行业论文](https://rcfansjohnnyliu.github.io/catalog.html#firecrawl-research-papers) | 汇总来源，比较各报告描述的技术路线。 | [中文指南](guides/research/guide-firecrawl-research-papers) · [上游](https://github.com/firecrawl/firecrawl-workflows/tree/main/skills/firecrawl-research-papers) |
| [同一篇论文的两份代码，结果能直接比吗？](https://rcfansjohnnyliu.github.io/catalog.html#scientific-literature-research) | 对照代码版本、机器人结构和测试场景，指出会影响复现的差别。 | [个人扩展](.agents/skills/robot-reproduction-review) |
| [查一项设计有没有相似专利](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--patent-research) | 对照关键结构和原文位置，列出需要继续核查的特征。 | [中文指南](guides/research/guide-codex-engineering-patent-research) |

### 做实验与数据分析

| 任务 | 结果 | 获取 |
|---|---|---|
| [验证改进究竟来自哪个模块](https://rcfansjohnnyliu.github.io/catalog.html#ccf-experiment-designer) | 设计逐项移除模块的对照组，明确每组该测的指标。 | [中文指南](guides/research/guide-ccf-experiment-designer) · [上游](https://github.com/mikubaka88/CCFA-Skills) |
| [把论文里的实验步骤落实到代码](https://rcfansjohnnyliu.github.io/catalog.html#ccf-research-engineer) | 给出最小实现改动和验证脚本，说明如何复现一次实验。 | [中文指南](guides/research/guide-ccf-research-engineer) · [上游](https://github.com/mikubaka88/CCFA-Skills) |
| [两组实验有差别，差别有多大？](https://rcfansjohnnyliu.github.io/catalog.html#statistical-analysis) | 根据数据选择检验方法，报告差异大小和不确定范围。 | [中文指南](guides/research/guide-statistical-analysis) · [上游](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/statistical-analysis) |
| [分析工程测试中的误差](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--engineering-data-analysis) | 画出条件变化和测量结果的关系，指出异常值和可能的影响因素。 | [中文指南](guides/research/guide-codex-engineering-engineering-data-analysis) |
| [把实验过程和结论做成报告](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-experiment-analysis) | 按实验条件、观察、结果和局限组织成可交付文档。 | [中文指南](guides/research/guide-openai-templates-experiment-analysis) |

### 起草论文与制作图表

| 任务 | 结果 | 获取 |
|---|---|---|
| [把实验结果整理成论文初稿](https://rcfansjohnnyliu.github.io/catalog.html#nature-writing) | 按证据安排文章结构，写出各章要点并标记缺少的支持材料。 | [中文指南](guides/research/guide-nature-writing) · [上游](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-writing) |
| [把方法和实验表写进计算机论文](https://rcfansjohnnyliu.github.io/catalog.html#ccf-paper-writer) | 把正文里的结论和对应的表格、引用连接起来。 | [中文指南](guides/research/guide-ccf-paper-writer) · [上游](https://github.com/mikubaka88/CCFA-Skills) |
| [把实验数据画成论文图](https://rcfansjohnnyliu.github.io/catalog.html#ccf-visual-composer) | 选择图形并生成绘图代码、图注或方法示意图。 | [中文指南](guides/research/guide-ccf-visual-composer) · [上游](https://github.com/mikubaka88/CCFA-Skills) |
| [把一篇论文做成组会 PPT](https://rcfansjohnnyliu.github.io/catalog.html#nature-paper2ppt) | 按研究问题、方法和结果组织中文幻灯片，配上逐页讲稿。 | [中文指南](guides/research/guide-nature-paper2ppt) · [上游](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-paper2ppt) |
| [拆解好论文是怎么组织段落的](https://rcfansjohnnyliu.github.io/catalog.html#ccf-paper-to-exemplar) | 整理段落功能、证据位置和写作顺序，供自己的文章参考。 | [中文指南](guides/research/guide-ccf-paper-to-exemplar) · [上游](https://github.com/mikubaka88/CCFA-Skills) |
| [精简英文论文里的长句](https://rcfansjohnnyliu.github.io/catalog.html#nature-polishing) | 逐处给出更清晰的写法，同时解释为什么这样修改。 | [中文指南](guides/research/guide-nature-polishing) · [上游](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-polishing) |
| [让论文表述更符合实际证据](https://rcfansjohnnyliu.github.io/catalog.html#ccf-humanization) | 找出空泛或过度肯定的句子，给出保留条件的改写。 | [中文指南](guides/research/guide-ccf-humanization) · [上游](https://github.com/mikubaka88/CCFA-Skills) |

### 投稿、审稿与返修

| 任务 | 结果 | 获取 |
|---|---|---|
| [检查摘要和表格里的数字能否对上](https://rcfansjohnnyliu.github.io/catalog.html#ccf-integrity-auditor) | 指出数字矛盾、引文缺口和需要重新计算的项目。 | [中文指南](guides/research/guide-ccf-integrity-auditor) · [上游](https://github.com/mikubaka88/CCFA-Skills) |
| [投稿前模拟期刊审稿](https://rcfansjohnnyliu.github.io/catalog.html#nature-reviewer) | 按主要与次要问题列出证据薄弱和表述不清的地方。 | [中文指南](guides/research/guide-nature-reviewer) · [上游](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-reviewer) |
| [从计算机会议评审角度检查稿件](https://rcfansjohnnyliu.github.io/catalog.html#ccf-paper-reviewer) | 判断实验、公平对比和论证中的问题，按影响排序。 | [中文指南](guides/research/guide-ccf-paper-reviewer) · [上游](https://github.com/mikubaka88/CCFA-Skills) |
| [提交前检查格式和匿名要求](https://rcfansjohnnyliu.github.io/catalog.html#ccf-submission-checker) | 对照投稿要求逐项核查，列出遗漏文件和待改项。 | [中文指南](guides/research/guide-ccf-submission-checker) · [上游](https://github.com/mikubaka88/CCFA-Skills) |
| [写论文的数据和代码获取说明](https://rcfansjohnnyliu.github.io/catalog.html#nature-data) | 梳理数据地址、访问条件和还没填齐的信息。 | [中文指南](guides/research/guide-nature-data) · [上游](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-data) |
| [把期刊审稿意见变成逐条回复信](https://rcfansjohnnyliu.github.io/catalog.html#nature-response) | 把每条回复指向修改后的段落和证据。 | [中文指南](guides/research/guide-nature-response) · [上游](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-response) |
| [在会议回复字数限制内回答质疑](https://rcfansjohnnyliu.github.io/catalog.html#ccf-rebuttal-writer) | 优先处理最影响判断的问题，整理回复和修改记录。 | [中文指南](guides/research/guide-ccf-rebuttal-writer) · [上游](https://github.com/mikubaka88/CCFA-Skills) |

### 维护论文工具和共享模板

| 任务 | 结果 | 获取 |
|---|---|---|
| [统一系列论文的术语和格式](https://rcfansjohnnyliu.github.io/catalog.html#nature-shared) | 提供 Nature 系列技能共用的参考文件，配合写作技能使用。 | [中文指南](guides/research/guide-nature-shared) · [上游](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-shared) |
| [查 CCF 系列技能需要准备什么](https://rcfansjohnnyliu.github.io/catalog.html#ccf-common) | 说明共用材料、文件放置位置和下一步该调用的工具。 | [中文指南](guides/research/guide-ccf-common) · [上游](https://github.com/mikubaka88/CCFA-Skills) |
| [给科研助手补一项新流程](https://rcfansjohnnyliu.github.io/catalog.html#ccf-skill-forger) | 整理现有规则、改动建议和验证改动的测试案例。 | [中文指南](guides/research/guide-ccf-skill-forger) · [上游](https://github.com/mikubaka88/CCFA-Skills) |

## 写作与设计

### 写故事、做海报与插图

| 任务 | 结果 | 获取 |
|---|---|---|
| [把一个悬念写成短篇和有声开场](https://rcfansjohnnyliu.github.io/catalog.html#original-story-studio) | 给同一故事写两个版本，比较阅读和朗读时在哪一刻揭开线索。 | [个人技能](.agents/skills/original-story-studio) |
| [做一张留白多的拼贴海报](https://rcfansjohnnyliu.github.io/catalog.html#gc-minimal-zine-poster-v0-3) | 给出主图位置、配色和生成提示，适合做封面。 | [中文指南](guides/create/guide-gc-minimal-zine-poster-v0-3) · [上游](https://github.com/LiamGvchi/gc-minimal-zine-poster) |
| [把自己的照片改成杂志风插画](https://rcfansjohnnyliu.github.io/catalog.html#scene-distillation-zine-v1-3) | 提炼人物动作和场景轮廓，设计插画构图与文字位置。 | [中文指南](guides/create/guide-scene-distillation-zine-v1-3) · [上游](https://github.com/Zeejay0/gathered-scenes-zine-skill/tree/main/skills/scene-distillation-zine-v1-3) |
| [生成图片或局部修改现有照片](https://rcfansjohnnyliu.github.io/catalog.html#imagegen) | 按描述创建图片，或对上传素材调整背景、颜色和细节。 | [中文指南](guides/create/guide-imagegen) |

### 设计网站和软件界面

| 任务 | 结果 | 获取 |
|---|---|---|
| [为产品选一套字体、配色和控件样式](https://rcfansjohnnyliu.github.io/catalog.html#ui-ux-pro-max) | 把页面布局、颜色和交互状态整理成可复用的界面规范。 | [中文指南](guides/create/guide-ui-ux-pro-max) · [上游](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/main/.claude/skills/ui-ux-pro-max) |
| [搭建一个可预览的展示网站](https://rcfansjohnnyliu.github.io/catalog.html#sites--sites) | 把项目简介、图片和链接组织成可浏览的站点。 | [中文指南](guides/create/guide-sites-sites) |
| [保留原内容，给已有网站换版式](https://rcfansjohnnyliu.github.io/catalog.html#sites--sites-remix) | 根据原站点制作新版预览，方便比较后再决定是否采用。 | [中文指南](guides/create/guide-sites-sites-remix) |
| [把设计稿做成能操作的网页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--frontend-ui-engineering) | 实现各屏幕尺寸下的页面和按钮状态，检查键盘与手机操作。 | [中文指南](guides/create/guide-agent-skills-frontend-ui-engineering) |

### 音视频与桌面宠物

| 任务 | 结果 | 获取 |
|---|---|---|
| [为演示做旁白和音效](https://rcfansjohnnyliu.github.io/catalog.html#audiogen--generate-audio) | 根据文案、时长与声音要求生成可试听的音频片段。 | [中文指南](guides/create/guide-audiogen-generate-audio) |
| [快速找到视频中某件事发生的时间](https://rcfansjohnnyliu.github.io/catalog.html#video-tool--video-understanding) | 按时间码整理关键画面与事件，方便回放核查。 | [中文指南](guides/create/guide-video-tool-video-understanding) |
| [把角色动作排成桌面宠物图集](https://rcfansjohnnyliu.github.io/catalog.html#hatch-pet) | 安排每帧的位置和顺序，检查透明边缘和动作衔接。 | [中文指南](guides/create/guide-hatch-pet) |
| [从角色设定制作桌面宠物](https://rcfansjohnnyliu.github.io/catalog.html#work-pets--create-pet) | 根据外形和动作要求生成宠物预览。 | [中文指南](guides/create/guide-work-pets-create-pet) |
| [查看和切换已有桌面宠物](https://rcfansjohnnyliu.github.io/catalog.html#work-pets--pets) | 列出当前能用的角色，按需要选择显示的宠物。 | [中文指南](guides/create/guide-work-pets-pets) |
| [只修改桌面宠物的一组动作](https://rcfansjohnnyliu.github.io/catalog.html#work-pets--update-pet) | 保持角色外形，预览改过的动作和原效果。 | [中文指南](guides/create/guide-work-pets-update-pet) |

## 文档与办公

### 转换和编辑文件

| 任务 | 结果 | 获取 |
|---|---|---|
| [把 PDF 里的标题、正文和表格提取出来](https://rcfansjohnnyliu.github.io/catalog.html#docling) | 保留章节层次，转成能继续处理的 Markdown 或结构化数据。 | [中文指南](guides/office/guide-docling) · [上游](https://github.com/docling-project/docling/tree/main/docling/.agents/skills/docling) |
| [检查 PDF 分页、表格和文字是否被裁切](https://rcfansjohnnyliu.github.io/catalog.html#pdf--pdf) | 逐页定位排版问题，并输出可查看的 PDF。 | [中文指南](guides/office/guide-pdf-pdf) |
| [把一份草稿排成正式 Word 文档](https://rcfansjohnnyliu.github.io/catalog.html#documents--documents) | 统一标题、正文和表格样式，保留可编辑版本。 | [中文指南](guides/office/guide-documents-documents) |
| [核对已有 Word 文件的段落和修订](https://rcfansjohnnyliu.github.io/catalog.html#docx) | 基于现有文件检查结构、整理修改内容，需对应授权工具。 | [中文指南](guides/office/guide-docx) · [上游](https://github.com/anthropics/skills/tree/main/skills/docx) |
| [根据提纲制作一套汇报 PPT](https://rcfansjohnnyliu.github.io/catalog.html#presentations--presentations) | 把核心结论拆成逐页标题、图表与讲解内容。 | [中文指南](guides/office/guide-presentations-presentations) |
| [把一堆数据做成能自动计算的 Excel](https://rcfansjohnnyliu.github.io/catalog.html#spreadsheets--spreadsheets) | 整理输入列、公式和汇总表，交付可编辑工作簿。 | [中文指南](guides/office/guide-spreadsheets-spreadsheets) |
| [在当前打开的 Excel 里核对公式](https://rcfansjohnnyliu.github.io/catalog.html#spreadsheets--excel-live-control) | 读取工作表并定位异常引用，按确认范围修改。 | [中文指南](guides/office/guide-spreadsheets-excel-live-control) |

### 预算、销售与经营分析

| 任务 | 结果 | 获取 |
|---|---|---|
| [让每月业务数据自动汇总成看板](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-analytics-dashboard) | 把关键指标、趋势与筛选放进同一工作簿。 | [中文指南](guides/office/guide-openai-templates-analytics-dashboard) |
| [跟踪预算还剩多少](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-financial-budget) | 对比预算和实际支出，计算余额与超支项。 | [中文指南](guides/office/guide-openai-templates-financial-budget) |
| [联动预测利润、资产和现金流](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-three-statement-forecast) | 把假设与三张财务报表关联起来，方便检查情景变化。 | [中文指南](guides/office/guide-openai-templates-three-statement-forecast) |
| [看清每笔销售机会进展到哪一步](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-sales-pipeline) | 按阶段、金额和跟进时间整理销售清单。 | [中文指南](guides/office/guide-openai-templates-sales-pipeline) |
| [把季度业绩整理成复盘汇报](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-business-review) | 突出目标差距、主要原因和下一步动作。 | [中文指南](guides/office/guide-openai-templates-business-review) |
| [做一份市场趋势汇报](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-market-trends-report) | 把来源、变化和潜在影响排成演示稿。 | [中文指南](guides/office/guide-openai-templates-market-trends-report) |
| [回顾运营问题和改进进度](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-operating-review) | 展示指标变化、未完成事项和需要协调的决定。 | [中文指南](guides/office/guide-openai-templates-operating-review) |
| [把数据做成能筛选的交互图表](https://rcfansjohnnyliu.github.io/catalog.html#visualize--visualize) | 切换条件查看指标变化，比较不同情况。 | [中文指南](guides/office/guide-visualize-visualize) |

### 安排项目与团队协作

| 任务 | 结果 | 获取 |
|---|---|---|
| [从任务看板找出谁在等谁](https://rcfansjohnnyliu.github.io/catalog.html#manage-taskboard) | 标出被阻塞的任务、依赖关系与建议调整项。 | [中文指南](guides/office/guide-manage-taskboard) |
| [准备项目启动会](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-project-kickoff) | 明确目标、范围、里程碑和每个人的职责。 | [中文指南](guides/office/guide-openai-templates-project-kickoff) |
| [做一张项目进度跟踪表](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-project-tracker) | 把负责人、期限和完成状态放进可更新的工作簿。 | [中文指南](guides/office/guide-openai-templates-project-tracker) |
| [按日期安排活动和交付计划](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-operating-calendar) | 把工作项目、负责人和关键日期排成日历。 | [中文指南](guides/office/guide-openai-templates-operating-calendar) |
| [开会前先把团队意见对齐](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-team-alignment) | 汇总已经确认的事项和仍需决定的分歧。 | [中文指南](guides/office/guide-openai-templates-team-alignment) |
| [把会议记录写成团队共享页面](https://rcfansjohnnyliu.github.io/catalog.html#pages--write-page) | 整理结论、待办和对应负责人。 | [中文指南](guides/office/guide-pages-write-page) |
| [逐条处理共享文档里的评论](https://rcfansjohnnyliu.github.io/catalog.html#pages--page-comments) | 把待答问题和修改建议分开，拟好逐条回复。 | [中文指南](guides/office/guide-pages-page-comments) |
| [整理杂乱的共享资料目录](https://rcfansjohnnyliu.github.io/catalog.html#pages--organize-space) | 提出目录结构，列出每份资料的建议位置。 | [中文指南](guides/office/guide-pages-organize-space) |
| [找出团队资料里过期的内容](https://rcfansjohnnyliu.github.io/catalog.html#pages--maintain-space) | 按影响列出需要更新的页面和修改建议。 | [中文指南](guides/office/guide-pages-maintain-space) |
| [安排共享页面的定期更新](https://rcfansjohnnyliu.github.io/catalog.html#pages--manage-schedules) | 明确更新频率、要查的来源和预期内容。 | [中文指南](guides/office/guide-pages-manage-schedules) |

### 挑一份能复用的文档模板

| 任务 | 结果 | 获取 |
|---|---|---|
| [把设计方案整理成评审报告](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-design-report) | 按目标、约束和方案取舍排版，列出待确认事项。 | [中文指南](guides/office/guide-openai-templates-design-report) |
| [把项目材料浓缩成评议备忘录](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-investment-committee-memo) | 整理依据、关键假设和仍需核实的风险。 | [中文指南](guides/office/guide-openai-templates-investment-committee-memo) |
| [把事件资料整理给法律专业人士审阅](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-legal-memorandum) | 汇总事实、争议点和待确认问题，生成备忘录草稿。 | [中文指南](guides/office/guide-openai-templates-legal-memorandum) |
| [做一份简洁的正式信笺](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-minimal-letterhead) | 将署名、抬头和正文排成可重复使用的版式。 | [中文指南](guides/office/guide-openai-templates-minimal-letterhead) |
| [套用深色背景演示模板](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-simple-dark-mode) | 把已有内容排成适合暗场展示的幻灯片。 | [中文指南](guides/office/guide-openai-templates-simple-dark-mode) |
| [套用浅色背景演示模板](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-simple-light-mode) | 把已有内容排成便于阅读和打印的浅色幻灯片。 | [中文指南](guides/office/guide-openai-templates-simple-light-mode) |
| [把几种方案写成决策备忘录](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-strategy-memorandum) | 比较选项、证据与代价，写明建议和待确认项。 | [中文指南](guides/office/guide-openai-templates-strategy-memorandum) |
| [整理系统设计说明书](https://rcfansjohnnyliu.github.io/catalog.html#openai-templates--artifact-template-system-design) | 将模块、接口和限制条件写成可供评审的文档。 | [中文指南](guides/office/guide-openai-templates-system-design) |
| [把已有文档做成可反复填的模板](https://rcfansjohnnyliu.github.io/catalog.html#template-creator--template-creator) | 保留结构和格式，把每次变化的部分设为填写项。 | [中文指南](guides/office/guide-template-creator-template-creator) |

## 软件开发

### 把需求整理成开发计划

| 任务 | 结果 | 获取 |
|---|---|---|
| [说不清需求，先让助手问几个关键问题](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--interview-me) | 整理已经确认的目标和仍待回答的问题。 | [中文指南](guides/dev/guide-agent-skills-interview-me) |
| [想做一个产品，第一版该做哪些功能？](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--idea-refine) | 比较可选路线，划定第一版要验证的范围。 | [中文指南](guides/dev/guide-agent-skills-idea-refine) |
| [动手前先列出不能碰的限制](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--constraint-driven-development) | 整理兼容性、期限和资源约束，逐条给出检查方法。 | [中文指南](guides/dev/guide-agent-skills-constraint-driven-development) |
| [把口头需求写成可验收的规格](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--spec-driven-development) | 给出输入、输出、异常情况和可测试的验收条件。 | [中文指南](guides/dev/guide-agent-skills-spec-driven-development) |
| [把一项大改动拆成小任务](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--planning-and-task-breakdown) | 列出每步依赖、完成标准和建议顺序。 | [中文指南](guides/dev/guide-agent-skills-planning-and-task-breakdown) |
| [先交付最小可运行版本](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--incremental-implementation) | 把每阶段做成能演示、能测试的增量。 | [中文指南](guides/dev/guide-agent-skills-incremental-implementation) |
| [拿不准技术选型，先找反例](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--doubt-driven-development) | 对关键假设提出质疑，设计成本较低的验证办法。 | [中文指南](guides/dev/guide-agent-skills-doubt-driven-development) |
| [同时涉及结构、电路和软件，谁先做？](https://rcfansjohnnyliu.github.io/catalog.html#codex-engineering--engineering-router) | 划分专业任务，列出各环节需要互相提供的数据。 | [中文指南](guides/dev/guide-codex-engineering-engineering-router) |
| [赛规更新后，哪些项目需要重新验收？](https://rcfansjohnnyliu.github.io/catalog.html#systems-engineering-vv) | 对照新旧条款和补充公告，整理尺寸、姿态和检查项变化。 | [个人扩展](.agents/skills/competition-rules-review) |

### 读代码与改接口

| 任务 | 结果 | 获取 |
|---|---|---|
| [改一个文件，会影响哪些模块？](https://rcfansjohnnyliu.github.io/catalog.html#graphify) | 画出代码依赖关系，找到从入口到关键调用的路径。 | [中文指南](guides/dev/guide-graphify) · [上游](https://github.com/Graphify-Labs/graphify/tree/v8/skills/graphify) |
| [第一次看一个项目，应该先读哪些文件？](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--context-engineering) | 根据当前任务列出入口、关键模块和推荐阅读顺序。 | [中文指南](guides/dev/guide-agent-skills-context-engineering) |
| [给两个程序设计通信接口](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--api-and-interface-design) | 明确参数、响应格式和出错时如何处理。 | [中文指南](guides/dev/guide-agent-skills-api-and-interface-design) |
| [替换旧接口时怎样避免影响现有用户？](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--deprecation-and-migration) | 按调用者安排兼容期、迁移顺序和回归测试。 | [中文指南](guides/dev/guide-agent-skills-deprecation-and-migration) |
| [记录为什么选择这一种技术方案](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--documentation-and-adrs) | 保存选项、决定和后续影响，便于以后追溯。 | [中文指南](guides/dev/guide-agent-skills-documentation-and-adrs) |
| [按官方文档实现一个功能](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--source-driven-development) | 把每项实现选择对应到文档依据和需要验证的行为。 | [中文指南](guides/dev/guide-agent-skills-source-driven-development) |
| [把重复代码整理得更容易维护](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--code-simplification) | 指出能合并的逻辑和需要保持不变的行为。 | [中文指南](guides/dev/guide-agent-skills-code-simplification) |

### 复现错误、测试与代码审查

| 任务 | 结果 | 获取 |
|---|---|---|
| [程序突然报错，先从哪查？](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--debugging-and-error-recovery) | 缩小到最小复现步骤，列出原因、修复建议和恢复办法。 | [中文指南](guides/dev/guide-agent-skills-debugging-and-error-recovery) |
| [让浏览器重复一串点击操作](https://rcfansjohnnyliu.github.io/catalog.html#agent-browser) | 按步骤操作页面，保留截图和交互记录。 | [中文指南](guides/dev/guide-agent-browser) · [上游](https://github.com/vercel-labs/agent-browser/tree/main/skills/agent-browser) |
| [按钮点了没反应，问题出在哪？](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--browser-testing-with-devtools) | 结合页面、控制台和网络请求整理可复现的错误证据。 | [中文指南](guides/dev/guide-agent-skills-browser-testing-with-devtools) |
| [合并代码前检查潜在问题](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--code-review-and-quality) | 按严重程度指出可能出错的位置和需要补的测试。 | [中文指南](guides/dev/guide-agent-skills-code-review-and-quality) |
| [只读审查改动，先别修改文件](https://rcfansjohnnyliu.github.io/catalog.html#review-agent) | 标出问题所在的文件、位置和潜在影响。 | [中文指南](guides/dev/guide-review-agent) |
| [先写一个能复现错误的测试](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--test-driven-development) | 用失败用例确认问题，再通过同一测试验证修复。 | [中文指南](guides/dev/guide-agent-skills-test-driven-development) |
| [页面或程序太慢，先优化哪里？](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--performance-optimization) | 定位最耗时的步骤，对比改动前后的性能。 | [中文指南](guides/dev/guide-agent-skills-performance-optimization) |
| [发布前核对权限与配置](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--security-and-hardening) | 检查访问控制和敏感配置，列出优先加固的地方。 | [中文指南](guides/dev/guide-agent-skills-security-and-hardening) |

### 部署、上线和持续维护

| 任务 | 结果 | 获取 |
|---|---|---|
| [GitHub 上有一项检查一直失败](https://rcfansjohnnyliu.github.io/catalog.html#gh-fix-ci) | 从失败日志定位第一处报错，建议最小修复和重跑方法。 | [中文指南](guides/dev/guide-gh-fix-ci) · [上游](https://github.com/openai/skills/tree/main/skills/.curated/gh-fix-ci) |
| [弄清 GitHub Actions 配置怎么写](https://rcfansjohnnyliu.github.io/catalog.html#github-actions-docs) | 核对工作流语法和权限，给出带文档依据的配置建议。 | [中文指南](guides/dev/guide-github-actions-docs) |
| [每次提交后自动测试和打包](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--ci-cd-and-automation) | 规划触发条件、检查步骤和构建产物。 | [中文指南](guides/dev/guide-agent-skills-ci-cd-and-automation) |
| [整理 Git 分支与发布版本](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--git-workflow-and-versioning) | 安排提交、合并和打标签的顺序，保留回退路径。 | [中文指南](guides/dev/guide-agent-skills-git-workflow-and-versioning) |
| [正式上线前还有什么没检查？](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--shipping-and-launch) | 逐项确认发布条件、回滚准备和上线后的观察点。 | [中文指南](guides/dev/guide-agent-skills-shipping-and-launch) |
| [服务偶尔出问题，应该记录什么？](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--observability-and-instrumentation) | 列出关键日志、监测指标和告警触发条件。 | [中文指南](guides/dev/guide-agent-skills-observability-and-instrumentation) |

## 资料与 AI 工具

### 上网查资料和核对出处

| 任务 | 结果 | 获取 |
|---|---|---|
| [查一个产品最近改了什么](https://rcfansjohnnyliu.github.io/catalog.html#tavily-research) | 比较不同版本的说明，给关键变化附上来源。 | [中文指南](guides/tools/guide-tavily-research) · [上游](https://github.com/tavily-ai/skills/tree/main/skills/tasks/tavily-research) |
| [多份资料说法不一致，怎么判断？](https://rcfansjohnnyliu.github.io/catalog.html#firecrawl-deep-research) | 把一致结论、矛盾点和待核实问题分开列出。 | [中文指南](guides/tools/guide-firecrawl-deep-research) · [上游](https://github.com/firecrawl/firecrawl-workflows/tree/main/skills/firecrawl-deep-research) |
| [查 OpenAI 功能具体怎么用](https://rcfansjohnnyliu.github.io/catalog.html#openai-docs) | 根据官方说明整理操作步骤和需要注意的限制。 | [中文指南](guides/tools/guide-openai-docs) |

### 找技能、装插件、调整环境

| 任务 | 结果 | 获取 |
|---|---|---|
| [想做一件事，先看看有没有现成技能](https://rcfansjohnnyliu.github.io/catalog.html#find-skills) | 按用途找候选技能，说明来源和使用前提。 | [中文指南](guides/tools/guide-find-skills) · [上游](https://github.com/vercel-labs/skills/tree/main/skills/find-skills) |
| [把选中的技能装到本机](https://rcfansjohnnyliu.github.io/catalog.html#skill-installer) | 核对技能来源、目标目录和安装结果。 | [中文指南](guides/tools/guide-skill-installer) |
| [找能连接现有服务的插件](https://rcfansjohnnyliu.github.io/catalog.html#plugin-management--plugin-management) | 列出匹配的插件、所需权限和连接步骤。 | [中文指南](guides/tools/guide-plugin-management-plugin-management) |
| [几个助手功能相似，该先用哪个？](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--using-agent-skills) | 按手头材料与目标选择工具，列出合理的使用顺序。 | [中文指南](guides/tools/guide-agent-skills-using-agent-skills) |
| [在终端底部显示当前工作状态](https://rcfansjohnnyliu.github.io/catalog.html#create-statusline) | 选择要展示的信息，给出状态栏配置和预览。 | [中文指南](guides/tools/guide-create-statusline) |
| [根据任务调整助手设置](https://rcfansjohnnyliu.github.io/catalog.html#match-settings-to-the-task) | 按复杂度和工具需求给出本次任务的配置建议。 | [中文指南](guides/tools/guide-match-settings-to-the-task) |

### 把自己的方法做成技能

| 任务 | 结果 | 获取 |
|---|---|---|
| [把每次都要说一遍的要求保存下来](https://rcfansjohnnyliu.github.io/catalog.html#write-a-skill) | 整理触发条件、工作步骤和示例，生成可再用的技能目录。 | [中文指南](guides/tools/guide-write-a-skill) |
| [从自己的手册中提取可执行步骤](https://rcfansjohnnyliu.github.io/catalog.html#book-to-skill) | 把流程整理成技能草案，每一步都能回到原文。 | [中文指南](guides/tools/guide-book-to-skill) · [上游](https://github.com/virgiliojr94/book-to-skill) |
| [创建新技能或改进已有技能](https://rcfansjohnnyliu.github.io/catalog.html#skill-creator) | 梳理什么时候用、怎么执行和如何验证，检查目录结构。 | [中文指南](guides/tools/guide-skill-creator) |
