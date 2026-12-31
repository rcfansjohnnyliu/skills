[← 软件开发](../../../docs/dev.md)　/　复现错误、测试与代码审查　·　[全部分类](../../../README.md)

# 按钮点了没反应，问题出在哪？

结合页面、控制台和网络请求整理可复现的错误证据。

**第三方指南** · `guide-agent-skills-browser-testing-with-devtools`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--browser-testing-with-devtools) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 测试页面与验收条件 | 复现步骤和截图 |

本包是中文操作指南。实际执行需要 `agent-skills:browser-testing-with-devtools` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![关闭菜单前 焦点在筛选项，关闭菜单后 焦点回到触发按钮。小屏也能连续用键盘操作。](../../../docs/examples/agent-skills--browser-testing-with-devtools.svg)

先用 Tab 打开筛选，再按 Escape 退出。记录真实焦点和可见焦点是否落在同一控件。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#agent-skills--browser-testing-with-devtools)选择「下载指南」，解压并保留整个 `guide-agent-skills-browser-testing-with-devtools` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-agent-skills-browser-testing-with-devtools`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 检查小屏幕下筛选菜单的键盘操作与焦点返回，记录控制台报错。

## 工具与来源

此功能由 agent-skills 插件提供。在客户端的插件列表中查找并启用，按需连接服务。不同版本提供的入口可能不同。

---

[← 返回软件开发](../../../docs/dev.md)　·　[程序突然报错，先从哪查？](../../../guides/dev/guide-agent-skills-debugging-and-error-recovery/README.md) · [让浏览器重复一串点击操作](../../../guides/dev/guide-agent-browser/README.md)
