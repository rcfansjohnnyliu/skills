"""Build GitHub-native articles from the public catalog and reviewed examples.

Run from any directory with Python 3.11+. No network or private workspace needed.
"""
from pathlib import Path
from collections import Counter
from html import escape
from unicodedata import east_asian_width
import argparse
from urllib.parse import urljoin
import base64
import csv
import io
import json
import re
import zipfile
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WEB = 'https://rcfansjohnnyliu.github.io/'
HUB = WEB + 'workflows.html'
CAT = WEB + 'catalog.html'
LOCO = 'https://github.com/LocoWiki/LocoWiki/tree/646fad790c1a9e5990bd6a8ae722c7370ec9feff'
LABELS = dict(self='自建技能', extension='个人扩展', external='第三方指南')
LIVE = {'parametric-part-design':'cad', 'joint-actuator-sizing':'robot',
        'kicad':'pcb', 'scientific-literature-research':'research',
        'brief-to-ui':'brief-to-ui'}
MOBILE = WEB+'demos/brief-to-ui/'
HIGHLIGHTS = {
    'mechanical': ('parametric-part-design','改一块电机安装板', '从照片或图纸取尺寸，建立能继续编辑的零件，再检查装配干涉、导出偏差和交付文件。'),
    'pcb': ('kicad','打板前找出走线间距问题', '按工作阶段选工具。设计前查器件，布局时核对电路与结构，送厂前比对物料、坐标和生产文件。这里提供第三方工具的使用指南。'),
    'robot': ('joint-actuator-sizing','给关节电机增加 20% 负载', '选电机时先看工况，动作异常时对齐日志，仿真与实机表现不一致时逐层核对模型、观测和动作。'),
    'research': ('scientific-literature-research','比较论文和复现结果', '从提出可检验的问题，到筛选文献、设计对照、核对数据和回复审稿意见。按你目前遇到的困难选择入口。'),
    'create': ('original-story-studio','同一个悬念的两种开场', '从一段故事、一张参考图或一份设计稿出发，选择要交付的文字、页面、图像、音效或角色素材。'),
    'office': ('spreadsheets--spreadsheets','把库存记录做成会更新的表', '如果已经有文件，先选提取、检查或编辑。若要从头制作，按报告、预算、看板或会议材料选择模板。'),
    'dev': ('agent-skills--performance-optimization','把导入耗时拆开看', '沿着需求、设计、实现、评审和发布查找工具。每个入口都给出了如何复查结果的具体例子。'),
    'tools': ('book-to-skill','把手册里的装配顺序变成检查项', '需要信息时先查资料或文档，反复做同一件事时再考虑查找、安装或编写自己的技能。')
}
# Pictograms match the portfolio menu.
ICONS = {
 'mechanical':'M3 7l9-5 9 5v10l-9 5-9-5z M3 7l9 5 9-5 M12 12v10 M7.5 4.5l9 5v4',
 'pcb':'M3 3h18v18H3zM3 8h5v5h5v8M12 3v5h4M21 16h-4v-4M10 16v5',
 'robot':'M4 20h15M7 20l1-4h7l1 4M9 16L5 9m7 7L9 9m1-4l6-2 2 4-8 2M4 7a3 3 0 1 0 6 0 3 3 0 1 0-6 0M18 6l2 2-2 2m2-2 2 2',
 'research':'M9 2h6M10 2v7L4 19q-1 2 2 2h12q3 0 2-2L14 9V2M7 14h10M11 17h1',
 'create':'M4 20l2-6L18 2l4 4-12 12-6 2M15 5l4 4M6 14l4 4M13 21h8',
 'office':'M5 2h10l5 5v15H5zM14 2v6h6M9 12h7M9 16h7',
 'dev':'M7 6l-5 6 5 6M17 6l5 6-5 6M14 3l-4 18',
 'tools':'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 17h6M17 14v6'
}


def package(r):
    return r.get('package') or r['guideName']


