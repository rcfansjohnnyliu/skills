[← 软件开发](../../../docs/dev.md)　/　复现错误、测试与代码审查　·　[全部分类](../../../README.md)

# 程序突然报错，先从哪查？

缩小到最小复现步骤，列出原因、修复建议和恢复办法。

**第三方指南** · `guide-agent-skills-debugging-and-error-recovery`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--debugging-and-error-recovery) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 错误日志与复现过程 | 最小复现和修复路径 |

本包是中文操作指南。实际执行需要 `agent-skills:debugging-and-error-recovery` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![首条异常 缺少模块，后续报错 测试收集失败。优先复现导入失败。](../../../docs/examples/agent-skills--debugging-and-error-recovery.svg)

在相同解释器和工作目录下做一次最小导入。把依赖缺失和路径错误分开，修复后再看剩余日志。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--debugging-and-error-recovery)选择「下载指南」，解压并保留整个 `guide-agent-skills-debugging-and-error-recovery` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-skills-debugging-and-error-recovery`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 根据构建日志定位首个错误，提出能区分依赖问题与路径问题的最小实验。

## 工具与来源

此功能由 agent-skills 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回软件开发](../../../docs/dev.md)　·　[让浏览器重复一串点击操作](../../../guides/dev/guide-agent-browser/README.md) · [按钮点了没反应，问题出在哪？](../../../guides/dev/guide-agent-skills-browser-testing-with-devtools/README.md)
