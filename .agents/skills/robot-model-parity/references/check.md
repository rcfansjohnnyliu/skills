# 跨格式机器人模型核对的离线输入

将同一刚体组的部件分别列在 source.groups 和 target.groups。每个部件给正质量 kg、组坐标下的质心 com_m、绕自身质心且已旋转至组坐标轴的惯量 inertia_kg_m2（xx、yy、zz、xy、xz、yz，后三项为矩阵元素）。不允许把关于原点的惯量再次平移。轴方向都表达在同一基准姿态、同一套坐标下，sign 为关节变量到规范正向的 +1 或 −1。atol 逐字段给绝对容差，轴误差按单位向量最大分量差。

工具分别按刚体组平移并相加惯量，报告两侧原值和最大误差。示例的两个 1 kg 部件合并后绕 y 轴的惯量是 0.12 kg·m²。未检查网格、未声明的限位、零位、关节类型和碰撞过滤，须用主流程补齐。

## 工程数据补充说明

转动关节可给 range_rad 与 effort_nm，每个字段均为本侧关节坐标系下的 [下限, 上限]。工具按 sign 统一方向，负号时取负并交换端点。URDF 对称力矩上限 M 展开为 [−M, M]，从已启用的 MJCF 关节力矩限制读取另一侧。两侧提供同一字段时须给同名 atol，只有一侧提供时记录 missing_limit。declared_mass_kg 汇总已列出的组，缺组时不得把差值直接解释为整机变化。显式静态限位不代表执行器运行包络。

## 使用示例

在技能目录运行 `python scripts/check.py references/example.json`。索引从 0 开始。输入是 UTF-8 JSON。数值按列约定完成换算，样例参数只代表合成数据。对每个结论附上源文件、通道、单位、时段和判据出处。

## 按需核实

- [MuJoCo XML](https://mujoco.readthedocs.io/en/stable/XMLreference.html)
- [Ch11.8 模型验证](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/06_%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/RL%E8%BF%90%E6%8E%A7/Ch11_%E6%9C%BA%E5%99%A8%E4%BA%BA%E8%B5%84%E4%BA%A7%E5%85%A8%E9%93%BE%E8%B7%AF%EF%BC%9ASolidWorks%E5%88%B0URDF%E5%88%B0MJCF_USD.md?plain=1#L1937)
- [Ch11.9 引擎参数对齐](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/06_%E5%85%B7%E8%BA%AB%E6%99%BA%E8%83%BD/RL%E8%BF%90%E6%8E%A7/Ch11_%E6%9C%BA%E5%99%A8%E4%BA%BA%E8%B5%84%E4%BA%A7%E5%85%A8%E9%93%BE%E8%B7%AF%EF%BC%9ASolidWorks%E5%88%B0URDF%E5%88%B0MJCF_USD.md?plain=1#L2158)
- [P01.3 惯性与网格](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/20_%E6%9C%BA%E6%A2%B0%E8%87%82/P01_URDF_Xacro%E5%BB%BA%E6%A8%A1_%E6%95%99%E5%AD%A6%E7%89%88.md?plain=1#L425)
- [P02.2 格式转换](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial/05_%E8%BF%90%E5%8A%A8%E6%8E%A7%E5%88%B6/20_%E6%9C%BA%E6%A2%B0%E8%87%82/P02_sim-to-real%E8%B5%84%E4%BA%A7%E7%AE%A1%E9%81%93.md?plain=1#L195)
- [Draft 建模工具](https://github.com/LocoWiki/LocoWiki/blob/646fad790c1a9e5990bd6a8ae722c7370ec9feff/network-open-source/development-tools/draft.md)

本技能独立编写。选题参考 LocoWiki 收录的 [Pengfei Guo（达妙科技）Robotics Tutorial](https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff/wiki/%E3%80%90%E4%BD%93%E7%B3%BB%E5%8C%96%E8%BF%9B%E9%98%B6%E3%80%91Robotics%20Tutorial) 及所列项目。原教程目录标注 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。示例数据为合成，实际参数、接口和行为以项目版本及一手资料为准。
