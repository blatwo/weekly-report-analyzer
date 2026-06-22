#!/usr/bin/env python3
"""
Generate weekly report from 瀚高周报.xlsx
Usage: python generate_weekly_report.py [excel_path] [output_path]
"""

import pandas as pd
import sys
from datetime import datetime


def generate_weekly_report(excel_path='瀚高周报.xlsx', output_path=None):
    """Generate weekly report from Excel data."""
    
    # Read current week's data
    df = pd.read_excel(excel_path, sheet_name='当前')
    
    # Calculate statistics
    total_hours = df['工时'].sum()
    
    # Group by project
    project_stats = df.groupby('项目').agg({
        '工时': 'sum',
        '内容': lambda x: '\n'.join([str(i) for i in x if pd.notna(i)]),
        'BSC': lambda x: x.dropna().iloc[0] if len(x.dropna()) > 0 else '-',
        '状态': lambda x: x.dropna().iloc[0] if len(x.dropna()) > 0 else '-'
    }).reset_index()
    
    # Sort by hours descending
    project_stats = project_stats.sort_values('工时', ascending=False)
    
    # Extract BSC materials
    bsc_articles = df[df['BSC'].isin(['文章1', '文章2'])]
    
    # Generate report
    report = []
    report.append("# 本周工作汇总\n")
    report.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
    report.append(f"**总工时**: {total_hours} 小时\n")
    report.append(f"**项目数量**: {len(project_stats)} 个\n\n")
    
    # Project statistics table
    report.append("## 📊 项目工时统计\n\n")
    report.append("| 排名 | 项目 | 工时 | 占比 | 状态 |\n")
    report.append("|:---:|------|:---:|------|------|\n")
    
    for idx, (_, row) in enumerate(project_stats.iterrows(), 1):
        percentage = f"{row['工时']/total_hours*100:.1f}%"
        project_name = row['项目'][:40] + '...' if len(str(row['项目'])) > 40 else row['项目']
        report.append(f"| {idx} | {project_name} | {row['工时']}h | {percentage} | {row['状态']} |\n")
    
    # Top 5 details
    report.append("\n## 🔥 Top 5 重点工作\n\n")
    for idx, (_, row) in enumerate(project_stats.head(5).iterrows(), 1):
        report.append(f"### {idx}. {row['项目']} ({row['工时']}小时)\n\n")
        report.append(f"**状态**: {row['状态']}  \n")
        report.append(f"**BSC**: {row['BSC']}  \n\n")
        report.append(f"**工作内容**:\n{row['内容'][:500]}...\n\n")
        report.append("---\n\n")
    
    # BSC materials
    if len(bsc_articles) > 0:
        report.append("\n## 📝 BSC素材汇总\n\n")
        report.append("| 项目 | BSC类型 | 工时 | 建议文章主题 |\n")
        report.append("|------|---------|------|-------------|\n")
        
        for _, row in bsc_articles.iterrows():
            content_summary = str(row['内容'])[:50] + '...' if len(str(row['内容'])) > 50 else str(row['内容'])
            report.append(f"| {row['项目'][:30]}... | {row['BSC']} | {row['工时']}h | {content_summary} |\n")
    
    # Write output
    output_content = ''.join(report)
    
    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(output_content)
        print(f"Report saved to: {output_path}")
    else:
        print(output_content)
    
    return output_content


if __name__ == '__main__':
    excel_path = sys.argv[1] if len(sys.argv) > 1 else '瀚高周报.xlsx'
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    generate_weekly_report(excel_path, output_path)
