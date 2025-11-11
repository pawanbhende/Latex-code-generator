import re
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import ttkbootstrap as tb
from ttkbootstrap.constants import *

# ---------------------- Extractor Functions ----------------------
def extract_section(latex_code, section_name):
    pattern = rf'\\section\*?\{{\s*{section_name}\s*}}(.*?)(?=\\section\*?\{{|\\end\{{document\}})'
    match = re.search(pattern, latex_code, re.DOTALL | re.IGNORECASE)
    return match.group(1).strip() if match else f"No {section_name} section found."

def extract_environment(latex_code, env_name):
    pattern = rf'\\begin\s*{{\s*{env_name}\s*}}(.*?)\\end\s*{{\s*{env_name}\s*}}'
    match = re.search(pattern, latex_code, re.DOTALL | re.IGNORECASE)
    return match.group(1).strip() if match else f"No {env_name} environment found."

# ---------------------- Actions ----------------------
def open_file():
    file_path = filedialog.askopenfilename(filetypes=[("LaTeX files", "*.tex"), ("All files", "*.*")])
    if not file_path:
        return
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            latex_text.set(file.read())
            output_text.delete(1.0, tk.END)
            output_text.insert(tk.END, "LaTeX file loaded successfully!\n")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to read file:\n{e}")

def extract_content(section_type):
    code = latex_text.get()
    if not code.strip():
        messagebox.showwarning("Input Needed", "Please provide LaTeX code or open a file first!")
        return
    if section_type.lower() == "abstract":
        result = extract_environment(code, "abstract")
    else:
        result = extract_section(code, section_type)
    
    # Display extracted content in the output text area
    output_text.delete(1.0, tk.END)
    output_text.insert(tk.END, f"{section_type} Section Extracted:\n\n{result}")
    
    # Enable the download button after extracting content
    download_button.config(state=tk.NORMAL, command=lambda: download_extracted_content(result))

def download_extracted_content(content):
    # Open a save dialog to allow the user to download the extracted content as a .tex file
    download_path = filedialog.asksaveasfilename(defaultextension=".tex", filetypes=[("LaTeX files", "*.tex")])
    if download_path:
        with open(download_path, "w", encoding="utf-8") as file:
            file.write(content)
        messagebox.showinfo("Download", f"Downloaded extracted content as {download_path}")

def clear_all():
    latex_text.set("")
    output_text.delete(1.0, tk.END)

# ---------------------- LaTeX Code Generator ----------------------

