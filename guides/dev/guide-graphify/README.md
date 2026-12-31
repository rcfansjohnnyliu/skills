[← 软件开发](../../../docs/dev.md)　/　读代码与改接口　·　[全部分类](../../../README.md)

# 改一个文件，会影响哪些模块？

画出代码依赖关系，找到从入口到关键调用的路径。

**第三方指南** · `guide-graphify`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#graphify) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 源码、文档或已有图谱 | 依赖路径和关键文件 |

本包是中文操作指南。实际执行需要 `graphify` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![命令入口 export，下游依赖 write_csv。沿调用关系找受影响的测试。](../../../docs/examples/graphify.svg)

从命令行入口追到写入函数，再检查共用这个函数的其他入口。静态图没有覆盖的动态调用需单独核实。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#graphify)选择「下载指南」，解压并保留整个 `guide-graphify` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-graphify`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 从 CLI 入口追到保存记录的函数，列出调用链与文件位置。优先用现有 graphify-out，缺失的边标为推断。

## 工具与来源

请下载原作者仓库，解压后查找 graphify，按原作者说明安装。 需要可读项目或既有图谱。实际生成图谱需配套命令及依赖。

[Graphify-Labs/graphify](https://github.com/Graphify-Labs/graphify/tree/v8/skills/graphify) · [原项目 ZIP](https://github.com/Graphify-Labs/graphify/archive/refs/heads/v8.zip)

---

[← 返回软件开发](../../../docs/dev.md)　·　[第一次看一个项目，应该先读哪些文件？](../../../guides/dev/guide-agent-skills-context-engineering/README.md) · [给两个程序设计通信接口](../../../guides/dev/guide-agent-skills-api-and-interface-design/README.md)
