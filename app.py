import os
import re
import subprocess
import streamlit as st
import base64

st.set_page_config(layout="wide", page_title="Report Builder UI")

PREAMBLE = r"""% ==========================================================
% Template for Internship / Term Project Report
% ==========================================================

\documentclass{article}
\usepackage{spconf,amsmath,graphicx,hyperref}
\usepackage{booktabs}
\usepackage{siunitx}
\usepackage{enumitem}
\usepackage{stfloats}
\usepackage{tikz}
\usetikzlibrary{arrows.meta, positioning}

\def\x{{\mathbf x}}
\def\L{{\cal L}}

\title{[[TITLE]]}
\name{[[NAME]]}
\address{
[[REPORT_TYPE]] Report\\
Trimester [[TRIMESTER]]\\[0.5em]
B.Sc. (Honours) Data Science and Artificial Intelligence\\
Indian Institute of Technology Guwahati, India\\
\texttt{[[EMAIL]]}
}

\begin{document}
\ninept
\maketitle
"""

POSTAMBLE = r"""
\end{document}
"""

SECTIONS_METADATA = [
    ("Abstract", r"\begin{abstract}", r"\end{abstract}"),
    ("Keywords", r"\begin{keywords}", r"\end{keywords}"),
    ("Introduction", r"\section{Introduction}", ""),
    ("Problem Statement and Objectives", r"\section{Problem Statement and Objectives}", ""),
    ("Methodology / Approach", r"\section{Methodology / Approach}", ""),
    ("Experiments and Results", r"\section{Experiments and Results}", ""),
    ("Discussion", r"\section{Discussion}", ""),
    ("Conclusion and Future Work", r"\section{Conclusion and Future Work}", ""),
    ("Artifacts and Demonstrations", r"\section{Artifacts and Demonstrations}", ""),
    ("References", r"\section*{References}", "")
]


def is_raw_latex(line):
    """Return True if a line already looks like raw LaTeX — don't touch it."""
    stripped = line.strip()
    # Starts with a LaTeX command (backslash)
    if stripped.startswith('\\'):
        return True
    # Contains LaTeX environment markers anywhere
    if re.search(r'\\begin\{|\\end\{|\\item|\\section|\\subsection', stripped):
        return True
    return False


def md_to_latex(text):
    r"""
    Convert simple Markdown-style plain text to LaTeX automatically.
    If a line is already raw LaTeX (starts with \ or contains LaTeX commands),
    it is passed through untouched so pre-formatted LaTeX is never broken.
    """
    lines = text.split('\n')
    output = []
    i = 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # --- Raw LaTeX passthrough: already formatted, leave it exactly as-is ---
        if is_raw_latex(stripped):
            output.append(line)  # preserve original indentation/spacing
            i += 1
            continue

        # --- Subsection headings: ## Title OR ##Title (with or without space) ---
        if re.match(r'^###\s*\S', stripped):
            heading = re.sub(r'^###\s*', '', stripped).strip()
            output.append(f'\\subsubsection{{{heading}}}')
            i += 1
            continue

        if re.match(r'^##\s*\S', stripped):
            heading = re.sub(r'^##\s*', '', stripped).strip()
            output.append(f'\\subsection{{{heading}}}')
            i += 1
            continue

        # --- Bullet list: '- item', '* item', or '-1. item', '-2. item' style ---
        def is_bullet(s):
            return (s.startswith('- ') or s.startswith('* ')
                    or re.match(r'^-\d+\.\s', s))

        def strip_bullet(s):
            # Strip '-1. ' or '- ' prefix
            m = re.match(r'^-\d+\.\s*', s)
            if m:
                return s[m.end():].strip()
            return s[2:].strip()

        if is_bullet(stripped):
            output.append(r'\begin{itemize}[noitemsep]')
            while i < len(lines) and is_bullet(lines[i].strip()):
                item_text = strip_bullet(lines[i].strip())
                item_text = apply_inline(item_text)
                output.append(f'    \\item {item_text}')
                i += 1
            output.append(r'\end{itemize}')
            continue

        # --- Numbered list: '1. item' style ---
        if re.match(r'^\d+\.\s', stripped):
            output.append(r'\begin{enumerate}[noitemsep]')
            while i < len(lines) and re.match(r'^\d+\.\s', lines[i].strip()):
                item_text = re.sub(r'^\d+\.\s*', '', lines[i].strip())
                item_text = apply_inline(item_text)
                output.append(f'    \\item {item_text}')
                i += 1
            output.append(r'\end{enumerate}')
            continue

        # --- Normal paragraph line ---
        if stripped == '':
            output.append('')  # blank line = paragraph break in LaTeX
        else:
            output.append(apply_inline(stripped))

        i += 1

    return '\n'.join(output)


