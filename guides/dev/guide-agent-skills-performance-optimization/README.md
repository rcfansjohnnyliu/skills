[← 软件开发](../../../docs/dev.md)　/　复现错误、测试与代码审查　·　[全部分类](../../../README.md)

# 页面或程序太慢，先优化哪里？

定位最耗时的步骤，对比改动前后的性能。

**第三方指南** · `guide-agent-skills-performance-optimization`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--performance-optimization) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 性能基线与样例 | 优化前后指标 |

本包是中文操作指南。实际执行需要 `agent-skills:performance-optimization` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![解析一万行 0.4 s，写入一万行 2.1 s。先分析耗时更长的写入阶段。](../../../docs/examples/agent-skills--performance-optimization.svg)

使用同一输入、存储位置和运行环境重复测量。优化后核对记录数和内容，避免因跳过工作而显得更快。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--performance-optimization)选择「下载指南」，解压并保留整个 `guide-agent-skills-performance-optimization` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-skills-performance-optimization`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 对比一万行数据的导入耗时，分别测量解析和写入阶段，再提出改动。

## 工具与来源

此功能由 agent-skills 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回软件开发](../../../docs/dev.md)　·　[程序突然报错，先从哪查？](../../../guides/dev/guide-agent-skills-debugging-and-error-recovery/README.md) · [让浏览器重复一串点击操作](../../../guides/dev/guide-agent-browser/README.md)