def folder(r):
    parent = 'guides/'+r['area'] if r['kind']=='external' else '.agents/skills'
    return parent+'/'+package(r)


def load():
    html = (ROOT/'gallery.html').read_text('utf-8')
    data = json.loads(re.search(r'<script [^>]*id="skill-data"[^>]*>(.*?)</script>',html,re.S)[1])
    items = {r['id']:r for r in data['items']}
    with (HERE/'cases.tsv').open(encoding='utf8',newline='') as f:
        cases = list(csv.DictReader(f,delimiter='\t'))
    assert len(items)==len(data['items'])==len(cases)
    assert set(items)=={c['id'] for c in cases}
    assert set(data['areas'])==set(HIGHLIGHTS)
    for case in cases:
        r = items[case['id']]
        r['case'] = case
        dest = ROOT/folder(r)
        skill = (dest/'SKILL.md').read_text('utf-8-sig')
        name = re.search(r'^name:\s*(.*?)\s*$',skill,re.M)[1].strip('"').strip("'")
        assert package(r)==name, r['id']
        if r['kind']=='external':
            r['product'] = re.search(r'^3\. 输出([^。]+)',skill,re.M)[1]
        with zipfile.ZipFile(io.BytesIO(base64.b64decode(r.get('zip') or r['guideBody']))) as z:
            assert z.testzip() is None
            packed = z.read(name+'/SKILL.md').decode('utf-8-sig').replace('\r\n','\n')
            # Standalone CAD downloads point sibling links back to this repository.
            base = 'https://github.com/rcfansjohnnyliu/skills/blob/main/'+folder(r)+'/'
            canonical = re.sub(r'\]\((\.\./[^)]+)\)',lambda m: ']('+urljoin(base,m[1])+')',skill)
            assert packed in (skill,canonical),r['id']
        assert r['topic'] in data['areas'][r['area']]['topics']
    return data['areas'],items


def line(x,y,value,size=26,ink='#19283e',weight=500,align='start',width=910):
    units = sum(1 if east_asian_width(ch) in 'WFA' else .62 for ch in value)
    size = min(size,int(width/max(1,units)))
    assert size>=19, value
    return f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" font-weight="{weight}" fill="{ink}">{escape(value)}</text>'


def illustration(r):
    """Numeric comparisons share a zero baseline. Other pairs show states or a handoff."""
    c = r['case']
    a,b = c['value_a'], c['value_b']
    la,lb = c['label_a'],c['label_b']
    blue,grey='#154ed9','#4a607d'
    text = f"{la} {a}，{lb} {b}。{c['result']}。"
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 306" width="1000" height="306" role="img" aria-label="{escape(text)}">',
         f'<title>{escape(text)}</title>',
         '<defs><linearGradient id="bg" x2="1" y2="0.3"><stop stop-color="#f9fbff"/><stop offset="1" stop-color="#e8f2ff"/></linearGradient></defs>',
         '<rect x="1" y="1" width="998" height="304" rx="22" fill="url(#bg)" stroke="#d9e5f5"/>',
         '<g font-family="Segoe UI, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif">',
         f'<path d="{ICONS[r["area"]]}" transform="translate(39 24) scale(1.23)" fill="none" stroke="{blue}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>',
         line(84,48,r['title'],23,blue,600,width=750),
         line(957,47,'示例',21,grey,500,'end'),
         '<path stroke="#d0ddeb" d="M42 218H958"/>']
    if c['view']=='b':
        values = [float(re.match(r'[\d,.]+',v)[0].replace(',','')) for v in (a,b)]
        for i,(name,v,val,col) in enumerate(zip([la,lb],[a,b],values,['#6982a8',blue])):
            y = 101+i*65
            s += [line(43,y+9,name,24,grey,width=257),
                  f'<rect x="315" y="{y-10}" width="401" height="20" rx="8" fill="#dce6f4"/>',
                  f'<rect x="315" y="{y-10}" width="{401*val/max(values):.2f}" height="20" rx="8" fill="{col}"/>',
                  line(956,y+10,v,30,col,650,'end',224)]
    elif c['view']=='d':
        s.append('<path d="M500 82V187" stroke="#c7d6eb" stroke-width="2"/>')
        for x,l,v,col in [(44,la,a,'#203653'),(543,lb,b,blue)]:
            s += [line(x,111,l,24,grey,width=414),line(x,171,v,37,col,650,width=414)]
    else:
        assert c['view']=='f'
        s += ['<path d="M429 137H557m-14-14 14 14-14 14" stroke="#477adb" stroke-width="3" stroke-linecap="round" fill="none"/>']
        for x,l,v,col in [(215,la,a,'#203653'),(780,lb,b,blue)]:
            s += [line(x,110,l,24,grey,500,'middle',343),line(x,170,v,35,col,650,'middle',352)]
    s += [line(43,272,c['result'],29,'#142d55',650),'</g></svg>']
    svg = '\n'.join(s)
    ET.fromstring(svg)
    return svg

