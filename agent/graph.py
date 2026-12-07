"""构建 LangGraph 图：生成 SQL → 执行 → 报错自纠错循环 → 生成答案。"""

import os
from typing import Dict

from langgraph.graph import END, START, StateGraph

from .db import get_schema
from .llm import LLM
from .nodes import make_answer, make_execute_sql, make_generate_sql
from .state import State


def _max_retries() -> int:
    return int(os.getenv("MAX_RETRIES", "3"))


def build_graph(llm: LLM):
    graph = StateGraph(State)

    graph.add_node("generate_sql", make_generate_sql(llm))
    graph.add_node("execute_sql", make_execute_sql())
    graph.add_node("answer", make_answer(llm))

    graph.add_edge(START, "generate_sql")
    graph.add_edge("generate_sql", "execute_sql")
    # 条件路由：成功 → answer；失败且未超限 → 回 generate_sql（自纠错）；失败且超限 → answer
    graph.add_conditional_edges(
        "execute_sql",
        _route,
        {"answer": "answer", "generate_sql": "generate_sql"},
    )
    graph.add_edge("answer", END)

    return graph.compile()


def _route(state: State) -> str:
    if not state.get("error"):
        return "answer"
    if state.get("attempts", 0) < _max_retries():
        return "generate_sql"
    return "answer"


def init_state(question: str) -> Dict:
    """构造初始状态（含数据库 schema）。"""
    return {
        "question": question,
        "schema": get_schema(),
        "sql": "",
        "cols": [],
        "rows": [],
        "error": "",
        "attempts": 0,
        "answer": "",
    }
