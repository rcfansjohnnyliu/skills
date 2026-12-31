[← 软件开发](../../../docs/dev.md)　/　把需求整理成开发计划　·　[全部分类](../../../README.md)

# 先交付最小可运行版本

把每阶段做成能演示、能测试的增量。

**第三方指南** · `guide-agent-skills-incremental-implementation`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--incremental-implementation) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 需求和验收条件 | 可运行的阶段成果 |

本包是中文操作指南。实际执行需要 `agent-skills:incremental-implementation` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![第一版 导出当前列表，下一版 批量选择导出。先走通一次完整的使用过程。](../../../docs/examples/agent-skills--incremental-implementation.svg)

用一行样例数据执行从点击到重开的完整过程。确认基本路径可用，再补批量和异常分支。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--incremental-implementation)选择「下载指南」，解压并保留整个 `guide-agent-skills-incremental-implementation` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-skills-incremental-implementation`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 将导入功能拆成读取、预览和写入三步，先实现只读预览并验证错误输入。

## 工具与来源

此功能由 agent-skills 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回软件开发](../../../docs/dev.md)　·　[说不清需求，先让助手问几个关键问题](../../../guides/dev/guide-agent-skills-interview-me/README.md) · [想做一个产品，第一版该做哪些功能？](../../../guides/dev/guide-agent-skills-idea-refine/README.md)
