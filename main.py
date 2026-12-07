"""命令行入口：自然语言问数。

用法：python main.py "上个月总销售额是多少"
"""

import sys

from agent.graph import build_graph, init_state
from agent.llm import LLM


def _fmt_table(cols, rows, limit=30) -> str:
    if not cols:
        return ""
    head = " | ".join(cols)
    lines = [head, "-" * len(head)]
    for r in rows[:limit]:
        lines.append(" | ".join(str(x) for x in r))
    if len(rows) > limit:
        lines.append(f"…（共 {len(rows)} 行）")
    return "\n".join(lines)


def main() -> None:
    # Windows 控制台 UTF-8 输出
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    question = " ".join(sys.argv[1:]).strip()
    if not question:
        print('用法: python main.py "上个月总销售额是多少"')
        sys.exit(1)

    llm = LLM()
    app = build_graph(llm)

    print(f"📊 问题：{question}\n")
    state = init_state(question)
    final = None
    for chunk in app.stream(state, stream_mode="values"):
        final = chunk

    if final is None:
        print("（无结果）")
        return

    table = _fmt_table(final["cols"], final["rows"])
    print("\n" + "=" * 60)
    if table:
        print("📋 查询结果：")
        print(table)
        print()
    print("💡 分析结论：")
    print(final["answer"])


if __name__ == "__main__":
    main()
