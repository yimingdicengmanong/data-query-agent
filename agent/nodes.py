"""Agent 节点：生成 SQL / 执行 SQL / 生成答案。"""

import json
from typing import Dict

from .db import run_sql
from .llm import LLM, clean_sql
from .state import State


def _fmt_rows(cols, rows, limit=30) -> str:
    if not cols:
        return "（空）"
    head = " | ".join(cols)
    lines = [head, "-" * len(head)]
    for r in rows[:limit]:
        lines.append(" | ".join(str(x) for x in r))
    if len(rows) > limit:
        lines.append(f"…（共 {len(rows)} 行，仅显示前 {limit} 行）")
    return "\n".join(lines)


def make_generate_sql(llm: LLM):
    def generate_sql(state: State) -> Dict:
        system = (
            "你是资深数据分析师，精通 SQLite SQL。根据数据库 schema 和用户问题，"
            "生成一条能回答该问题的 SQL 查询。只输出 SQL 语句本身，不要解释，不要 markdown。"
        )
        user = f"数据库 schema：\n{state['schema']}\n\n用户问题：{state['question']}"
        if state.get("error"):
            user += f"\n\n⚠️ 上一次 SQL 执行报错：{state['error']}\n请修正后重新生成 SQL。"
        raw = llm.invoke(system, user)
        sql = clean_sql(raw)
        print(f"🔍 生成 SQL：{sql}")
        return {"sql": sql}

    return generate_sql


def make_execute_sql():
    def execute_sql(state: State) -> Dict:
        attempts = state.get("attempts", 0) + 1
        try:
            cols, rows = run_sql(state["sql"])
            print(f"📋 执行成功，返回 {len(rows)} 行")
            return {"cols": cols, "rows": rows, "error": "", "attempts": attempts}
        except Exception as e:
            print(f"❌ SQL 执行报错（第 {attempts} 次尝试）：{e}")
            return {"cols": [], "rows": [], "error": str(e), "attempts": attempts}

    return execute_sql


def make_answer(llm: LLM):
    def answer(state: State) -> Dict:
        if state.get("error") and not state.get("rows"):
            return {"answer": f"抱歉，经过 {state.get('attempts', 0)} 次尝试仍无法正确查询。错误：{state['error']}"}

        data = _fmt_rows(state["cols"], state["rows"])
        system = (
            "你是资深数据分析师。根据 SQL 查询结果，用简洁专业的自然语言回答用户问题，"
            "给出关键数字与分析结论，中文输出。"
        )
        user = (
            f"用户问题：{state['question']}\n\n"
            f"执行的 SQL：{state['sql']}\n\n"
            f"查询结果：\n{data}"
        )
        text = llm.invoke(system, user)
        return {"answer": text}

    return answer
