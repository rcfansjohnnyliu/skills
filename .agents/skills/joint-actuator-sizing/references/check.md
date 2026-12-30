# 关节执行器选型复核的离线输入

ratio = 电机转速 / 关节转速，efficiency 是正向传动效率。motor_curve 每行依次为电机转速绝对值 rpm、连续和峰值扭矩 N·m，转速严格递增。duty 每行是本段秒数、关节 rpm、关节需求扭矩 N·m。max_peak_s 是数据表允许的单次连续过载秒数。必须确保三列包络和持续时间适用于同一电压、散热与工况。

仅对正向驱动或静态的简化工况做分段线性插值。示例首段算得电机 600 rpm、需求约 0.556 N·m。peak_only 表示依赖短时能力，连续超额段累计。超曲线范围不外推。回馈象限单列，不能据此验证制动。冷却恢复、周期首尾跨接、减速器强度和温升需另查。

## 工程数据补充说明

mode 取 joint_envelope。joints 给唯一的有序名称，velocity_rad_s、demand_nm 与可选 applied_nm 都是时间行、同序关节列，分别为限幅前角速度、需求力矩与同一步实际施加力矩。atol_nm 为绝对容差。limits 的 X1、X2 是平台末端和降至零的角速度，Y1、Y2 是关节侧正功率、非正功率平台力矩（N·m）。只用于这类分段模型，扭矩与速度乘积为零时选择 Y2。以所选平台值乘 clip((X2−|ω|)/(X2−X1), 0, 1) 得到对称上限。clipped 统计超容差的关节采样点数，applied_mismatches 统计偏离裁剪预测的点，未给施加值时为 null。该模式不重复折算减速比，不验证热、回馈电路或真实电机安全裕量。

## 使用示例

在技能目录运行 `python scripts/check.py references/example.json`。索引从 0 开始。输入是 UTF-8 JSON。数值按列约定完成换算，样例参数只代表合成数据。对每个结论附上源文件、通道、单位、时段和判据出处。

## 按需核实

- [Modern Robotics §8.9](https://modernrobotics.northwestern.edu/nu-gm-book-resource/8-9-actuation-gearing-and-friction/)
- [RC 驱动器选择](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/Lain-database/%E3%80%90RC%E3%80%91%E8%B6%B3%E5%BC%8F%E6%9C%BA%E5%99%A8%E4%BA%BA%E6%89%AB%E7%9B%B2%E5%AF%BC%E8%AE%BA/%E8%B6%B3%E5%BC%8F%E6%9C%BA%E5%99%A8%E4%BA%BA%E9%83%A8%E4%BB%B6%E9%80%89%E5%9E%8B%E4%B8%8E%E7%BB%8F%E9%AA%8C/%E8%B6%B3%E5%BC%8F%E6%9C%BA%E5%99%A8%E4%BA%BA%E9%83%A8%E4%BB%B6%E9%80%89%E5%9E%8B%E4%B8%8E%E7%BB%8F%E9%AA%8C.md?plain=1#L71)
- [RC 串并联结构](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/Lain-database/%E3%80%90RC%E3%80%91%E8%B6%B3%E5%BC%8F%E6%9C%BA%E5%99%A8%E4%BA%BA%E6%89%AB%E7%9B%B2%E5%AF%BC%E8%AE%BA/%E8%B6%B3%E5%BC%8F%E6%9C%BA%E5%99%A8%E4%BA%BA%E8%AE%BE%E8%AE%A1%E6%96%B9%E6%A1%88%E5%8F%82%E8%80%83/%E8%B6%B3%E5%BC%8F%E6%9C%BA%E5%99%A8%E4%BA%BA%E8%AE%BE%E8%AE%A1%E6%96%B9%E6%A1%88%E5%8F%82%E8%80%83.md?plain=1#L3)
- [足式 §62.2 电机](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/10_%E8%B6%B3%E5%BC%8F/180_%E8%85%BF%E8%B6%B3%E7%A1%AC%E4%BB%B6%E6%A0%88.md?plain=1#L188)
- [Ch12.2 执行器模型](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/06_%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/RL%E8%BF%90%E6%8E%A7/Ch12_Actuator%E5%BB%BA%E6%A8%A1%E4%B8%8E%E7%B3%BB%E7%BB%9F%E8%BE%A8%E8%AF%86.md?plain=1#L110)

本技能独立编写。选题参考 LocoWiki 收录的 [Pengfei Guo（达妙科技）Robotics Tutorial](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial) 及所列项目。原教程目录标注 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。示例数据为合成，实际参数、接口和行为以项目版本及一手资料为准。