DELIVER = {
    'brief-to-ui':'支持双摇杆、姿态切换和关节读数的手机控制原型',
    'image-to-cad':'照片标尺、估计孔距、误差来源与补拍建议',
    'mesh-to-cad':'拟合几何、误差记录与待补测特征表',
    'measured-reconstruction':'按基准整理的尺寸证据表与尺寸链疑点',
    'design-intake':'文件版本索引、冲突记录和开工前的问题清单',
    'autonomous-research':'型号后缀、安装尺寸、页码和原厂资料入口',
    'mechanical-design-automation':'传动方案对照、估算前提与样机测量计划',
    'product-enclosure-design':'分壳方案、固定方式、走线与拆装检查表',
    'assembly-layout':'实例位置、姿态和优先复查的干涉零件对',
    'mechanical-cad-workflow':'变更范围、保护尺寸和原生文件复核计划',
    'parametric-part-design':'可编辑的零件定义、孔位约束和几何预期',
    'fusion-native-build':'原生建模作业、保存路径和重开后的尺寸记录',
    'solidworks-native-build':'零件与装配的引用关系、重开结果和未测项',
    'cad-geometry-validation':'按特征编号列出的基准、偏差与公差判定',
    'mechanical-verification':'外廓、体积与实例位姿的版本对照表',
    'review-and-delivery':'交付清单、过期待排除文件与验收缺口',
    'joint-actuator-sizing':'逐工况电机转速、所需扭矩和最小连续余量',
    'actuator-log-identification':'最佳时移、拟合系数与独立留出段误差',
    'legged-contact-review':'按腿和接触事件排列的时间差与匹配结果',
    'moveit-plan-triage':'分阶段规划场景、工件附着情况与首个可见失败',
    'control-robotics-engineering':'控制周期时间线与首个超预算阶段',
    'uav-px4-autopilot-engineering':'偏差放大的时间区间、相关状态与待查记录',
    'ros2-runtime-triage':'发布与订阅设置对照、超时周期和未知项',
    'lio-log-audit':'逐帧 IMU 覆盖范围、首尾缺口与内部空窗',
    'embedded-engineering':'按帧号对齐的队列深度、时延和中断位置',
    'sensor-instrumentation-engineering':'原始力、工具重力与补偿残差的分项核对',
    'robot-model-parity':'质量、质心、惯量和关节轴的逐项差异',
    'robot-rl-task-check':'重置环境、未选中环境与意外状态变化清单',
    'robot-rl-triage':'同一步数下的奖励与误差差值、数值异常位置',
    'robot-policy-parity':'观测、原始动作和关节目标的分层误差',
    'scientific-literature-research':'论文版本、复现代码和评测条件的可比性对照表',
    'original-story-studio':'短篇开篇、有声试读稿与线索揭晓时间对照',
    'systems-engineering-vv':'条款变化、影响范围与需要重新执行的验收项'
}


