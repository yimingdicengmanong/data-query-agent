"""图状态定义。"""

from typing import List, Tuple, TypedDict


class State(TypedDict):
    question: str          # 用户的自然语言问题
    schema: str            # 数据库 schema 描述
    sql: str               # 生成的 SQL
    cols: List[str]        # 查询结果列名
    rows: List[Tuple]      # 查询结果行
    error: str             # 执行错误信息（空表示成功）
    attempts: int          # 自纠错次数
    answer: str            # 最终自然语言答案
