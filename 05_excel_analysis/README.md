# 05 · Excel 数据处理与分析

对应 JD 能力：**Excel 进行数据处理与分析**。

## 交付物

- `generate_workbook.py`：生成带公式与原生图表的工作簿（可复现，固定随机种子）。
- `output/电商销售分析.xlsx`：双 Sheet 工作簿。

## 工作表说明

| Sheet | 内容 | 用到的 Excel 能力 |
| --- | --- | --- |
| 销售分析 | KPI 指标、类目/地区汇总、柱状图 | SUM / COUNTA / MAX、SUMIFS、柱状图 |
| 销售明细 | 60 行模拟销售明细 | 金额乘法公式、IF 条件公式、数字/日期/百分比格式 |

## 运行方式

```powershell
python -X utf8 05_excel_analysis/generate_workbook.py
```

打开 `output/电商销售分析.xlsx` 后，公式会自动计算；修改「销售明细」中的数据，汇总与图表会联动更新。

## 数据来源

模拟数据（合成数据），由脚本按固定随机种子生成，字段结构仿照真实电商销售明细。