def apply_inline(text):
    """Apply inline formatting: bold, italic, code/monospace."""
    # **bold**
    text = re.sub(r'\*\*(.+?)\*\*', r'\\textbf{\1}', text)
    # *italic* (single asterisks, not part of a list)
    text = re.sub(r'(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)', r'\\emph{\1}', text)
    # `code`
    text = re.sub(r'`(.+?)`', r'\\texttt{\1}', text)
    return text


def compile_latex(tex_content):
    with open("main.tex", "w", encoding="utf-8") as f:
        f.write(tex_content)
    result = subprocess.run(
        ["latexmk", "-pdf", "-interaction=nonstopmode", "-quiet", "main.tex"],
        capture_output=True, text=True, errors="replace"
    )
    return result.returncode == 0


# Files generated during compilation — safe to delete on reset
GENERATED_FILES = [
    "main.tex", "main.pdf", "main.aux", "main.bbl", "main.blg",
    "main.fdb_latexmk", "main.fls", "main.log", "main.out",
    "main.synctex.gz", "main.toc"
]


def reset_all():
    """Delete all generated files and clear all session state inputs."""
    for fname in GENERATED_FILES:
        if os.path.exists(fname):
            os.remove(fname)
    # Clear all session state keys so all widgets reset to defaults
    for key in list(st.session_state.keys()):
        del st.session_state[key]


def show_pdf(pdf_path):
    if os.path.exists(pdf_path):
        with open(pdf_path, "rb") as f:
            base64_pdf = base64.b64encode(f.read()).decode('utf-8')
        pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="100%" height="800" type="application/pdf"></iframe>'
        st.markdown(pdf_display, unsafe_allow_html=True)
    else:
        st.warning("No PDF generated yet. Fill in your content and click Generate.")


# ─── UI ───────────────────────────────────────────────────────────────────────

st.title("Interactive Report Builder")
st.markdown("Write your content in plain text — the app will format it automatically.")

col1, col2 = st.columns([1, 1])