def generate_latex_code():
    gen_window = tk.Toplevel(app)
    gen_window.title("Generate LaTeX Paper")
    gen_window.geometry("550x700")

    canvas = tk.Canvas(gen_window)
    scrollbar = ttk.Scrollbar(gen_window, orient="vertical", command=canvas.yview)
    scroll_frame = ttk.Frame(canvas)

    scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    ttk.Label(scroll_frame, text="Generate LaTeX Code", font=("Helvetica", 18, "bold")).pack(pady=10)

    entries = {}
    fields = [
        ("Title", "title"), ("Author", "author"), ("Institution", "institution"),
        ("Email", "email"), ("Abstract", "abstract"), ("Introduction", "introduction"),
        ("Methodology", "methodology"), ("Objective", "objective"),
        ("Results and Analysis", "results"), ("Conclusion", "conclusion"),
        ("References (semicolon separated)", "references"),
        ("Keywords (comma separated)", "keywords")
    ]

    for label_text, key in fields:
        ttk.Label(scroll_frame, text=label_text).pack(anchor='w', padx=10)
        entry = ttk.Entry(scroll_frame, width=60)
        entry.pack(padx=10, pady=3)
        entries[key] = entry

    # Section checkboxes
    ttk.Label(scroll_frame, text="\u2714\ufe0f Select Sections to Include", font=("Helvetica", 14)).pack(pady=10)
    section_vars = {}
    section_keys = ["Abstract", "Introduction", "Methodology", "Objective", "Results and Analysis", "Conclusion", "References"]
    for sec in section_keys:
        var = tk.BooleanVar(value=True)
        cb = ttk.Checkbutton(scroll_frame, text=sec, variable=var)
        cb.pack(anchor='w', padx=20)
        section_vars[sec] = var

    def build_latex_code():
        data = {k: v.get() for k, v in entries.items()}
        references = data["references"].split(';')
        keywords = data["keywords"].split(',')

        latex_template = f"""
\\documentclass[12pt]{{article}}
\\usepackage[a4paper,margin=1in]{{geometry}}
\\usepackage{{titlesec}}
\\usepackage{{hyperref}}
\\usepackage{{graphicx}}
\\usepackage{{float}}
\\usepackage{{amsmath}}
\\usepackage{{amssymb}}
\\usepackage{{caption}}
\\usepackage{{enumitem}}

\\titleformat{{\\section}}{{\\large\\bfseries}}{{}}{{0em}}{{}}


\\begin{{document}}

\\begin{{center}} 
    \\Large\\textbf{{{data['title']}}} \\\\
    \\vspace{{0.5cm}} 
    \\large {data['author']} \\\\
    {data['institution']} \\\\
    {data['email']}
\\end{{center}}

\\vspace{{1cm}}
\\tableofcontents
\\newpage
"""

        if section_vars["Abstract"].get():
            latex_template += f"""
\\begin{{abstract}}
{data['abstract']}
\\end{{abstract}}

\\vspace{{0.5cm}}
\\noindent\\textbf{{Keywords:}} {', '.join(keywords)}

\\newpage
"""
        if section_vars["Introduction"].get():
            latex_template += f"\\section{{Introduction}}\n{data['introduction']}\n"
        if section_vars["Methodology"].get():
            latex_template += f"\\section{{Methodology}}\n{data['methodology']}\n"
        if section_vars["Objective"].get():
            latex_template += f"\\section{{Objective}}\n{data['objective']}\n"
        if section_vars["Results and Analysis"].get():
            latex_template += f"\\section{{Results and Analysis}}\n{data['results']}\n"
        if section_vars["Conclusion"].get():
            latex_template += f"\\section{{Conclusion}}\n{data['conclusion']}\n"
        if section_vars["References"].get():
            latex_template += "\n\\section{References}\n\\begin{itemize}\n"
            for reference in references:
                latex_template += f"    \\item {reference.strip()}\n"
            latex_template += "\\end{itemize}\n"

        latex_template += "\\end{document}"
        return latex_template

    def generate_and_load():
        final_code = build_latex_code()
        with open("generated_research_paper.tex", "w", encoding="utf-8") as file:
            file.write(final_code)
        latex_text.set(final_code)
        output_text.delete(1.0, tk.END)
        output_text.insert(tk.END, "\u2705 Generated and loaded successfully!")
        gen_window.destroy()

    def save_to_file():
        final_code = build_latex_code()
        save_path = filedialog.asksaveasfilename(defaultextension=".tex",
                                                 filetypes=[("LaTeX files", "*.tex")])
        if save_path:
            with open(save_path, "w", encoding="utf-8") as f:
                f.write(final_code)
            messagebox.showinfo("Success", f"Saved to {save_path}")

    ttk.Button(scroll_frame, text="\u2705 Generate & Load to Extractor", command=generate_and_load, bootstyle=SUCCESS).pack(pady=10)
    ttk.Button(scroll_frame, text="\U0001F4BE Save as .tex File", command=save_to_file, bootstyle=INFO).pack()

# ---------------------- Main Window ----------------------
app = tb.Window(themename="solar")
app.title("LaTeX Code Generator & Extractor")
app.geometry("950x650")

header = tb.Label(app, text="LaTeX Code Generator & Extractor", font=("Helvetica", 24, "bold"))
header.pack(pady=20)

input_frame = tb.Frame(app)
input_frame.pack(pady=10, fill='x', padx=20)

latex_text = tk.StringVar()
entry = tb.Entry(input_frame, textvariable=latex_text, font=("Helvetica", 12))
entry.pack(side='left', expand=True, fill='x', padx=(0, 10))

open_button = tb.Button(input_frame, text="\U0001F4C2 Open .tex File", command=open_file, bootstyle=PRIMARY)
open_button.pack(side='left')

gen_button = tb.Button(input_frame, text="\U0001F3AF Generate LaTeX", command=generate_latex_code, bootstyle=SECONDARY)
gen_button.pack(side='left', padx=(10, 0))

clear_button = tb.Button(input_frame, text="\U0001F9F9 Clear", command=clear_all, bootstyle=DANGER)
clear_button.pack(side='left', padx=(10, 0))

# New download button, initially disabled
download_button = tb.Button(input_frame, text="Download Extracted Content", command=None, bootstyle=INFO, state=tk.DISABLED)
download_button.pack(side='left', padx=(10, 0))

button_frame = tb.Frame(app)
button_frame.pack(pady=20)
sections = ["Abstract", "Introduction", "Methodology", "Objective", "Results and Analysis", "Conclusion", "References"]
for section in sections:
    tb.Button(button_frame, text=section, command=lambda s=section: extract_content(s),
              bootstyle=SUCCESS, width=15).pack(side='left', padx=5, pady=5)

output_text = scrolledtext.ScrolledText(app, wrap=tk.WORD, font=("Consolas", 12), height=15)
output_text.pack(padx=20, pady=20, fill='both', expand=True)

app.mainloop()
