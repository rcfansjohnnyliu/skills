# CAD Engineering Agent

使用 Python 3.11。在仓库根目录执行以下命令，最后一行只检查合成零件和装配的几何，不会启动桌面软件。

```powershell
$env:PYTHONPATH = 'src'
python -B -m cad_engineering_agent --help
python -B -m cad_engineering_agent validate examples/fixture.mds.json
```

如需照片、网格或联合重建，请在独立环境安装 M2 的额外依赖。

```powershell
python -m pip install -r requirements-m2.txt
python -B -m cad_engineering_agent.v03.m2 --help
```

原生 CAD 作业需要本机安装并配置 Fusion 或 SOLIDWORKS。先检查离线计划和目标文件，获得批准后在工作副本上运行，保存后重新打开并复核。未在宿主中核对的数据只属于几何预测。
