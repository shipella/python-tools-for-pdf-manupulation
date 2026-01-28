import os
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox

# Change this if Ghostscript is not in PATH
GS_PATH = "gswin64c"   # or full path like r"C:\Program Files\gs\gs10.03.0\bin\gswin64c.exe"

QUALITY_MAP = {
    "High Quality (small reduction)": "/prepress",
    "Balanced (recommended)": "/printer",
    "Strong Compression (smallest size)": "/ebook"
}

def compress_pdf(input_pdf, quality):
    temp_output = input_pdf.replace(".pdf", "_compressed.pdf")

    command = [
        GS_PATH,
        "-sDEVICE=pdfwrite",
        "-dCompatibilityLevel=1.4",
        f"-dPDFSETTINGS={quality}",
        "-dNOPAUSE",
        "-dQUIET",
        "-dBATCH",
        f"-sOutputFile={temp_output}",
        input_pdf
    ]

    subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Replace original
    if os.path.exists(temp_output):
        os.replace(temp_output, input_pdf)

def select_folder():
    folder = filedialog.askdirectory()
    folder_path.set(folder)

def start_compression():
    folder = folder_path.get()
    quality_name = quality_var.get()

    if not folder:
        messagebox.showerror("Error", "Please select a folder")
        return

    quality = QUALITY_MAP[quality_name]

    pdfs = [f for f in os.listdir(folder) if f.lower().endswith(".pdf")]

    if not pdfs:
        messagebox.showinfo("No PDFs", "No PDF files found in folder")
        return

    count = 0
    for pdf in pdfs:
        full_path = os.path.join(folder, pdf)
        compress_pdf(full_path, quality)
        count += 1

    messagebox.showinfo("Done", f"Compressed {count} PDF files successfully!")

# ---------------- GUI ---------------- #

app = tk.Tk()
app.title("PDF Folder Compressor")
app.geometry("500x250")
app.resizable(False, False)

folder_path = tk.StringVar()
quality_var = tk.StringVar(value="Balanced (recommended)")

tk.Label(app, text="Select Folder Containing PDFs:", font=("Segoe UI", 10)).pack(pady=10)

frame = tk.Frame(app)
frame.pack()

tk.Entry(frame, textvariable=folder_path, width=50).pack(side="left", padx=5)
tk.Button(frame, text="Browse", command=select_folder).pack(side="left")

tk.Label(app, text="Compression Level:", font=("Segoe UI", 10)).pack(pady=10)

tk.OptionMenu(app, quality_var, *QUALITY_MAP.keys()).pack()

tk.Button(
    app,
    text="Start Compression",
    command=start_compression,
    bg="green",
    fg="white",
    font=("Segoe UI", 11),
    width=25
).pack(pady=25)

app.mainloop()
