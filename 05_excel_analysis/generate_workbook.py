"""
生成「电商销售分析.xlsx」示例工作簿
====================================
用于展示 Excel 数据处理与分析能力，包含两个工作表：
  1. 销售分析（输出页）：KPI 指标、类目/地区汇总（SUMIFS）、柱状图
  2. 销售明细（原始数据页）：60 行模拟销售明细，含「金额」「金额等级」公式

说明：
  - 数据为模拟数据（合成数据），固定随机种子 42，保证可复现。
  - 金额、汇总等单元格写入的是公式，打开 Excel 后会自动计算。
  - 使用 openpyxl 生成，原生支持公式与图表。

运行：
    python -X utf8 05_excel_analysis/generate_workbook.py
"""
from datetime import date, timedelta
from pathlib import Path
import random

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

BASE = Path(__file__).resolve().parent
OUT = BASE / "output" / "电商销售分析.xlsx"
OUT.parent.mkdir(parents=True, exist_ok=True)

# ---------- 1. 生成 60 行确定性模拟销售明细 ----------
rng = random.Random(42)
regions = ["east", "south", "north", "southwest", "other"]
categories = ["electronics", "clothing", "food", "home", "beauty"]
base_price = {"electronics": 800, "clothing": 200, "food": 50, "home": 300, "beauty": 120}

rows = []
start = date(2025, 1, 1)
for i in range(60):
    d = start + timedelta(days=i)
    region = rng.choice(regions)
    cat = rng.choice(categories)
    qty = rng.randint(1, 4)
    unit = round(base_price[cat] * (0.7 + rng.random() * 0.6))
    disc = rng.choice([0.0, 0.1, 0.2])
    rows.append([d, region, cat, f"商品{i % 20 + 1}", qty, unit, disc])

# ---------- 2. 创建工作簿与两个工作表 ----------
wb = Workbook()
detail = wb.active
detail.title = "销售明细"
analysis = wb.create_sheet("销售分析")

# 通用样式
HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(name="Arial", size=11, bold=True, color="FFFFFF")
THIN = Side(style="thin", color="D9D9D9")
HEADER_BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
CENTER = Alignment(horizontal="center", vertical="center")


def style_header(ws, cell_range):
    """给表头区域套用深色底、白字、居中、细边框。"""
    for row in ws[cell_range]:
        for cell in row:
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT
            cell.alignment = CENTER
            cell.border = HEADER_BORDER


# ---------- 3. 销售明细（原始数据页） ----------
detail_headers = ["日期", "地区", "类目", "商品", "数量", "单价", "折扣率", "金额", "金额等级"]
detail.append(detail_headers)
for r in rows:
    detail.append(list(r))  # 先写前 7 列的值，后 2 列下面补公式

for idx in range(2, 62):
    # 金额 = 数量 × 单价 × (1 - 折扣率)
    detail.cell(row=idx, column=8, value=f"=E{idx}*F{idx}*(1-G{idx})")
    # 金额等级：>=500 记为「高」，否则「普通」
    detail.cell(row=idx, column=9, value=f'=IF(H{idx}>=500,"高","普通")')

# 明细格式：日期、整数、货币、百分比
for idx in range(2, 62):
    detail.cell(row=idx, column=1).number_format = "yyyy-mm-dd"
    detail.cell(row=idx, column=5).number_format = "#,##0"
    detail.cell(row=idx, column=6).number_format = '"¥"#,##0'
    detail.cell(row=idx, column=7).number_format = "0%"
    detail.cell(row=idx, column=8).number_format = '"¥"#,##0.00'

style_header(detail, "A1:I1")
for col, width in zip("ABCDEFGHI", [12, 10, 14, 10, 8, 10, 10, 14, 12]):
    detail.column_dimensions[col].width = width

# ---------- 4. 销售分析（输出页） ----------
analysis["A1"] = "电商销售分析"
analysis["A1"].font = Font(name="Arial", size=14, bold=True)

# KPI 指标区
analysis["A3"], analysis["B3"] = "指标", "值"
analysis["A4"], analysis["A5"] = "总销售额", "订单数"
analysis["A6"], analysis["A7"] = "平均客单价", "最高单笔金额"
analysis["B4"] = "=SUM('销售明细'!H2:H61)"
analysis["B5"] = "=COUNTA('销售明细'!A2:A61)"
analysis["B6"] = "=B4/B5"
analysis["B7"] = "=MAX('销售明细'!H2:H61)"
analysis["B4"].number_format = '"¥"#,##0'
analysis["B5"].number_format = "#,##0"
analysis["B6"].number_format = '"¥"#,##0.00'
analysis["B7"].number_format = '"¥"#,##0'

# 类目汇总（SUMIFS 按类目求和）
analysis["A9"], analysis["B9"] = "类目", "销售额"
for i, cat in enumerate(categories, start=10):
    analysis.cell(row=i, column=1, value=cat)
    analysis.cell(row=i, column=2, value=f"=SUMIFS('销售明细'!$H$2:$H$61,'销售明细'!$C$2:$C$61,$A{i})")
    analysis.cell(row=i, column=2).number_format = '"¥"#,##0'

# 地区汇总（SUMIFS 按地区求和）
analysis["D9"], analysis["E9"] = "地区", "销售额"
for i, region in enumerate(regions, start=10):
    analysis.cell(row=i, column=4, value=region)
    analysis.cell(row=i, column=5, value=f"=SUMIFS('销售明细'!$H$2:$H$61,'销售明细'!$B$2:$B$61,$D{i})")
    analysis.cell(row=i, column=5).number_format = '"¥"#,##0'

style_header(analysis, "A3:B3")
style_header(analysis, "A9:B9")
style_header(analysis, "D9:E9")
for col, width in zip("ABCDE", [16, 14, 12, 12, 14]):
    analysis.column_dimensions[col].width = width

# ---------- 5. 柱状图：各类目销售额 ----------
chart = BarChart()
chart.type = "col"
chart.style = 10
chart.title = "各类目销售额"
chart.y_axis.title = "销售额"
chart.x_axis.title = "类目"
data = Reference(analysis, min_col=2, min_row=9, max_row=14)   # B9:B14（含表头「销售额」）
cats_ref = Reference(analysis, min_col=1, min_row=10, max_row=14)  # A10:A14
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats_ref)
analysis.add_chart(chart, "G9")

# ---------- 6. 保存 ----------
wb.save(OUT)
print("工作簿已生成 ->", OUT)

# 打印期望值（用 Python 独立计算，便于核对 Excel 打开后的结果）
amounts = [r[4] * r[5] * (1 - r[6]) for r in rows]
print(f"总销售额: {sum(amounts):,.2f}")
print(f"订单数: {len(amounts)}")
print(f"平均客单价: {sum(amounts) / len(amounts):,.2f}")
print(f"最高单笔金额: {max(amounts):,.2f}")
