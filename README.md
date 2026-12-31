# <a href="https://rcfansjohnnyliu.github.io/"><img src=".github/04c.png" width="34" height="34" alt="Zheng Liu" align="center"></a> Skills

从手头的任务出发，找到能用的技能。**[打开分类目录](https://rcfansjohnnyliu.github.io/catalog.html)** · [个人作品](https://rcfansjohnnyliu.github.io/skills.html) · [English](https://rcfansjohnnyliu.github.io/skills-en.html)

| 我想做什么 | 从这里开始 |
|---|---|
| [机械与 CAD](https://rcfansjohnnyliu.github.io/catalog.html#mechanical) | [从照片估算孔距](https://rcfansjohnnyliu.github.io/skills.html#image-to-cad) · [检查装配干涉](https://rcfansjohnnyliu.github.io/skills.html#assembly-layout) |
| [PCB 与电子](https://rcfansjohnnyliu.github.io/catalog.html#pcb) | [比较元件价格](https://rcfansjohnnyliu.github.io/catalog.html#pcb/parts) · [核对打板与贴片资料](https://rcfansjohnnyliu.github.io/catalog.html#pcb/fab) |
| [机器人与控制](https://rcfansjohnnyliu.github.io/catalog.html#robot) | [选关节电机](https://rcfansjohnnyliu.github.io/skills.html#joint-actuator-sizing) · [排查动作延迟](https://rcfansjohnnyliu.github.io/skills.html#actuator-log-identification) |
| [科研与论文](https://rcfansjohnnyliu.github.io/catalog.html#research) | [找文献](https://rcfansjohnnyliu.github.io/catalog.html#research/sources) · [准备返修](https://rcfansjohnnyliu.github.io/catalog.html#research/submit) |
| [写作与设计](https://rcfansjohnnyliu.github.io/catalog.html#create) | [写短篇](https://rcfansjohnnyliu.github.io/skills.html#original-story-studio) · [做海报](https://rcfansjohnnyliu.github.io/catalog.html#create/content) |
| [文档与办公](https://rcfansjohnnyliu.github.io/catalog.html#office) | [提取 PDF 表格](https://rcfansjohnnyliu.github.io/catalog.html#docling) · [选汇报模板](https://rcfansjohnnyliu.github.io/catalog.html#office/templates) |
| [软件开发](https://rcfansjohnnyliu.github.io/catalog.html#dev) | [排查报错](https://rcfansjohnnyliu.github.io/catalog.html#dev/quality) · [检查发布流程](https://rcfansjohnnyliu.github.io/catalog.html#dev/ship) |
| [资料与 AI 工具](https://rcfansjohnnyliu.github.io/catalog.html#tools) | [核对来源](https://rcfansjohnnyliu.github.io/catalog.html#tools/web-search) · [制作自己的技能](https://rcfansjohnnyliu.github.io/catalog.html#tools/author) |

## 只装一个技能

1. 选择领域和任务，或直接搜索“孔距”“电机”“查价格”。点任务名称能查看要准备的资料、使用示例和工具依赖。
2. 点击 **下载技能**，将 ZIP 中的同名文件夹解压到项目的 `.agents/skills/` 目录。已有同名文件时先核对版本。
3. 在 Codex 中重新打开项目，输入 `$` 和技能名。附上相关材料，把示例里的参数换成自己的。

**下载指南** 提供可以单独载入的中文任务步骤和示例。原工具、账号和第三方服务需另外获取，详情页保留了已核实的上游入口。第三方插件和系统功能随宿主环境而异。

## 看一个能复现的例子

[试调安装板尺寸或电机减速比](https://rcfansjohnnyliu.github.io/skills.html#workbench) · [浏览关节选型代码](.agents/skills/joint-actuator-sizing) · [配置 CAD 运行环境](README_M2.md)

在仓库根目录运行下面的离线检查。它读取随附的合成工况，返回两个转速下的扭矩余量。第二点的连续余量约为 0.059 N·m，温升尚未验证。

```sh
python -B .agents/skills/joint-actuator-sizing/scripts/check.py .agents/skills/joint-actuator-sizing/references/example.json
```

## 来源与范围

[技能目录](.agents/skills) 收录 26 项自建工作流和 6 项从 codex-engineering 扩展中单独整理的专题。[任务指南](guides) 收录 151 项工具的独立中文使用指南。原工具归各自作者或提供方，使用时请查阅各自的许可和运行要求。机器人选题参考 [LocoWiki](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff)。

[浏览完整清单](DIRECTORY.md) · [下载离线目录](https://raw.githubusercontent.com/rcfansjohnnyliu/skills/main/gallery.html) · [下载本仓库 ZIP](https://github.com/rcfansjohnnyliu/skills/archive/refs/heads/main.zip)
