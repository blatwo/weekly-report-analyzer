#!/usr/bin/env python3
"""
Extract BSC article materials from 瀚高周报.xlsx
Usage: python extract_bsc_materials.py [excel_path]
"""

import pandas as pd
import sys


def extract_bsc_materials(excel_path='瀚高周报.xlsx'):
    """Extract BSC article candidates from Excel data."""
    
    # Read data
    df = pd.read_excel(excel_path, sheet_name='当前')
    
    # Filter BSC articles
    bsc_articles = df[df['BSC'].isin(['文章1', '文章2'])]
    
    if len(bsc_articles) == 0:
        print("No BSC article materials found.")
        return
    
    print("=" * 80)
    print("BSC 文章素材汇总")
    print("=" * 80)
    print()
    
    # Group by project
    for project_name in bsc_articles['项目'].unique():
        project_data = bsc_articles[bsc_articles['项目'] == project_name]
        total_hours = project_data['工时'].sum()
        bsc_type = project_data['BSC'].iloc[0]
        
        print(f"\n📌 项目: {project_name}")
        print(f"   BSC类型: {bsc_type}")
        print(f"   累计工时: {total_hours} 小时")
        print(f"   记录条数: {len(project_data)} 条")
        print()
        
        # List all records
        for idx, (_, row) in enumerate(project_data.iterrows(), 1):
            print(f"   [{idx}] 日期: {row['日期']}, 工时: {row['工时']}h")
            content = str(row['内容'])[:200] + '...' if len(str(row['内容'])) > 200 else str(row['内容'])
            print(f"       内容: {content}")
            print()
        
        # Suggest article title
        print(f"   💡 建议文章方向:")
        
        # Extract keywords from content
        all_content = ' '.join([str(c) for c in project_data['内容'] if pd.notna(c)])
        
        # Simple keyword extraction
        keywords = []
        if '迁移' in all_content:
            keywords.append('数据库迁移')
        if '存储过程' in all_content:
            keywords.append('存储过程迁移')
        if '类型转换' in all_content or 'char' in all_content:
            keywords.append('数据类型转换')
        if '磁盘' in all_content or '临时文件' in all_content:
            keywords.append('磁盘空间管理')
        if '授权' in all_content:
            keywords.append('授权管理')
        if 'docker' in all_content.lower():
            keywords.append('容器化部署')
        if '兼容' in all_content:
            keywords.append('兼容性适配')
            
        if keywords:
            print(f"       - {'/'.join(keywords)}实践案例")
            print(f"       - {'/'.join(keywords)}问题排查与解决")
        else:
            print(f"       - 技术支持案例总结")
        
        print("\n" + "-" * 80)
    
    # Summary
    print(f"\n📊 汇总统计")
    print(f"   文章素材项目数: {len(bsc_articles['项目'].unique())}")
    print(f"   总记录数: {len(bsc_articles)}")
    print(f"   总工时: {bsc_articles['工时'].sum()} 小时")
    print()
    
    # Count by BSC type
    type_count = bsc_articles['BSC'].value_counts()
    print("   按类型分布:")
    for bsc_type, count in type_count.items():
        hours = bsc_articles[bsc_articles['BSC'] == bsc_type]['工时'].sum()
        print(f"      {bsc_type}: {count}条记录, {hours}小时")


if __name__ == '__main__':
    excel_path = sys.argv[1] if len(sys.argv) > 1 else '瀚高周报.xlsx'
    extract_bsc_materials(excel_path)
