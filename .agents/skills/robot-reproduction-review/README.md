[← 科研与论文](../../../docs/research.md)　/　找论文与技术资料　·　[全部分类](../../../README.md)

# 同一篇论文的两份代码，结果能直接比吗？

对照代码版本、机器人结构和测试场景，指出会影响复现的差别。

**个人扩展** · `robot-reproduction-review`　 [单项下载页](https://rcfansjohnnyliu.github.io/library.html#scientific-literature-research) · [查看技能说明](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 论文和开源实现 | 论文版本、复现代码和评测条件的可比性对照表 |

从 `codex-engineering:scientific-literature-research` 的个人扩展中单独整理，保留专题资料。安装这个版本不需要覆盖原插件。

## 同条件下低 2 个百分点

[![原论文在平地测试，复现选择坡道，两次成功率不能直接比较](../../../docs/media/research.png)](https://rcfansjohnnyliu.github.io/workflows.html#example-research)

[打开交互演示](https://rcfansjohnnyliu.github.io/workflows.html#example-research) · 示例数据。把坡道切换为平地，再比较两组记录。

先检查机器人型号、指标定义和试验次数。示例中的坡道结果为 78%，换回平地后才可描述两组成功率的差值。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/library.html#scientific-literature-research)选择「下载技能」，解压并保留整个 `robot-reproduction-review` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `robot-reproduction-review`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 论文在平地试验 100 次，成功 94 次。复现组在坡道成功 78 次，平地成功 92 次，每组均试验 100 次。先列出要对齐的条件，再选择可以比较的结果，说明差多少个百分点。

**随包资料**　[research](references/research.md)

机器人相关选题参考 [LocoWiki](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff)。

---

[← 返回科研与论文](../../../docs/research.md)　·　[用论文回答一个具体问题](../../../guides/research/guide-scholarqa-research/README.md) · [跨数据库搜论文并去掉重复条目](../../../guides/research/guide-nature-academic-search/README.md)
