[← 仓库首页](../README.md) · [个人作品](portfolio.md) · [全部条目](../DIRECTORY.md)

# 从一个任务开始

假设你收到一张电机安装板图，想把板宽从 80 mm 改成 100 mm，同时保留两侧各 8 mm 的孔心边距。先用[在线演示](https://rcfansjohnnyliu.github.io/workflows.html#example-cad)看变化，再按下面的步骤试用。

[![板宽为 100 mm 时，横向孔距为 84 mm](media/cad.png)](https://rcfansjohnnyliu.github.io/workflows.html#example-cad)

## 1. 看清下载内容

| 页面标识 | ZIP 里有什么 | 适合谁 |
| --- | --- | --- |
| 自建技能 | 我写的操作步骤，有些还附带脚本和样例 | 希望直接试一个具体任务的人 |
| 个人扩展 | 在已有插件基础上整理的独立专题，保留原入口说明 | 需要对照特定场景、日志或测试条件的人 |
| 第三方指南 | 中文任务指南、示例请求和获取方式 | 需要了解原工具用途、安装途径和检查方法的人 |

[按类别查找](../README.md)或[搜索任务](https://rcfansjohnnyliu.github.io/catalog.html)。进入图文说明后，打开「单项下载页」，选择「下载技能」或「下载指南」。指南可以帮你准备资料和检查结果，运行原工具仍需要对应的软件、插件、账号和权限。

如果想一次保存整个目录，可以[下载离线版](https://raw.githubusercontent.com/rcfansjohnnyliu/skills/main/gallery.html)。将文件保存为 `gallery.html` 后在浏览器打开。搜索、分级浏览和提取单项 ZIP 可以离线进行。访问原项目、在线演示和外部服务需要联网。

## 2. 保留整个文件夹

以 [parametric-part-design](../.agents/skills/parametric-part-design/README.md) 为例，解压后检查文件夹内能否直接看到 `SKILL.md`。把整个文件夹放进当前助手使用的项目目录，避免只复制一份说明文件或重复嵌套同名文件夹。

| 助手 | 项目根目录下的路径 | 参考 |
| --- | --- | --- |
| Codex | `.agents/skills/` | [官方说明](https://developers.openai.com/codex/skills/) |
| Claude Code | `.claude/skills/` | [官方说明](https://code.claude.com/docs/en/skills) |
| Qwen Code | `.qwen/skills/` | [官方说明](https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/) |
| Kimi Code CLI | `.kimi-code/skills/` | [官方说明](https://www.kimi.com/code/docs/kimi-code-cli/customization/skills.html) |
| Gemini CLI | `.gemini/skills/` | [官方说明](https://geminicli.com/docs/cli/skills/) |

也可以在[总览的安装区](https://rcfansjohnnyliu.github.io/workflows.html#setup)选择助手并复制路径。其他客户端请核对当前版本是否支持项目级技能。不同助手的识别方式和可用工具会有差异。

使用 Codex 时，项目中的最终路径应为 `.agents/skills/parametric-part-design/SKILL.md`。如果项目里已有同名文件夹，先比较版本。重开项目后从助手的技能列表选择对应名称。

## 3. 发出第一条请求

> 把电机安装板从 80 × 50 × 10 mm 改成 100 × 50 × 10 mm。保留 Ø22 mm 中心孔和四个 Ø6 mm 安装孔。四个孔心分别距相邻两边 8 mm。先给出新孔距和需复查的尺寸。

横向孔距应为 100 − 8 − 8 = **84 mm**，纵向孔距仍是 **34 mm**。如果要进一步生成模型，使用[完整仓库](https://github.com/rcfansjohnnyliu/skills/archive/refs/heads/main.zip)并按 [CAD 环境说明](../README_M2.md)配置运行程序。原生软件重开测量前，几何计算值仅用于预测。

## 4. 在本地复现一项计算

在完整仓库根目录运行下面的命令。只下载了单项技能时，到[电机选型详情页](../.agents/skills/joint-actuator-sizing/README.md)查看短命令。

```sh
python -B .agents/skills/joint-actuator-sizing/scripts/check.py .agents/skills/joint-actuator-sizing/references/example.json
```

| 合成工况 | 电机转速 | 连续扭矩余量 |
| --- | ---: | ---: |
| 第一处 | 600 rpm | 0.344 N·m |
| 第二处 | 1200 rpm | 0.059 N·m |

第二处余量更小。到[交互演示](https://rcfansjohnnyliu.github.io/workflows.html#example-robot)选择「加重 20%」，可以看到第二点超过示例曲线的连续上限。这里没有做热试验或实机测试。

[返回全部分类](../README.md) · [查看机器人与控制](robot.md)
