#!/usr/bin/env python3
"""
瀚高周报 HTML 生成器
读取 w{week}_data.json，使用 assets/template.html 的结构生成周报。
用法：python generate_html.py <wXX_data.json> <输出文件.html> [--week WXX] [--start MMDD] [--end MMDD]
"""

import json, sys, os
from datetime import date

def color_palette(n):
    base = ['#1a73e8','#34a853','#fbbc04','#ea4335','#ff6d00','#46bdc6','#7b1fa2','#c62828','#4e342e','#558b2f','#00695c','#4527a0','#bf360c','#283593','#ad1457']
    return (base * (n // len(base) + 1))[:n]

def classify_work_type(text):
    c = text.lower()
    if any(k in c for k in ['触发器','trigger','存储过程','匿名块']): return 'SQL/应用适配'
    if any(k in c for k in ['故障','只读','磁盘','报错','重启','卡住']): return '故障处理'
    if any(k in c for k in ['迁移','导入','导出','恢复','mysql']): return '数据库迁移'
    if any(k in c for k in ['安装','部署','配置','备份','集群','docker','hghac']): return '安装配置/运维'
    if any(k in c for k in ['授权','license','许可']): return '授权/商务'
    if any(k in c for k in ['驱动','jdbc','npgsql','连接','navicat','libpq']): return '驱动/连接'
    return '技术沟通/其他'

def classify_product(project):
    p = project.lower()
    if '部门' in project: return '部门/内部'
    if 'hg9' in p: return 'V9'
    if 'hg457' in p: return 'V4.5.7'
    return 'V4.5'

def main():
    if len(sys.argv) < 3:
        print("用法：python generate_html.py <data.json> <output.html> [--week WXX]")
        sys.exit(1)

    data_file = sys.argv[1]
    output_file = sys.argv[2]

    week = "W??"
    date_start = "????"
    date_end = "????"
    for i, a in enumerate(sys.argv):
        if a == '--week' and i+1 < len(sys.argv): week = sys.argv[i+1]
        elif a == '--start' and i+1 < len(sys.argv): date_start = sys.argv[i+1]
        elif a == '--end' and i+1 < len(sys.argv): date_end = sys.argv[i+1]

    with open(data_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    records = data['records']
    total = data['total']

    # Group by project
    proj_data = {}
    daily = {}
    for r in records:
        p = r['project']
        if p not in proj_data:
            proj_data[p] = {'hours': 0, 'bsc': set(), 'items': []}
        proj_data[p]['hours'] += r['hours']
        if r['bsc'] and r['bsc'] != '-':
            proj_data[p]['bsc'].add(r['bsc'])
        proj_data[p]['items'].append(r)
        d = r['date']
        daily[d] = daily.get(d, 0) + r['hours']

    sorted_proj = sorted(proj_data.items(), key=lambda x: -x[1]['hours'])
    top3 = sorted_proj[:3]

    # Work type breakdown
    wt = {}
    for r in records:
        t = classify_work_type(r['content'])
        wt[t] = wt.get(t, 0) + r['hours']

    # Product breakdown
    prod = {}
    for r in records:
        v = classify_product(r['project'])
        prod[v] = prod.get(v, 0) + r['hours']

    # Generate table rows
    table_rows = ""
    for pname, pinfo in sorted_proj:
        h = pinfo['hours']
        pct = h / total * 100
        bar_w = max(3, int(pct * 6))
        bsc_str = ','.join(pinfo['bsc']) if pinfo['bsc'] else '-'
        bsc_tags = ''.join(f'<span class="tag tag-review">{b}</span>' for b in pinfo['bsc'])
        if not bsc_tags: bsc_tags = '-'

        # Generate content summary from items
        summary_parts = []
        for item in pinfo['items'][:3]:
            c = item['content'].replace('\n', ' ').strip()
            # Extract first meaningful line
            for line in c.split('。'):
                line = line.strip()
                if len(line) > 10 and '月' in line[:20]:
                    parts = line.split('，')
                    for part in parts[1:]:
                        if len(part) > 6:
                            summary_parts.append(part.strip()[:80])
                            break
                    break
            else:
                if len(c) > 10:
                    summary_parts.append(c[:80])

        summary = '；'.join(summary_parts[:2]) if summary_parts else '（详见工作记录）'
        if not summary or len(summary) < 3:
            summary = pinfo['items'][0]['content'].replace('\n',' ')[:100]

        short_name = pname
        if len(short_name) > 20:
            short_name = short_name[:18] + '…'

        table_rows += f"""      <tr>
        <td>{short_name}</td><td><b>{h:.1f}h</b></td>
        <td><div class="bar-bg" style="width:{bar_w}px"></div><span class="pct">{pct:.1f}%</span></td>
        <td>{bsc_tags}</td><td>{summary}</td></tr>
"""

    # Chart data
    chart_labels = [p[0][:12] for p in sorted_proj[:8]]
    chart_data = [p[1]['hours'] for p in sorted_proj[:8]]
    if len(sorted_proj) > 8:
        other = sum(p[1]['hours'] for p in sorted_proj[8:])
        chart_labels.append('其他')
        chart_data.append(other)

    wt_labels = [k for k, v in sorted(wt.items(), key=lambda x: -x[1])]
    wt_data = [v for k, v in sorted(wt.items(), key=lambda x: -x[1])]

    prod_labels = [k for k, v in sorted(prod.items(), key=lambda x: -x[1])]
    prod_data = [v for k, v in sorted(prod.items(), key=lambda x: -x[1])]

    daily_labels = [k[-5:] for k in sorted(daily.keys())]
    daily_data = [v for k, v in sorted(daily.items())]

    colors = color_palette(len(chart_labels))
    wt_colors = ['#1a73e8','#34a853','#fbbc04','#ea4335','#7b1fa2','#ff6d00','#46bdc6','#888']
    prod_colors = ['#1a73e8','#34a853','#ea4335','#888','#ff6d00','#7b1fa2']

    # Top3 content cards
    top3_cards = ""
    medals = ['🥇','🥈','🥉']
    for idx, (pname, pinfo) in enumerate(top3):
        h = pinfo['hours']
        pct = h / total * 100
        items_html = ""
        for item in pinfo['items']:
            c = item['content'].replace('\n', ' ')
            if len(c) > 100:
                c = c[:97] + '...'
            items_html += f'<div class="item">{c}</div>\n'
        top3_cards += f"""  <div class="content-card">
    <h4>{medals[idx]} {pname[:20]}</h4>
    <div class="hours-tag">{h:.1f}h · {pct:.1f}%</div>
    {items_html}  </div>
"""

    # 下周待办（从 todos 字段去重聚合）
    todo_items = []
    seen = set()
    for r in records:
        t = r.get('todo', '')
        p = r['project']
        key = (p, t[:60])
        if t and key not in seen:
            seen.add(key)
            short_proj = p[:18] + ('…' if len(p) > 18 else '')
            todo_items.append((short_proj, t))

    todo_html = ""
    for proj, todo in todo_items:
        # 拆行（按 1、2、 编号或换行）
        todo_clean = todo.replace('\n', ' ')
        if len(todo_clean) > 120:
            todo_clean = todo_clean[:117] + '...'
        todo_html += f'  <div class="todo-item"><span class="proj">{proj}</span><span class="desc">{todo_clean}</span></div>\n'
    if not todo_html:
        todo_html = '  <div class="todo-item"><span class="proj">本周无待办</span><span class="desc">请手动补充</span></div>\n'

    # Generate HTML
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>瀚高周报 {date_start}-{date_end}</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:'Microsoft YaHei','PingFang SC',sans-serif;background:#f0f2f5;color:#333;padding:20px}}
.container{{max-width:1400px;margin:0 auto}}
.header{{background:linear-gradient(135deg,#1a73e8,#0d47a1);color:#fff;padding:28px 32px;border-radius:12px;margin-bottom:20px}}
.header h1{{font-size:26px;margin-bottom:6px}}
.header .meta{{opacity:.85;font-size:14px}}
.kpi-row{{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:20px}}
.kpi-card{{background:#fff;border-radius:12px;padding:20px;box-shadow:0 1px 3px rgba(0,0,0,.08);text-align:center}}
.kpi-card .num{{font-size:36px;font-weight:700;color:#1a73e8}}
.kpi-card .label{{font-size:13px;color:#888;margin-top:4px}}
.charts-row{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:20px}}
.chart-card{{background:#fff;border-radius:12px;padding:20px;box-shadow:0 1px 3px rgba(0,0,0,.08)}}
.chart-card h3{{font-size:15px;color:#444;margin-bottom:12px;padding-bottom:8px;border-bottom:2px solid #1a73e8;display:inline-block}}
.chart-wrap{{position:relative;height:260px}}
.chart-wrap canvas{{max-height:260px}}
.content-cards{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;margin-bottom:20px}}
.content-card{{background:#fff;border-radius:12px;padding:18px;box-shadow:0 1px 3px rgba(0,0,0,.08)}}
.content-card h4{{font-size:14px;color:#1a73e8;margin-bottom:8px}}
.content-card .hours-tag{{display:inline-block;background:#1a73e8;color:#fff;font-size:11px;padding:2px 8px;border-radius:10px;margin-bottom:8px}}
.content-card .item{{font-size:12px;color:#555;margin-bottom:4px;padding-left:8px;border-left:2px solid #e0e0e0}}
.table-card{{background:#fff;border-radius:12px;padding:20px;box-shadow:0 1px 3px rgba(0,0,0,.08);margin-bottom:20px}}
.table-card h3{{font-size:15px;color:#444;margin-bottom:12px}}
table{{width:100%;border-collapse:collapse;font-size:13px}}
th{{background:#f5f7fa;color:#555;font-weight:600;padding:10px 8px;text-align:left;border-bottom:2px solid #e0e0e0}}
td{{padding:8px;border-bottom:1px solid #eee;vertical-align:top}}
tr:hover{{background:#fafbfc}}
.bar-bg{{display:inline-block;height:18px;background:linear-gradient(90deg,#1a73e8,#4fc3f7);border-radius:3px;min-width:3px}}
.pct{{font-size:12px;color:#888;margin-left:6px}}
.tag{{display:inline-block;padding:1px 6px;border-radius:3px;font-size:11px;margin:1px}}
.tag-review{{background:#e3f2fd;color:#1565c0}}
.todo-card{{background:#fff;border-radius:12px;padding:20px;box-shadow:0 1px 3px rgba(0,0,0,.08);margin-bottom:20px}}
.todo-card h3{{font-size:15px;color:#444;margin-bottom:12px}}
.todo-item{{padding:8px 0;border-bottom:1px solid #f0f0f0;font-size:13px}}
.todo-item:last-child{{border:none}}
.todo-item .proj{{font-weight:600;color:#333}}
.todo-item .desc{{color:#666;margin-left:8px}}
@media print{{body{{background:#fff}}}}
</style>
</head>
<body>
<div class="container">

<div class="header">
  <h1>瀚高周报 {week}（{date_start} - {date_end}）</h1>
  <div class="meta">数据来源：OneDrive 瀚高周报.xlsx · 生成时间：{date.today()}</div>
</div>

<div class="kpi-row">
  <div class="kpi-card"><div class="num">{total:.1f}h</div><div class="label">总工时（日均 {total/len(daily):.1f}h）</div></div>
  <div class="kpi-card"><div class="num">{len(sorted_proj)}</div><div class="label">参与项目</div></div>
  <div class="kpi-card"><div class="num">{len(records)}</div><div class="label">工作记录</div></div>
  <div class="kpi-card"><div class="num">{len(daily)}</div><div class="label">工作日</div></div>
</div>

<div class="charts-row">
  <div class="chart-card">
    <h3>📊 项目工时占比</h3>
    <div class="chart-wrap"><canvas id="chartProject"></canvas></div>
  </div>
  <div class="chart-card">
    <h3>🔧 工作类型分布</h3>
    <div class="chart-wrap"><canvas id="chartWorkType"></canvas></div>
  </div>
</div>

<div class="charts-row">
  <div class="chart-card">
    <h3>💿 产品版本分布</h3>
    <div class="chart-wrap"><canvas id="chartVersion"></canvas></div>
  </div>
  <div class="chart-card">
    <h3>📈 每日工时</h3>
    <div class="chart-wrap"><canvas id="chartDaily"></canvas></div>
  </div>
</div>

<div class="content-cards">
{top3_cards}</div>

<div class="table-card">
  <h3>📋 全部项目工时明细</h3>
  <table>
    <thead><tr><th>项目</th><th style="width:70px">工时</th><th style="width:105px">占比</th><th style="width:70px">BSC</th><th>主要内容</th></tr></thead>
    <tbody>
{table_rows}    </tbody>
  </table>
</div>

<div class="todo-card">
  <h3>📌 下周待办</h3>
{todo_html}</div>

</div>

<script>
var colors={json.dumps(colors)};
var wtColors={json.dumps(wt_colors)};
var prodColors={json.dumps(prod_colors)};

new Chart(document.getElementById('chartProject'),{{type:'doughnut',
  data:{{labels:{json.dumps(chart_labels)},datasets:[{{data:{json.dumps(chart_data)},backgroundColor:colors}}]}},
  options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{position:'right',labels:{{font:{{size:11}},padding:8}}}}}}}}
}});

new Chart(document.getElementById('chartWorkType'),{{type:'doughnut',
  data:{{labels:{json.dumps(wt_labels)},datasets:[{{data:{json.dumps(wt_data)},backgroundColor:wtColors}}]}},
  options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{position:'right',labels:{{font:{{size:11}},padding:8}}}}}}}}
}});

new Chart(document.getElementById('chartVersion'),{{type:'doughnut',
  data:{{labels:{json.dumps(prod_labels)},datasets:[{{data:{json.dumps(prod_data)},backgroundColor:prodColors}}]}},
  options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{position:'right',labels:{{font:{{size:11}},padding:8}}}}}}}}
}});

new Chart(document.getElementById('chartDaily'),{{type:'bar',
  data:{{labels:{json.dumps(daily_labels)},datasets:[{{label:'工时',data:{json.dumps(daily_data)},backgroundColor:'#1a73e8',borderRadius:6}}]}},
  options:{{responsive:true,maintainAspectRatio:false,scales:{{y:{{beginAtZero:true,max:12,ticks:{{callback:function(v){{return v+'h'}}}}}}}},plugins:{{legend:{{display:false}}}}}}
}});
</script>
</body>
</html>
"""

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"✅ 周报已生成: {output_file}")
    print(f"   总工时: {total:.1f}h | 项目: {len(sorted_proj)} | 记录: {len(records)}")

if __name__ == '__main__':
    main()
