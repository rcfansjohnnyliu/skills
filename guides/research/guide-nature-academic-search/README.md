[← 科研与论文](../../../docs/research.md)　/　找论文与技术资料　·　[全部分类](../../../README.md)

# 跨数据库搜论文并去掉重复条目

合并同一篇论文的不同记录，整理可引用的作者、年份与出处。

**第三方指南** · `guide-nature-academic-search`　 [单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#nature-academic-search) · [阅读指南原文](SKILL.md)

| 先准备 | 可以得到 |
| --- | --- |
| 关键词、DOI 或文献库 | 规范题录与冲突清单 |

本包是中文操作指南。实际执行需要 `nature-academic-search` 或对应的服务，下载包不含第三方软件、账号或使用权限。

## 示例结果

![导入文献 42 条，唯一记录 36 条。合并 6 条重复记录。](../../../docs/examples/nature-academic-search.svg)

先统一 DOI 格式，缺 DOI 的条目再用标题、年份和作者核对。预印本与正式版保留版本关系。

## 亲手试一次

1. 在[单项下载页](https://rcfansjohnnyliu.github.io/catalog.html#nature-academic-search)选择「下载指南」，解压并保留整个 `guide-nature-academic-search` 文件夹。
2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `guide-nature-academic-search`。
3. 附上自己的材料，替换示例中的条件，再发送下面的请求。

> 合并附件里的 BibTeX 和 RIS，以 DOI 优先去重。预印本与期刊版保留关联，列出标题或作者冲突以及来源。

## 工具与来源

请下载原作者仓库，解压后查找 nature-academic-search，按原作者说明安装。 在线核验需对应数据库可用。保留原库，先输出合并副本。

[Yuan1z0825/nature-skills](https://github.com/Yuan1z0825/nature-skills/tree/main/skills/nature-academic-search) · [原项目 ZIP](https://github.com/Yuan1z0825/nature-skills/archive/refs/heads/main.zip)

---

[← 返回科研与论文](../../../docs/research.md)　·　[用论文回答一个具体问题](../../../guides/research/guide-scholarqa-research/README.md) · [把一批论文整理成文献综述](../../../guides/research/guide-literature-review/README.md)