def thumbnail(r, prefix=''):
    key = LIVE.get(r['id'])
    file = 'media/'+key+'.png' if key else 'examples/'+r['id']+'.svg'
    return prefix+'docs/'+file


def article(r, items, area):
    sid, key = r['id'], package(r)
    c = r['case']
    own = r['kind'] != 'external'
    folder_path = ROOT/folder(r)
    local = (folder_path/'scripts/check.py').is_file()
    topic = area['topics'][r['topic']]['title']
    kind = LABELS[r['kind']]
    result = DELIVER[sid] if own else r['product']
    entry = (WEB+'library.html#' if own else CAT+'#')+sid
    action = '下载技能' if own else '下载指南'
    source = '查看技能说明' if own else '阅读指南原文'
    a = [f"[← {area['title']}](../../../docs/{r['area']}.md)　/　{topic}　·　[全部分类](../../../README.md)",
         '# '+r['task'],r['benefit'],
         f"**{kind}** · `{key}`　 [单项下载页]({entry}) · [{source}](SKILL.md)",
         f"| 先准备 | 可以得到 |\n| --- | --- |\n| {r['input']} | {result} |"]
    if not own:
        a.append(f"本包是中文操作指南。实际执行需要 `{r['name']}` 或对应的服务，下载包不含第三方软件、账号或使用权限。")
    elif r['kind']=='extension':
        a.append(f"从 `{r['name']}` 的个人扩展中单独整理，保留专题资料。安装这个版本不需要覆盖原插件。")
    alt = f"{c['label_a']} {c['value_a']}，{c['label_b']} {c['value_b']}。{c['result']}。"
    live = LIVE.get(sid)
    a.append('## '+(c['result'] if live else '样例运行结果' if local else '示例结果'))
    if live=='brief-to-ui':
        a.append(f'[打开手机地面站]({MOBILE}) · [下载离线演示](../../../docs/examples/brief-to-ui-demo.zip) · [查看演示代码](https://github.com/rcfansjohnnyliu/rcfansjohnnyliu.github.io/tree/main/demos/brief-to-ui)')
        a.append(f'[![左图为双摇杆操控，右图为正视下的关节读数](../../../docs/media/brief-to-ui.jpg)]({MOBILE})')
        a.append('我把车速、机身高度和转向放在双摇杆上方。点机身可以切换正视和前斜视，点月亮可以切换外观。左摇杆控制升降和转向，右摇杆控制前后和侧倾。电脑上可以使用 WASD、方向键和空格键。')
        a.append('解压离线演示后打开 `index.html`。在线与离线演示均用模拟读数和预渲染的外观图表示姿态，不向实车发送指令。')
    elif live:
        desc = {
            'cad':'把 80 mm 安装板加宽到 100 mm，横向孔距变为 84 mm',
            'robot':'在机器人演示中加重 20%，第二个工况超出连续扭矩上限 0.089 N·m',
            'pcb':'示例板上两条走线净距 0.12 mm，低于项目要求的 0.20 mm',
            'research':'原论文在平地测试，复现选择坡道，两次成功率不能直接比较'
        }[live]
        a.append(f"[![{desc}]({thumbnail(r,'../../../')})]({HUB}#example-{live})")
        a.append(f"[打开交互演示]({HUB}#example-{live}) · 示例数据。"+{
            'cad':'切换两种板宽，观察横向孔距。','robot':'上图加重 20%，下方脚本使用原负载。',
            'pcb':'切换两档净距查看判定。这里演示一条规则，完整设计需在 KiCad 内检查。',
            'research':'把坡道切换为平地，再比较两组记录。'}[live])
    else:
        a.append(f"![{alt}]({thumbnail(r,'../../../')})")
    if local:
        a += [r['demo'], c['interpretation']]
    else:
        a.append(c['interpretation'])
    how = ['## 亲手试一次',
           f"1. 在[单项下载页]({entry})选择「{action}」，解压并保留整个 `{key}` 文件夹。",
           f"2. 按[安装说明](../../../docs/start.md)放进项目的技能目录。重新打开项目，选择 `{key}`。",
           "3. 附上自己的材料，替换示例中的条件，再发送下面的请求。"]
    a.extend([how[0], '\n'.join(how[1:])])
    request = {
        'cad':'将 80 × 50 × 10 mm 电机安装板加宽至 100 mm，四个安装孔的孔心仍距相邻板边 8 mm。保留 Ø22 mm 中心孔和四个 Ø6 mm 通孔。给出新的横纵孔距和预期体积。',
        'robot':'按减速比 6、效率 90% 比较两个工况的扭矩余量。保持转速不变，把负载加重 20% 后重算，指出最先越界的点和还缺的热验证数据。',
        'pcb':'按项目的 0.20 mm 最小净距检查板上的相邻走线。给出网络名、位置、实际净距和差额。把 0.12 mm 调整到 0.24 mm 后还要检查什么？若没有执行 DRC，请注明。',
        'research':'论文在平地试验 100 次，成功 94 次。复现组在坡道成功 78 次，平地成功 92 次，每组均试验 100 次。先列出要对齐的条件，再选择可以比较的结果，说明差多少个百分点。'
    }.get(live,r['prompt'])
    a.append('> '+request.replace('\n','\n> '))
    if local:
        cmd = 'python -B scripts/check.py references/example.json'
        a += ['## 复现仓库里的样例',
              '进入解压后的技能文件夹，用 Python 运行自带的合成数据。脚本只做离线分析，不连接硬件。',
              f"```sh\n{cmd}\n```",
              '[样例数据](references/example.json) · [输入字段与判据](references/check.md) · [检查脚本](scripts/check.py)']
    if not own:
        access = r['access'].replace('下方通过 nature-writing 调用。','通过 nature-writing 调用。')
        a.extend(['## 工具与来源',access])
        if r.get('link'):
            a.append(f"[{r.get('repo') or '原项目说明'}]({r['link']})" + (f" · [原项目 ZIP]({r['archive']})" if r.get('archive') else ''))
    if r.get('runtime'):
        a.append('运行建模命令需另行配置 [CAD Engineering Agent](../../../README_M2.md)。原生作业还需要对应的 Fusion 或 SOLIDWORKS 环境，几何预期应与重开文件后的实测结果分开记录。')
    if own and not local:
        refs = sorted((folder_path/'references').glob('*.md'))
        if refs:
            links = ' · '.join(f'[{f.stem}](references/{f.name})' for f in refs[:4])
            a.append('**随包资料**　'+links+(' · [全部资料](references/)' if len(refs)>4 else ''))
    if r.get('loco'):
        a.append(f'机器人相关选题参考 [LocoWiki]({LOCO})。')
    others = [x for x in items.values() if x['area']==r['area'] and x['id']!=sid]
    others.sort(key=lambda x:x['topic']!=r['topic'])
    more = ' · '.join(f"[{x['task']}](../../../{folder(x)}/README.md)" for x in others[:2])
    a.append('---')
    a.append(f"[← 返回{area['title']}](../../../docs/{r['area']}.md)　·　"+more)
    return '\n\n'.join(a)

