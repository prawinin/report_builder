# IITG Term Project & Internship Report Builder

Welcome to the interactive, real-time Report Builder. This tool allows you to visually construct your final project report with a live PDF preview, ensuring your document adheres strictly to the college's required LaTeX template formatting.

---

## Setup & Installation

To use this builder, you need both the **Streamlit Python package** (for the UI) and a **LaTeX Distribution** (to compile the PDF).

### 1. Python Requirements
First, create a virtual environment and install Streamlit:
```bash
python3 -m venv .venv
source .venv/bin/activate    # (On Windows, use: .venv\Scripts\activate)
pip install -r requirements.txt
```

### 2. System Requirements (LaTeX)
You must install LaTeX on your system to generate the PDF. Please refer to the specific setup guide for your OS:
- **Linux / Ubuntu:** Read `requirements_linux.txt`
- **macOS:** Read `requirements_mac.txt`
- **Windows:** Read `requirements_windows.txt`

---

## Running the Builder

Once installed, simply activate your virtual environment and run:
```bash
streamlit run app.py
```
This will open a local web page in your browser where you can begin editing.

---

## Usage & Formatting Guide

Because the backend relies on LaTeX, **whatever you paste into the text boxes is injected directly into the LaTeX compiler.** 

This means you can use standard LaTeX commands to format your text, create sub-menus, and style your content exactly as shown in the original template. 

### Copy & Paste Formatting Cheat Sheet

When pasting your content, use these snippets to perfectly replicate the template's style:

#### 1. Bold & Italics
```latex
\textbf{This section should:} be highlighted!
\emph{Example closing sentence:} Your text here.
```

#### 2. Sub-numbers / Subsections (Indexing menus)
To create numbered subheadings (e.g., **2.1 Problem Statement**), simply use:
```latex
\subsection{Problem Statement}
Clearly and precisely define the problem you worked on here.
```

#### 3. Bullet Points (like in the Introduction)
To create tightly packed bullet lists exactly like the template:
```latex
\begin{itemize}[noitemsep]
    \item Introduce the application or problem domain
    \item Explain why the problem matters
    \item Briefly summarize what you did
\end{itemize}
```

#### 4. Numbered Lists
```latex
\begin{enumerate}[noitemsep]
    \item First objective
    \item Second objective
\end{enumerate}
```

#### 5. Adding Images / Figures
If you want to include an image, place your image inside the `figures/` folder and paste this snippet into your section:
```latex
\begin{figure}[h]
    \centering
    \includegraphics[width=\linewidth]{figures/your_image.png}
    \caption{Your description goes here.}
\end{figure}
```

### Deleting Sections
If you don't need a section (for example, you don't have "Artifacts and Demonstrations"), simply **uncheck the box** next to that section in the UI. It will be completely removed from the final PDF seamlessly.

---

### Disclaimer & Credits
Built by **Prawin**.

This tool is provided for educational purposes only. It does not guarantee report acceptance and is not officially affiliated with or endorsed by the Indian Institute of Technology Guwahati.

See the `LICENSE` file for more details.

 
