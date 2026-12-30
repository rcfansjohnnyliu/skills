# 力传感器标定与机械臂接触控制

## 从测量到接触

- 固定传感器序列号、安装姿态、标定矩阵版本、采样率、温度、负载、工具质心和参考点。保留原始读数与补偿前后结果。区分零偏、工具重力和外部接触，核查驱动是否已补偿。
- 明确定义从传感器系 S 到工具系 T 的旋转 R 以及在 T 中从 T 原点指向 S 原点的向量 r。力变换为 F_T = R F_S，力矩变换为 M_T = R M_S + r × F_T。若传感器报告反作用力，先澄清受力对象。单位统一为 N、m、N·m。
- 按姿态、正反加载、不同温度和空载片段比较残差。把重复性、迟滞、串扰、零漂及安装误差与分辨率分开记录。单一姿态下工具重量与偏置可能不可分，使用未参与拟合的姿态验证。
- 接触前后标注状态、目标力、实测力、位姿、滤波延迟、积分项、速度和限幅。按接口区分阻抗和导纳，核对任务坐标中受约束方向、接触刚度与切换连续性。只讨论已有数据或仿真中的参数影响。

## 验收样例

若 R 为单位阵、r = (0.1, 0, 0) m、力为 (0, 10, 0) N、原力矩为零，则变换后 z 力矩为 +1 N·m。用此样例核对符号，再输出标定残差、接触峰值、稳定区间、漂移和证据缺口。

## 参考资料

- [传感器标定](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/20_%E6%9C%BA%E6%A2%B0%E8%87%82/F10_%E7%BB%BC%E5%90%88%E5%AE%9E%E6%88%98.md?plain=1#L423)
- [导纳稳定性](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/20_%E6%9C%BA%E6%A2%B0%E8%87%82/F05_%E5%AF%BC%E7%BA%B3%E6%8E%A7%E5%88%B6%E4%B8%8EROS2%E5%B7%A5%E7%A8%8B.md?plain=1#L748)
- [姿态误差](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/20_%E6%9C%BA%E6%A2%B0%E8%87%82/F04_%E7%AC%9B%E5%8D%A1%E5%B0%94%E9%98%BB%E6%8A%97%E6%8E%A7%E5%88%B6.md?plain=1#L345)

本专题独立整理，选题参考 LocoWiki 及其收录的 [Pengfei Guo（达妙科技）Robotics Tutorial](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial)。请按原文版本和具体项目核验参数与适用条件。