def listing(rows,prefix):
    table = ['| 想做什么 | 可以得到什么 | 类型 |', '| --- | --- | --- |']
    for r in rows:
        target = prefix+folder(r)+'/README.md'
        desc = DELIVER.get(r['id']) or r['product']
        table.append(f"| [{r['task']}]({target}) | {desc} | {LABELS[r['kind']]} |")
    return '\n'.join(table)


def category(area, key, items):
    sid,title,desc = HIGHLIGHTS[key]
    r = items[sid]
    rows = [x for x in items.values() if x['area']==key]
    target = '../'+folder(r)+'/README.md'
    name = area['title']
    a = [f'[← 所有分类](../README.md) · [个人作品](portfolio.md) · [安装说明](start.md)',
         '# '+name, desc,
         f"**{len(rows)} 项**　 [按关键词查找]({CAT}#{key})　·　[{title}]({target})",
         f"[![{title}]({thumbnail(r,'../')})]({target})"]
    for tag,topic in area['topics'].items():
        part = [r for r in rows if r['topic']==tag]
        if part:
            a += ['## '+topic['title'],listing(part,'../')]
    a.append('[← 返回仓库首页](../README.md) · [完整清单](../DIRECTORY.md)')
    return '\n\n'.join(a)


def outputs():
    areas,items = load()
    for r in items.values():
        if r['id'] not in LIVE:
            yield thumbnail(r),illustration(r)
        yield folder(r)+'/README.md',article(r,items,areas[r['area']])
    complete = ['# 按需求浏览',
        f"[← 仓库首页](README.md) · [只看个人作品](docs/portfolio.md) · [网页搜索]({CAT}) · [安装说明](docs/start.md)",
        '点击任务名称打开图文说明，其中包括需要准备的材料、示例结果、使用请求和获取入口。']
    portfolio = ['[← 仓库首页](../README.md) · [全部条目](../DIRECTORY.md) · [安装说明](start.md)',
        '# 我的 AI 工作流',
        '我把自己开发的技能和在已有工具上扩展的专题分开列出。第三方原版工具的使用指南收在[完整清单](../DIRECTORY.md)中。',
        f'[在个人主页按任务搜索]({WEB}library.html) · [English portfolio]({WEB}library-en.html)']
    for kind,description in [('self','从工作中整理出的步骤、检查表和离线脚本。'),('extension','从 codex-engineering 的个人扩展中独立整理的专题。各项保留原插件名称和单独的安装名。')]:
        rows = [r for r in items.values() if r['kind']==kind]
        portfolio += [f"## {len(rows)} 项{LABELS[kind]}",description]
        for k,area in areas.items():
            part = [r for r in rows if r['area']==k]
            if part:
                portfolio += ['### '+area['title'],listing(part,'../')]
    yield 'docs/portfolio.md','\n\n'.join(portfolio)
    for key,area in areas.items():
        yield 'docs/'+key+'.md',category(area,key,items)
        complete += ['## '+area['title'],f"[查看本类示例](docs/{key}.md) · [在线浏览]({CAT}#{key})"]
        for tag,topic in area['topics'].items():
            rows = [r for r in items.values() if r['area']==key and r['topic']==tag]
            if rows:
                complete += ['### '+topic['title'],listing(rows,'')]
    yield 'DIRECTORY.md','\n\n'.join(complete)
    yield 'README.md',homepage(areas,items)


