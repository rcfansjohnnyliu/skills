# 运行与验收路径

从当前项目解析源文件与输出目录。优先读取项目运行说明、已安装的配套技能和可用命令的帮助。当前工作站的共享环境可由用户级 `design-intake` 附带的 `references/local-cad-runtime.md` 定位，M2 源码工程的 `README_M2.md` 有依赖和宿主入口。迁移到不同工作站时用对应安装位置及版本。以下命令中的路径、任务 ID 和宿主均由当前任务决定。

## 常规 MDS 和离线几何

当特征可由现有 MDS 表达时，用 Windows 已安装的 `cad-agent`，或者在已配置的 Python 环境里以 `python -B -m cad_engineering_agent` 执行相同命令。

```powershell
cad-agent validate MODEL.json
cad-agent --workspace RUN_DIR start --mds MODEL.json --target geometry
cad-agent --workspace RUN_DIR status RUN_ID
cad-agent --workspace RUN_DIR verify RUN_ID
```

离线例用 `geometry`，原生请求显式选 `fusion`、`solidworks` 或 `both`。用单位明确的矩形板或圆柱等受支持文本时可走 `start --prompt`。从图纸、实物或网格逆向恢复 MDS 时用 `--intent reverse`，保留真实证据状态。通过 G2 后按宿主技能执行当前尝试，收集回执并按模式走完 G3。涉及人工审批时使用当前任务的待审指纹和用户明确的决定。

- Fusion 采用签发的 `job.json` 走桌面脚本，然后执行 `collect RUN_ID fusion`。
- SOLIDWORKS 通过 `run-solidworks RUN_ID` 跑 STA worker；模板和引用按项目约定配置。
- 用 `verify RUN_ID --require-native` 检查已交付的原生工件。双目标另用 `compare-cad RUN_ID --report COMPARISON.json` 记录同一冻结 MDS 的两端测量。离线任务的成功范围是设计数据和几何计算。

验证失败时读取当前任务状态和宿主日志，保留可用产物。数据或设计变化使用新的任务修订。现有尝试失败且适合重试时确认原操作已停止，使用运行器的新尝试机制。

## 可动样机任务单

常规入口支持可选的 `start --prototype-brief FILE`。先把[建模任务单](../assets/project-brief.md)或项目现有文档填成 UTF-8 文本，再随 `--mds` 或受支持的 `--prompt` 提交。只将能由 MDS 表达的部分交给 CLI。示例在当前项目的独立任务目录执行。

```powershell
python -B -m cad_engineering_agent --workspace RUN_DIR start --mds MODEL.json --prototype-brief BRIEF.md --target geometry
```

用 `status` 对照冻结的任务单与输入。`verify` 只验证该任务的几何和所选 CAD 交付，实物试验另记。工况或验收要求改变时新建任务。原生项目和 M2 混合队列直接在各自记录中关联任务单。

## M2 证据和混合原生任务

在含 M2 依赖的环境中，用 `python -B -m cad_engineering_agent.v03.m2`。按实际输入选择 `run`，需要联合时用 `join` 并用 `validate` 校验清单及依赖。保留研究来源、扫描覆盖、图像标定与相互冲突项，按特征判断组合是否成立。

只有交付混合原生 CAD 时才进入 `native WORKSPACE` 队列。依照 M2 运行说明，以 `prepare` 的计划摘要贯穿审核、签发与收集，需要人工审核的关键输入用 `--requires-review`。以 `verify` 检查宿主回执和独立重开，双宿主任务用 `compare` 核对相同计划。报告实际覆盖的实体、网格、曲面、显示和 STEP，保留 `partial`、`blocked` 或未验证的状态。

## 项目原生改型和复杂装配

先检查宿主脚本入口、依赖、源档案和写入位置。脚本按自身目录写输出时，使用版本化工作副本并保留依赖相对路径。原生验证对重开的交付件执行。按任务选择尺寸、装配引用、代表姿态或行程采样、检修和装配路径。交付 STEP 时二次导入并记录适用的实体数、体积、外廓和目标零件对比。必要的功能或承载试验使用台架或实物记录。

宿主不可用时，完成当前可行的取证、方案、离线几何和归档复核，说明需要实际打开哪些模型才能关闭剩余验收项。
