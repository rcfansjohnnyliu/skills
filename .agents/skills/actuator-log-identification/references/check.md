# 执行器参数离线辨识的离线输入

fit、holdout 各为连续等间隔的独立记录，列为同侧扭矩指令 u（N·m）、角速度 w（rad/s）、实测净输出力矩 y（N·m）。dt_s 为采样周期，max_lag_samples 为非负整数搜索上界。可给 condition_limit 作为项目的条件数提示值。先确认力矩定义，补偿不属于该模型的负载与惯性，避免把电流推算值当独立真值。

拟合 y[t] = gain · u[t−k] − viscous · w[t] − coulomb · sign(w[t]) + bias。所有候选丢弃同样的前 k_max 行，仅用训练残差选延迟，再对独立轨迹计算 RMSE。检查方向激励、秩、近似并列和边界解，条件数受量纲影响。合成示例的延迟为 1 个采样周期，增益 1.2，黏性系数 0.03 N·m·s/rad，库仑摩擦 0.11 N·m。工具不建模静摩擦、死区、分数时延或温变。

## 工程数据补充说明

mode 取 telemetry，time_s 是严格递增的秒数序列。velocity_rad_s、torque_est_nm 各为同形状的时间行、通道列矩阵。报告采样间隔、方向覆盖、各通道估计力矩绝对峰值与 identifiable=false。若有独立的指令、响应和留出数据，用原拟合路径。仿真中从同一限幅器计算的指令与响应可能给出单位增益和零时延，只能验证计算链路。

## 使用示例

在技能目录运行 `python scripts/check.py references/example.json`。索引从 0 开始。输入是 UTF-8 JSON。数值按列约定完成换算，样例参数只代表合成数据。对每个结论附上源文件、通道、单位、时段和判据出处。

## 按需核实

- [Modern Robotics §8.9](https://modernrobotics.northwestern.edu/nu-gm-book-resource/8-9-actuation-gearing-and-friction/)
- [Ch12.5 参数辨识](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/06_%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/RL%E8%BF%90%E6%8E%A7/Ch12_Actuator%E5%BB%BA%E6%A8%A1%E4%B8%8E%E7%B3%BB%E7%BB%9F%E8%BE%A8%E8%AF%86.md?plain=1#L1388)
- [P02.4 物理参数](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/20_%E6%9C%BA%E6%A2%B0%E8%87%82/P02_sim-to-real%E8%B5%84%E4%BA%A7%E7%AE%A1%E9%81%93.md?plain=1#L868)
- [复合 §97.3 系统辨识](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/30_%E5%A4%8D%E5%90%88/270_SimToReal%E7%BB%9F%E4%B8%80%E6%96%B9%E6%B3%95%E8%AE%BA.md?plain=1#L448)
- [机器人系统辨识](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/01_%E6%95%B0%E5%AD%A6/40_%E6%8E%A7%E5%88%B6%E7%90%86%E8%AE%BA/150_%E6%9C%BA%E5%99%A8%E4%BA%BA%E7%B3%BB%E7%BB%9F%E8%BE%A8%E8%AF%86.md)

本技能独立编写。选题参考 LocoWiki 收录的 [Pengfei Guo（达妙科技）Robotics Tutorial](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial) 及所列项目。原教程目录标注 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。示例数据为合成，实际参数、接口和行为以项目版本及一手资料为准。