with col1:
    st.header("1. Basic Info")
    report_type = st.radio("Report Type", ["Internship", "Term Project"], key="report_type")
    trimester = st.selectbox("Trimester", ["7", "8", "9"], key="trimester")
    title = st.text_input("Project Title", "Your Project Title Goes Here", key="title")
    name = st.text_input("Your Name and Roll Number", "Your Name (Roll Number: XXXXX)", key="name")
    email = st.text_input("Your Email", "your-email@op.iitg.ac.in", key="email")

    st.header("2. Sections")

    with st.expander("Formatting Guide — Plain Text and LaTeX both supported (click to expand)"):
        st.markdown(r"""
**You can write in two ways — or mix both freely. The app handles each correctly.**

---

**Option 1 — Plain Text (auto-converted)**

Just write naturally. The app will detect your intent and convert it to correct LaTeX automatically:

| What you type | What appears in the PDF |
|---|---|
| `## Problem Statement` | Numbered subsection (e.g. 2.1 Problem Statement) |
| `### Dataset Details` | Deeper heading (e.g. 2.1.1 Dataset Details) |
| `- item one` or `* item` | Compact bullet point list |
| `1. first step` | Compact numbered list |
| `**bold**` | Bold text |
| `*italic*` | Italic / emphasis text |
| `` `some term` `` | Monospace / inline code |
| Blank line between paragraphs | New paragraph |

---

**Option 2 — Raw LaTeX (passed through untouched)**

If you paste content that is already formatted in LaTeX (e.g. from an existing `.tex` file or another tool), the app will detect it and leave it exactly as-is — indentation, spacing, and all LaTeX commands are preserved.

Examples that are passed through unchanged:
```
\subsection{Problem Statement}
\begin{itemize}[noitemsep]
    \item First point
    \item Second point
\end{itemize}
\textbf{This is bold} and \emph{this is italic}.
```

---

**Mixing both is supported.** You can write a paragraph in plain text, then paste a `\begin{itemize}` block right below it — the converter handles each line appropriately.
        """)

    section_contents = {}

    for sec_name, sec_start, sec_end in SECTIONS_METADATA:
        keep = st.checkbox(f"Include **{sec_name}**?", value=True, key=f"keep_{sec_name}")
        if keep:
            placeholder = f"Write your {sec_name.lower()} here.\n\nUse ## for subsections, - for bullet points, **bold**, *italic*."
            content = st.text_area(f"{sec_name}", height=180, placeholder=placeholder, key=f"sec_{sec_name}")
            section_contents[sec_name] = (sec_start, content, sec_end)
        st.markdown("---")

    btn_col1, btn_col2 = st.columns([2, 1])
    with btn_col1:
        generate_clicked = st.button("Generate & Preview PDF", type="primary", use_container_width=True)
    with btn_col2:
        reset_clicked = st.button("Reset All", use_container_width=True)

    if reset_clicked:
        reset_all()
        st.success("All entries and generated files have been cleared.")
        st.rerun()

    if generate_clicked:
        with st.spinner("Converting and compiling..."):
            latex_content = (
                PREAMBLE
                .replace("[[TITLE]]", title)
                .replace("[[NAME]]", name)
                .replace("[[EMAIL]]", email)
                .replace("[[REPORT_TYPE]]", report_type)
                .replace("[[TRIMESTER]]", trimester)
            )

            for sec_name, (sec_start, content, sec_end) in section_contents.items():
                latex_content += f"\n% === {sec_name} ===\n"
                latex_content += f"{sec_start}\n"
                if content.strip():
                    latex_content += md_to_latex(content) + "\n"
                else:
                    latex_content += "Content not provided.\n"
                if sec_end:
                    latex_content += f"{sec_end}\n"

            latex_content += POSTAMBLE

            success = compile_latex(latex_content)
            if success:
                st.success("Compilation successful!")
            else:
                st.error("LaTeX compilation finished with warnings. Showing best-effort PDF.")

with col2:
    st.header("PDF Preview")
    show_pdf("main.pdf")

    with st.expander("Want to manually fine-tune the output? (click to expand)"):
        st.markdown(r"""
After generating a PDF, the app saves the full LaTeX source as `main.tex` in this directory.
You can open it in any text editor and make precise adjustments that are difficult to express through plain text.

Once you have edited `main.tex`, run the following command in your terminal from inside this directory to recompile:

```bash
latexmk -pdf -interaction=nonstopmode main.tex
```

The updated `main.pdf` will be written to the same folder.

To clean up the build artifacts afterwards:
```bash
latexmk -c
```
        """)

st.markdown("---")
st.markdown(
    "<p style='text-align: center; color: gray; font-size: 0.9em;'>"
    "Built by Prawin.<br>"
    "This tool is for educational purposes only. It does not guarantee report acceptance "
    "and is not officially affiliated with the Indian Institute of Technology Guwahati."
    "</p>",
    unsafe_allow_html=True
)
