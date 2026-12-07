# 📊 Data Query Agent（AI 问数）

![CI](https://github.com/yimingdicengmanong/data-query-agent/actions/workflows/ci.yml/badge.svg)

基于 **LangGraph + SQLite** 的 Text-to-SQL 数据分析 Agent：
业务人员用**自然语言问数据**，Agent 自动**生成 SQL → 查询数据库 → 报错自纠错 → 给出分析结论**。

> 对应 2026 年最火的企业级方向：IDC 预测到 2028 年 **60% 的中国 500 强企业将部署 Data Agent**，数据智能体已成为独立采购品类。

## ✨ 特性

- **🗣️ 自然语言问数**：不懂 SQL 也能查业务数据（"上个月销售额多少？"）
- **🔍 Text-to-SQL**：根据数据库 schema 自动生成 SQL
- **🔁 SQL 自纠错**：执行报错自动带着错误信息重新生成，循环直到成功
- **💡 智能分析**：不仅返回数据，还给出分析结论（占比、趋势、排名）
- **🔀 多模型路由**：DeepSeek / GPT-4o 任意 OpenAI 兼容模型，故障降级

## 🎬 演示

```
📊 问题：哪个品类的销售额最高，各品类销售额分别是多少

🔍 生成 SQL：SELECT p.category, SUM(o.amount) AS total_sales
             FROM orders o JOIN products p ON o.product_id = p.product_id
             GROUP BY p.category ORDER BY total_sales DESC
📋 执行成功，返回 5 行

💡 分析结论：
销售额最高的品类是电脑办公，为 405,946.0
电脑办公与手机数码合计占总销售额的 81.7%，是主要贡献来源…
```

![运行演示](assets/demo.png)

## 🏗️ 架构（LangGraph 自纠错循环）

```mermaid
flowchart TD
    START([自然语言问题]) --> G[🔍 generate_sql<br/>生成 SQL]
    G --> E[📋 execute_sql<br/>执行查询]
    E -->|成功| A[💡 answer<br/>生成分析结论]
    E -->|报错且未超限| G
    E -->|报错且超限| A
    A --> END([结束])
```

核心是 **execute_sql → generate_sql 的自纠错环**：SQL 报错时，把错误信息喂回模型重新生成，直到成功。

## 🧠 内置示例业务库

`data/ecommerce.db`（首次运行自动生成）：电商三表

- `products`（产品：品类/价格）
- `customers`（客户：城市/区域）
- `orders`（订单：日期/数量/金额）

## 🚀 快速开始

```bash
pip install -r requirements.txt
cp .env.example .env   # 填入 DEEPSEEK_API_KEY

python main.py "上个月总销售额是多少"
python main.py "哪个品类卖得最好"
python main.py "华北地区各城市销售额排行"
```

## 📁 目录结构

```
data-query-agent/
├── main.py              # CLI 入口
├── agent/
│   ├── state.py         # 图状态
│   ├── llm.py           # 多模型客户端（路由+降级）
│   ├── db.py            # SQLite 示例库 + schema + 执行
│   ├── nodes.py         # generate_sql / execute_sql / answer
│   └── graph.py         # LangGraph 图（自纠错循环）
└── docs/ARCHITECTURE.md
```

## 📖 文档

- [架构详解](docs/ARCHITECTURE.md)

## 📄 License

[MIT](LICENSE)
