---
name: weekly-report-analyzer
description: This skill should be used when the user needs to analyze weekly work report data from the "瀚高周报.xlsx" Excel file. It provides automated tools for generating weekly summaries via OneDrive Maton API, generating HTML reports with Chart.js charts, and searching historical work records across multiple year sheets. Trigger phrases include "整理周报", "要开会了", "生成周报", "统计工时", "整理本周周报", "要开周例会了".
agent_created: true
---

# 瀚高周报分析助手

## 数据源

OneDrive 瀚高周报.xlsx（只读），通过 Maton API 访问。

**⚠️ 敏感信息提醒：API Token / File ID 不写入此文件，从对话上下文中获取。**
引用方式：
```
FILE_ID: 从 __working_memory_content__ 或 __memory__ 系统提示词中获取
API: https://gateway.maton.ai/microsoft-excel/v1.0/me/drive/items/{FILE_ID}/workbook/worksheets('{sheet}')/usedRange
Token: 从 __memory__ 系统提示词中获取
```

## Excel Sheet 结构

⚠️ **搜索历史工作记录时必须覆盖 2024→2025→2026→当前 四个Sheet！**

| Sheet | 用途 | 访问方式 |
|-------|------|---------|
| 2024 | 2024全年工作记录 | `worksheets('2024')` |
| 2025 | 2025全年工作记录 | `worksheets('2025')` |
| 2026 | 2026全年工作记录 | `worksheets('2026')` |
| 当前 | 近期（约W16起） | `worksheets('%E5%BD%93%E5%89%8D')` |
| 3M | 最近3个月 | GUID（从上下文获取） |
| 项目 | 项目清单元数据 | `worksheets('%E9%A1%B9%E7%9B%AE')` |

### 列索引（当前/2024/2025/2026 Sheet）
- col[0] = 日期（Excel序列号，基准1899-12-30）
- col[2] = 项目名
- col[10] = 状态（已完成/部分完成/进行中）
- col[14] = BSC
- col[15] = 工时
- col[16] = 内容
- col[18] = 待办

### 日期序列号转换
```python
d = datetime.date(1899, 12, 30) + datetime.timedelta(days=int(serial))
```

## 完整周报生成流程（6步）

### 1. 拉取数据
从 OneDrive 当前 Sheet 拉取最新数据，保存到 `周报/_raw/wXX_raw.json`。

```bash
curl -s "{API_URL}/worksheets('%E5%BD%93%E5%89%8D')/usedRange" -H "Authorization: Bearer {TOKEN}" > 周报/_raw/wXX_raw.json
```

### 2. 解析数据
计算本周（按序列号范围过滤）的汇总数据：
- 总工时 / 记录数 / 天数
- 每日工时明细
- 项目工时汇总（降序）
- 全部工作内容明细
- 状态分布（已完成/部分完成/进行中）
- 待办事项（col[18]）

输出 `周报/_raw/wXX_data.json`。

### 3. 生成 HTML
使用 `scripts/generate_html_report.py`（或 `周报/_scripts/generate_html_report.py`）：

```bash
python scripts/generate_html_report.py 周报/_raw/wXX_data.json \
  周报/2026/周报_YYYYWww（MMDD-DD）.html \
  --week WXX --start MMDD --end MMDD
```

脚本自动输出到 `周报/YYYY/` 目录。

### 4. 手动润色
生成后需手动优化两项（AI 完成）：

**① 下周待办 → 替换为分级计划**
```
🔴 [项目名] [关键任务]
🟡 [项目名] [关键任务]
🟠 [项目名] [关键任务]
🟢 [项目名] [关键任务]
```
分级标准：
- 🔴 上线/截止日前的高优先级事项
- 🟡 持续推进/需要跟进的
- 🟠 常规待办/非紧急
- 🟢 新项目/首次沟通

**② 检查项目明细表**
- 确认主要内容摘要准确
- 如脚本生成为"（详见工作记录）"需补充
- 长项目名可适当缩写

### 5. 存盘 + 预览
- 使用 `present_files` 预览 HTML
- 周报文件路径：`mydocuments/周报/2026/周报_YYYYWww（MMDD-DD）.html`
- 确认数据无误后通知用户

### 6. 写入记忆
当天完成补充到 `.workbuddy/memory/YYYY-MM-DD.md`：
- 总工时 / 记录数 / 天数
- Top3 项目及工时
- 本周亮点或特殊说明（如数据缺失、紧急事件）

## 目录结构

```
mydocuments/周报/
├── YYYY/                       # 按年份归档的周报
│   ├── 周报_2026WXX（MMDD-DD）.html
│   └── ...
├── _raw/                       # 临时数据（_前缀表示辅助文件）
│   ├── wXX_raw.json            # API原始返回
│   ├── wXX_data.json           # 解析后数据
│   └── wXX_parse.py            # 解析脚本
├── _scripts/                   # 脚本备份（方便迁移到其他电脑）
│   ├── generate_html_report.py # 周报HTML生成器
│   └── template.html           # 模板参考
├── 周报_Top5.md                # 跨年汇总
└── 周报_当前sheet汇总.md
```

## 工作类型分类规则

从内容关键词自动分类：

| 类型 | 关键词 |
|------|--------|
| SQL/应用适配 | 触发器, trigger, 存储过程, 匿名块, cast, 函数, 操作符 |
| 安装配置/运维 | 安装, 部署, 配置, 备份, 集群, docker, hghac |
| 数据库迁移 | 迁移, 导入, 导出, 恢复, mysql |
| 故障处理 | 故障, 只读, 磁盘, 报错, 重启, 卡住 |
| 驱动/连接 | 驱动, jdbc, npgsql, 连接, navicat, libpq |
| 授权/商务 | 授权, license, 许可 |
| 技术沟通/其他 | 默认 |

## 产品版本分类

| 版本 | 项目名特征 |
|------|-----------|
| V9 | 含 hg9 |
| V4.5.7 | 含 hg457 |
| V4.5 | 含 hg45（默认） |
| 部门/内部 | 项目名含"部门" |

## 搜索历史项目工作记录

查找特定项目的所有历史工作时，必须按 **2024 → 2025 → 2026 → 当前** 顺序依次查询（之前只搜"当前"漏掉大量数据）。

```python
for sheet_name in ['2024','2025','2026','%E5%BD%93%E5%89%8D']:
    fetch_worksheet(ws=sheet_name)
    search(keyword)
```

## 特殊情况处理

| 情况 | 处理方式 |
|------|----------|
| 某天数据缺失 | 在周报标题注明"缺X月X日数据"，建议用户补充 |
| 总工时异常低/高 | 检查序列号范围是否正确，确认是否有数据未被录入 |
| 部门工时占比>50% | 可能是BSC写作周，属正常情况，在亮点中说明 |
| 新出现的大项目 | 在周报中标注🆕标记 |
| 待办列数据太多 | 去重合并后转化为分级下周计划 |
