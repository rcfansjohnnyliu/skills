# 机器人强化学习训练诊断的离线输入

baseline 与 candidate 的 evaluation 必须代表同一评估协议，含命令、地形、奖励定义及难度。rows 为按同一种步数严格递增的标量表，每步给 step、reward 和非负 tracking_error（同一单位、越小越好）。可增加 KL、熵等数值字段。缺测用 null，检测到的异常用字符串 NaN、Inf、-Inf。恢复训练或多进程重复步先拆段。

仅比较共同步数，差值为候选减基线。reward_up_error_up 是冲突线索，first_nonfinite_by_run 是最早看见异常的日志位置。示例第 500 步奖励多 1，误差少 0.05。只提供一条曲线时按主流程分析，不虚构基线。

## 工程数据补充说明

mode 取 scorecard，protocol 给统一的评测协议，direction 取 higher 或 lower。runs 按 step 严格递增，每项含 step、score、metrics（分项名到分数）。所有列共用方向，混合方向须先分开或换算，保留换算说明。各次必须使用相同分项集合、场景、聚合方法和评测设置。若给逐项实验的 protocol，必须与顶层一致。相邻检查点以后一项减前一项，报告严格退步的分项。例中可将总分从 0.68 改为 0.69、台阶得分从 0.79 改为 0.77，必须保留台阶退步。不能用评测分推断训练中发生过 NaN 或做统计显著性结论。

## 使用示例

在技能目录运行 `python scripts/check.py references/example.json`。索引从 0 开始。输入是 UTF-8 JSON。数值按列约定完成换算，样例参数只代表合成数据。对每个结论附上源文件、通道、单位、时段和判据出处。

## 按需核实

- [TensorBoard](https://www.tensorflow.org/tensorboard/scalars_and_keras)
- [Ch24.3 NaN 溯源](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/06_%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/RL%E8%BF%90%E6%8E%A7/Ch24_%E5%A4%A7%E8%A7%84%E6%A8%A1%E8%AE%AD%E7%BB%83_%E6%80%A7%E8%83%BD%E4%BC%98%E5%8C%96%E4%B8%8ENaN%E6%8E%92%E6%9F%A5.md?plain=1#L327)
- [Ch25.4 联合诊断](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/06_%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/RL%E8%BF%90%E6%8E%A7/Ch25_%E8%AE%AD%E7%BB%83%E8%AF%8A%E6%96%AD%E4%B8%8E%E5%85%A8%E4%B9%A6%E8%B0%83%E5%8F%82%E5%9C%B0%E5%9B%BE.md?plain=1#L478)
- [Ch25.9 实验设计](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/06_%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/RL%E8%BF%90%E6%8E%A7/Ch25_%E8%AE%AD%E7%BB%83%E8%AF%8A%E6%96%AD%E4%B8%8E%E5%85%A8%E4%B9%A6%E8%B0%83%E5%8F%82%E5%9C%B0%E5%9B%BE.md?plain=1#L1865)
- [Ch06.5 奖励时间尺度](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/06_%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/RL%E8%BF%90%E6%8E%A7/Ch06_%E5%A5%96%E5%8A%B1%E8%AF%BE%E7%A8%8B%E4%B8%8E%E7%BB%88%E6%AD%A2%E8%AE%BE%E8%AE%A1.md?plain=1#L839)
- [Ch07.8 训练监测](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/06_%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/RL%E8%BF%90%E6%8E%A7/Ch07_%E8%AE%AD%E7%BB%83%E7%AE%A1%E7%BA%BF%E4%B8%8E%E8%B6%85%E5%8F%82%E8%B0%83%E4%BC%98.md?plain=1#L1090)

本技能独立编写。选题参考 LocoWiki 收录的 [Pengfei Guo（达妙科技）Robotics Tutorial](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial) 及所列项目。原教程目录标注 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。示例数据为合成，实际参数、接口和行为以项目版本及一手资料为准。
