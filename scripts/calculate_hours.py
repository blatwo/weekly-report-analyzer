#!/usr/bin/env python3
"""
Calculate hour statistics from 瀚高周报.xlsx
Usage: python calculate_hours.py [excel_path]
"""

import pandas as pd
import sys


def calculate_hours(excel_path='瀚高周报.xlsx'):
    """Calculate various hour statistics."""
    
    # Read data
    df = pd.read_excel(excel_path, sheet_name='当前')
    
    print("=" * 60)
    print("工时统计分析")
    print("=" * 60)
    print()
    
    # Basic statistics
    total_hours = df['工时'].sum()
    avg_hours_per_day = df.groupby('日期')['工时'].sum().mean()
    max_hours_day = df.groupby('日期')['工时'].sum().max()
    min_hours_day = df.groupby('日期')['工时'].sum().min()
    
    print(f"📊 基础统计")
    print(f"   总工时: {total_hours:.1f} 小时")
    print(f"   工作天数: {df['日期'].nunique()} 天")
    print(f"   日均工时: {avg_hours_per_day:.1f} 小时")
    print(f"   最高单日: {max_hours_day:.1f} 小时")
    print(f"   最低单日: {min_hours_day:.1f} 小时")
    print()
    
    # Daily breakdown
    print(f"📅 每日工时分布")
    daily_hours = df.groupby('日期')['工时'].sum().sort_index()
    for date, hours in daily_hours.items():
        bar = '█' * int(hours / 2)
        print(f"   {date.strftime('%m-%d')}: {hours:5.1f}h {bar}")
    print()
    
    # Top projects
    print(f"🏆 项目工时 Top 10")
    project_hours = df.groupby('项目')['工时'].sum().sort_values(ascending=False).head(10)
    for idx, (project, hours) in enumerate(project_hours.items(), 1):
        percentage = hours / total_hours * 100
        project_short = project[:40] + '...' if len(project) > 40 else project
        print(f"   {idx:2d}. {project_short}")
        print(f"       工时: {hours:.1f}h ({percentage:.1f}%)")
    print()
    
    # By importance/urgency
    print(f"📌 按重要程度分布")
    important_hours = df[df['重要'] == '重要']['工时'].sum()
    not_important_hours = df[df['重要'] == '不重要']['工时'].sum()
    print(f"   重要: {important_hours:.1f}h ({important_hours/total_hours*100:.1f}%)")
    print(f"   不重要: {not_important_hours:.1f}h ({not_important_hours/total_hours*100:.1f}%)")
    print()
    
    print(f"⏰ 按紧急程度分布")
    urgent_hours = df[df['紧急'] == '紧急']['工时'].sum()
    not_urgent_hours = df[df['紧急'] == '不紧急']['工时'].sum()
    print(f"   紧急: {urgent_hours:.1f}h ({urgent_hours/total_hours*100:.1f}%)")
    print(f"   不紧急: {not_urgent_hours:.1f}h ({not_urgent_hours/total_hours*100:.1f}%)")
    print()
    
    # By status
    print(f"📋 按状态分布")
    status_hours = df.groupby('状态')['工时'].sum().sort_values(ascending=False)
    for status, hours in status_hours.items():
        if pd.notna(status):
            print(f"   {status}: {hours:.1f}h ({hours/total_hours*100:.1f}%)")
    print()
    
    # BSC statistics
    print(f"📝 BSC任务统计")
    bsc_hours = df[df['BSC'].notna() & (df['BSC'] != '-')].groupby('BSC')['工时'].sum()
    if len(bsc_hours) > 0:
        for bsc_type, hours in bsc_hours.sort_values(ascending=False).items():
            print(f"   {bsc_type}: {hours:.1f}h ({hours/total_hours*100:.1f}%)")
    else:
        print("   无BSC标记任务")
    print()
    
    # Work method
    print(f"🔧 按工作方式分布")
    method_hours = df.groupby('方式')['工时'].sum().sort_values(ascending=False)
    for method, hours in method_hours.items():
        if pd.notna(method):
            print(f"   {method}: {hours:.1f}h ({hours/total_hours*100:.1f}%)")


if __name__ == '__main__':
    excel_path = sys.argv[1] if len(sys.argv) > 1 else '瀚高周报.xlsx'
    calculate_hours(excel_path)
