# Power BI 数据模型

采用星型模型（Star Schema）：一张事实表 + 多张维度表，便于度量聚合与钻取。

## 事实表 `fact_orders`

| 字段 | 含义 | 关联 |
| --- | --- | --- |
| order_id | 订单 ID | 主键 |
| user_id | 用户 ID | dim_user |
| product_id | 商品 ID | dim_product |
| date_key | 日期键 | dim_date |
| region_key | 地区键 | dim_region |
| quantity | 数量 | |
| unit_price | 成交单价 | |
| discount | 折扣率 | |
| pay_amount | 实付金额（用于 GMV） | |

## 维度表

- `dim_date(date_key, date, year, month, weekday)`：日期维度
- `dim_product(product_id, category, sub_category, price)`：商品维度
- `dim_user(user_id, region_key, age_group, gender, channel)`：用户维度
- `dim_region(region_key, region)`：地区维度

## 关系

```text
fact_orders.date_key    N:1 dim_date.date_key
fact_orders.product_id  N:1 dim_product.product_id
fact_orders.user_id     N:1 dim_user.user_id
fact_orders.region_key  N:1 dim_region.region_key
```

## 导入方式

把本仓库 `04_bi_dashboard/data/` 下的 CSV 导入 Power BI，再在「模型视图」中按上表建立关系即可；日期列建议先转为「日期」类型。
