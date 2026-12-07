# 架构详解

## 1. 为什么做 Data Agent（Text-to-SQL）

这是当前企业级 AI 落地最成熟、最火的方向：

- IDC 预测到 2028 年 **60% 中国 500 强企业部署企业级 Data Agent**
- 让不懂 SQL 的业务人员「用自然语言问数据」，释放数据分析师生产力
- 相比通用聊天，输出的是**可验证的数据结果**，业务价值直接可衡量

## 2. 核心流程（LangGraph 图）

```mermaid
flowchart LR
    G[generate_sql] --> E[execute_sql]
    E -->|成功| A[answer]
    E -->|报错| G
```

### 状态（State）

```python
class State(TypedDict):
    question: str      # 自然语言问题
    schema: str        # 数据库 schema 描述
    sql: str           # 生成的 SQL
    cols: List[str]    # 结果列名
    rows: List[Tuple]  # 结果行
    error: str         # 错误信息
    attempts: int      # 尝试次数
    answer: str        # 分析结论
```

### 三个节点

| 节点 | 职责 |
|------|------|
| `generate_sql` | 根据 schema + 问题生成 SQL；重试时带错误信息修正 |
| `execute_sql` | 执行 SQL，返回结果或捕获错误 |
| `answer` | 根据结果生成自然语言分析结论 |

## 3. SQL 自纠错（核心）

```
generate_sql → execute_sql → 报错 → (错误信息 + 尝试次数) → generate_sql → …
```

- `execute_sql` 捕获 SQLite 异常（语法错误、字段不存在等）
- 条件路由：成功 → answer；报错且 `attempts < MAX_RETRIES` → 回 generate_sql
- 超限兜底：报错且超限 → answer（返回友好错误说明，不无限循环）

## 4. 多模型路由

`agent/llm.py` 的 `LLM` 类按默认模型优先顺序尝试，失败降级。
SQL 生成使用低温度（0.1）提高稳定性。

## 5. 为什么结果可信

- **schema 显式注入**：模型基于真实表结构生成 SQL，不是瞎编
- **SQL 可审查**：每个回答附上生成的 SQL，可验证、可追溯
- **结果来自真实查询**：分析结论基于 SQLite 实际返回的数据，不是模型编造

## 6. 扩展点

- **换数据源**：把 `agent/db.py` 的 SQLite 换成 PostgreSQL / MySQL / ClickHouse
- **语义层**：加字段同义词映射（"卖了多少"→`SUM(amount)`），提升准确率
- **图表**：结果接 matplotlib / ECharts 生成可视化
- **权限**：按用户限制可查的表/字段，防止越权访问
