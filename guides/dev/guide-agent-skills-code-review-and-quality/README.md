[← 软件开发](../../../docs/dev.md)　/　复现错误、测试与代码审查　·　[全部分类](../../../README.md)

# 合并代码前检查潜在问题

按严重程度指出可能出错的位置和需要补的测试。

**第三方指南** · `guide-agent-skills-code-review-and-quality`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--code-review-and-quality) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 补丁与预期行为 | 分级问题列表 |

本包是中文操作指南。实际执行需要 `agent-skills:code-review-and-quality` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![每页容量 10 条，结果总数 20 条。不应多出空白的第 3 页。](../../../docs/examples/agent-skills--code-review-and-quality.svg)

把总量设为 0、10、11 和 20，检查末页按钮与计数。评审意见附上触发输入和涉及的代码位置。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--code-review-and-quality)选择「下载指南」，解压并保留整个 `guide-agent-skills-code-review-and-quality` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-skills-code-review-and-quality`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 评审这个分页改动，重点验证空结果和最后一页，按影响排序并指向具体代码。

## 工具与来源

此功能由 agent-skills 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回软件开发](../../../docs/dev.md)　·　[程序突然报错，先从哪查？](../../../guides/dev/guide-agent-skills-debugging-and-error-recovery/README.md) · [让浏览器重复一串点击操作](../../../guides/dev/guide-agent-browser/README.md)