def homepage(areas,items):
    counts = Counter(r['kind'] for r in items.values())
    a = [f'[![Zheng Liu 的 AI 工作流](docs/media/cover.png)]({HUB})',
         '做一台轮腿机器人，要看懂零件图、选对关节电机、检查电路板，还要从日志里找到动作异常的原因。我把这些反复用到的步骤、检查表和脚本整理成了 AI 技能，也收录了科研、写作和软件开发中常用的工具指南。',
         f"这里有我自建的 **{counts['self']} 项技能**、二次开发的 **{counts['extension']} 项扩展**，以及 **{counts['external']} 份第三方工具指南**。技能可以放进 Codex、Claude Code 等助手的项目目录。第三方指南提供使用方法和原工具入口，实际操作仍需要对应软件或服务。",
         f"[浏览个人作品](docs/portfolio.md)　·　[搜索全部 {len(items)} 项]({CAT})　·　[安装与试用](docs/start.md)　·　[English]({WEB}workflows-en.html)",
         '## 简绘 UI · 轮足机器人手机地面站',
         '给轮足机器人做手机控制时，我想边转弯边看清两条腿的变化。我把这次设计中选视角、排读数和验证双指操作的方法，整理成了 `brief-to-ui`。',
         f'[![简绘 UI 手机地面站操控页与状态页](docs/media/brief-to-ui.png)]({MOBILE})',
         f'[试用双摇杆]({MOBILE})　·　[查看技能与案例](.agents/skills/brief-to-ui/README.md)　·　[下载技能]({WEB}library.html#brief-to-ui)　·　[离线演示](docs/examples/brief-to-ui-demo.zip)',
         '## 再看四个例子',
         '点图可以打开个人主页上的交互演示，点标题可以留在 GitHub 查看步骤和示例数据。']
    pairs = [('机械设计 · 改板宽，孔距怎么变？','机器人 · 加重后电机会过载吗？'),
             ('PCB · 两条线挨得太近了吗？','科研 · 两次实验可以直接比吗？')]
    ids = list(LIVE)
    for n,pair in enumerate(pairs):
        titles,images = [],[]
        for j,desc in enumerate(pair):
            sid = ids[2*n+j]
            r = items[sid]
            titles.append(f'[{desc}]({folder(r)}/README.md)')
            images.append(f'[![{desc}]({thumbnail(r)})]({HUB}#example-{LIVE[sid]})')
        a.append('| '+' | '.join(titles)+' |\n| --- | --- |\n| '+' | '.join(images)+' |')
    a += ['## 按手头的任务找技能']
    summaries = {
        'mechanical':'估算照片里的孔距、建参数化零件、检查装配与交付文件',
        'pcb':'查数据手册、核对封装和贴片清单、检查走线间距',
        'robot':'算电机余量、排查消息延迟、对照仿真与实机动作',
        'research':'检索文献、设计对照、核对论文数字、准备审稿回复',
        'create':'把故事改成试读稿、制作海报、设计可操作页面',
        'office':'提取 PDF 表格、制作工作簿、整理报告与团队资料',
        'dev':'梳理需求、复现故障、检查代码与发布流程',
        'tools':'追溯资料出处、比较插件、把重复工作做成新技能'}
    table = ['| 分类 | 适合的任务 | 数量 |','| --- | --- | ---: |']
    for k,v in areas.items():
        count = sum(x['area']==k for x in items.values())
        table.append(f"| [{v['title']}](docs/{k}.md) | {summaries[k]} | {count} |")
    a += ['\n'.join(table), '## 第一次使用',
        '1. 打开一项技能的图文说明，先看准备材料和结果示例。\n2. 从单项下载页获取 ZIP。解压后按[助手安装说明](docs/start.md)放好整个文件夹。\n3. 重新打开项目，选择该技能，把示例请求里的参数换成你的数据。',
        f'想在本机先跑一次？[关节电机选型]({folder(items["joint-actuator-sizing"])}/README.md)附带合成数据和 Python 脚本。建模任务另有 [CAD Engineering Agent](README_M2.md)，可以先验证随附的零件和装配。',
        '## 目录与下载',
        f'[完整清单](DIRECTORY.md) · [离线目录](https://raw.githubusercontent.com/rcfansjohnnyliu/skills/main/gallery.html) · [整个仓库 ZIP](https://github.com/rcfansjohnnyliu/skills/archive/refs/heads/main.zip) · [个人主页]({WEB})',
        f'技能源文件在 [.agents/skills](.agents/skills/)，独立的中文任务指南在 [guides](guides/)。机器人选题参考 [LocoWiki]({LOCO})。各项第三方工具保留原作者或提供方信息，使用时请查阅对应许可。']
    return '\n\n'.join(a)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='Compare generated files without rewriting them')
    args = parser.parse_args()
    changed = []
    for rel,body in outputs():
        path = ROOT/rel
        clean = '\n'.join(line.rstrip() for line in body.strip().splitlines())+'\n'
        if not path.exists() or path.read_text(encoding='utf8')!=clean:
            changed.append(rel)
            if not args.check:
                path.parent.mkdir(exist_ok=True,parents=True)
                path.write_text(clean,encoding='utf8',newline='\n')
    if args.check and changed:
        raise SystemExit('Out of date: '+', '.join(changed))
    print('Updated',len(changed),'files')
