"""将带 `# %%` 分隔符的 .py 脚本转换为 .ipynb（jupytext 轻量标记风格）。

用法：
    python scripts/py_to_ipynb.py 01_ab_test/ab_analysis.py
"""
import sys
from pathlib import Path

import nbformat as nbf


def convert(py_path: Path) -> Path:
    # 逐行读取脚本，按 `# %%` 分隔符切分成不同的单元格
    lines = py_path.read_text(encoding="utf-8").splitlines()
    cells = []        # 最终 Notebook 的所有单元格
    cell_type = None  # 当前正在收集的单元格类型：markdown / code / None
    buf = []          # 当前单元格的临时内容缓冲

    def flush():
        """把缓冲中的内容封装成一个单元格，追加到 cells 并清空缓冲。"""
        nonlocal cell_type, buf
        if cell_type is None:
            return
        src = "\n".join(buf).rstrip() + "\n"
        if cell_type == "markdown":
            cells.append(nbf.v4.new_markdown_cell(src))
        else:
            cells.append(nbf.v4.new_code_cell(src))
        cell_type = None
        buf = []

    for line in lines:
        if line.startswith("# %%"):
            # 遇到分隔符：先把上一个单元格落盘，再决定下一个单元格类型
            flush()
            cell_type = "markdown" if "[markdown]" in line else "code"
        elif cell_type == "markdown":
            # markdown 单元格：去掉行首的 "# " 注释前缀，还原为真实 Markdown 文本
            if line.startswith("# "):
                buf.append(line[2:])
            elif line.startswith("#"):
                buf.append(line[1:])
            elif line.strip() == "":
                buf.append("")
        else:
            # code 单元格：原样保留每一行（包括代码里的注释）
            buf.append(line)

    flush()
    nb = nbf.v4.new_notebook(cells=cells)
    out = py_path.with_suffix(".ipynb")
    nbf.write(nb, out)
    return out


if __name__ == "__main__":
    # 支持一次转换多个脚本：python scripts/py_to_ipynb.py a.py b.py
    for arg in sys.argv[1:]:
        p = Path(arg).resolve()
        print(f"{p} -> {convert(p)}")
