[![Zheng Liu 的 AI 工作流](docs/media/cover.png)](https://rcfansjohnnyliu.github.io/workflows.html)

做一台轮腿机器人，要看懂零件图、选对关节电机、检查电路板，还要从日志里找到动作异常的原因。我把这些反复用到的步骤、检查表和脚本整理成了 AI 技能，也收录了科研、写作和软件开发中常用的工具指南。

这里有我自建的 **27 项技能**、二次开发的 **6 项扩展**，以及 **151 份第三方工具指南**。技能可以放进 Codex、Claude Code 等助手的项目目录。第三方指南提供使用方法和原工具入口，实际操作仍需要对应软件或服务。

[浏览个人作品](docs/portfolio.md)　·　[搜索全部 184 项](https://rcfansjohnnyliu.github.io/catalog.html)　·　[安装与试用](docs/start.md)　·　[English](https://rcfansjohnnyliu.github.io/workflows-en.html)

## 简绘 UI · 轮足机器人手机地面站

给轮足机器人做手机控制时，我想边转弯边看清两条腿的变化。我把这次设计中选视角、排读数和验证双指操作的方法，整理成了 `brief-to-ui`。

[![简绘 UI 手机地面站操控页与状态页](docs/media/brief-to-ui.png)](https://rcfansjohnnyliu.github.io/demos/brief-to-ui/)

[试用双摇杆](https://rcfansjohnnyliu.github.io/demos/brief-to-ui/)　·　[查看技能与案例](.agents/skills/brief-to-ui/README.md)　·　[下载技能](https://rcfansjohnnyliu.github.io/library.html#brief-to-ui)　·　[离线演示](docs/examples/brief-to-ui-demo.zip)

## 再看四个例子

点图可以打开个人主页上的交互演示，点标题可以留在 GitHub 查看步骤和示例数据。

| [机械设计 · 改板宽，孔距怎么变？](.agents/skills/parametric-part-design/README.md) | [机器人 · 加重后电机会过载吗？](.agents/skills/joint-actuator-sizing/README.md) |
| --- | --- |
| [![机械设计 · 改板宽，孔距怎么变？](docs/media/cad.png)](https://rcfansjohnnyliu.github.io/workflows.html#example-cad) | [![机器人 · 加重后电机会过载吗？](docs/media/robot.png)](https://rcfansjohnnyliu.github.io/workflows.html#example-robot) |

| [PCB · 两条线挨得太近了吗？](guides/pcb/guide-kicad/README.md) | [科研 · 两次实验可以直接比吗？](.agents/skills/robot-reproduction-review/README.md) |
| --- | --- |
| [![PCB · 两条线挨得太近了吗？](docs/media/pcb.png)](https://rcfansjohnnyliu.github.io/workflows.html#example-pcb) | [![科研 · 两次实验可以直接比吗？](docs/media/research.png)](https://rcfansjohnnyliu.github.io/workflows.html#example-research) |

## 按手头的任务找技能

| 分类 | 适合的任务 | 数量 |
| --- | --- | ---: |
| [机械与 CAD](docs/mechanical.md) | 估算照片里的孔距、建参数化零件、检查装配与交付文件 | 24 |
| [PCB 与电子](docs/pcb.md) | 查数据手册、核对封装和贴片清单、检查走线间距 | 17 |
| [机器人与控制](docs/robot.md) | 算电机余量、排查消息延迟、对照仿真与实机动作 | 16 |
| [科研与论文](docs/research.md) | 检索文献、设计对照、核对论文数字、准备审稿回复 | 36 |
| [写作与设计](docs/create.md) | 把故事改成试读稿、制作海报、设计可操作页面 | 15 |
| [文档与办公](docs/office.md) | 提取 PDF 表格、制作工作簿、整理报告与团队资料 | 34 |
| [软件开发](docs/dev.md) | 梳理需求、复现故障、检查代码与发布流程 | 30 |
| [资料与 AI 工具](docs/tools.md) | 追溯资料出处、比较插件、把重复工作做成新技能 | 12 |

## 第一次使用

1. 打开一项技能的图文说明，先看准备材料和结果示例。
2. 从单项下载页获取 ZIP。解压后按[助手安装说明](docs/start.md)放好整个文件夹。
3. 重新打开项目，选择该技能，把示例请求里的参数换成你的数据。

想在本机先跑一次？[关节电机选型](.agents/skills/joint-actuator-sizing/README.md)附带合成数据和 Python 脚本。建模任务另有 [CAD Engineering Agent](README_M2.md)，可以先验证随附的零件和装配。

## 目录与下载

[完整清单](DIRECTORY.md) · [离线目录](https://raw.githubusercontent.com/rcfansjohnnyliu/skills/main/gallery.html) · [整个仓库 ZIP](https://github.com/rcfansjohnnyliu/skills/archive/refs/heads/main.zip) · [个人主页](https://rcfansjohnnyliu.github.io/)

技能源文件在 [.agents/skills](.agents/skills/)，独立的中文任务指南在 [guides](guides/)。机器人选题参考 [LocoWiki](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff)。各项第三方工具保留原作者或提供方信息，使用时请查阅对应许可。
