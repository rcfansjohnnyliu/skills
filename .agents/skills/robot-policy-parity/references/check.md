# 训练与部署策略一致性检查的离线输入

stages 按实际计算顺序排列，atol 给每级绝对容差。training 与 deployment 分别提供 labels（每级原始槽位的有序唯一命名，例如 history0.L）和 frames（time_s 严格递增，各级数值数组）。保留实际输入顺序，不预先纠正错序。两端必须取相同原始输入、重置状态与对齐时间，时间戳不等时工具会停止数值比较。

区分字段标签冲突和 first_numeric。后者按时间、阶段、槽位查找，索引从 0 开始。needs_distinct_probe 提示没有覆盖可区分各槽的输入。示例先用全零帧，再用非对称帧。工具不执行模型，不推断未记录的归一化和历史状态。

## 工程数据补充说明

by_stage 按时间对齐且维度相同的帧统计 compared（标量数）、max_abs、frames_over_tolerance（该级至少一维超差的帧数）和 last_mismatch_s。历史重复首帧和零填充须分组，禁止把闭环中已经分叉的轨迹当成同状态输入。标签不一致时先核对顺序。仅用人造互异探针检验槽位，不能把探针结果解释为实际跟踪性能。

## 使用示例

在技能目录运行 `python scripts/check.py references/example.json`。索引从 0 开始。输入是 UTF-8 JSON。数值按列约定完成换算，样例参数只代表合成数据。对每个结论附上源文件、通道、单位、时段和判据出处。

## 按需核实

- [ONNX Runtime](https://onnxruntime.ai/docs/api/python/api_summary.html)
- [Ch05.8 导出边界](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/06_%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/RL%E8%BF%90%E6%8E%A7/Ch05_%E8%A7%82%E6%B5%8B%E4%B8%8E%E5%8A%A8%E4%BD%9C%E8%AE%BE%E8%AE%A1.md?plain=1#L1505)
- [足式 §64.5 观测一致性](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/10_%E8%B6%B3%E5%BC%8F/200_RL%E7%9A%84CPP%E9%83%A8%E7%BD%B2.md?plain=1#L874)
- [Ch23.5 跨仿真器验证](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/06_%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/RL%E8%BF%90%E6%8E%A7/Ch23_Sim2Real%E9%83%A8%E7%BD%B2%E5%85%A8%E9%93%BE%E8%B7%AF.md?plain=1#L595)
- [Ch23.8 分级验收](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/06_%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/RL%E8%BF%90%E6%8E%A7/Ch23_Sim2Real%E9%83%A8%E7%BD%B2%E5%85%A8%E9%93%BE%E8%B7%AF.md?plain=1#L1321)
- [rl_sar](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/network-open-source/development-tools/rl-sar.md)
- [LeggedSkillDeploy](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/network-open-source/development-tools/leggedskilldeploy.md)

本技能独立编写。选题参考 LocoWiki 收录的 [Pengfei Guo（达妙科技）Robotics Tutorial](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial) 及所列项目。原教程目录标注 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。示例数据为合成，实际参数、接口和行为以项目版本及一手资料为准。
