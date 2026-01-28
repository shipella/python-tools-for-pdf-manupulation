import os
import re
import zipfile
import threading
from tkinter import Tk, Label, Button, filedialog, StringVar, ttk, messagebox
from PyPDF2 import PdfReader, PdfWriter

# Helper to clean and format filenames
def clean_filename(name):
    name = re.sub(r'[^\w\s-]', '', name)
    name = re.sub(r'\s+', '_', name.strip())
    return name[:100]

# Extract name that comes right after "0 675XXXXXX"
def extract_name(text):
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if re.match(r"0\s\d{8}", line.strip()) and i + 1 < len(lines):
            possible_name = lines[i + 1].strip()
            if len(possible_name.split()) >= 2:  # Likely a real name
                return possible_name
    return None

class PDFSplitterApp:
    def __init__(self, master):
        self.master = master
        master.title("PDF Splitter & Zipper (Every 2 Pages)")
        master.geometry("500x250")

        self.pdf_path = ""
        self.output_folder = ""

        self.status = StringVar()
        self.status.set("Select a PDF and output folder to begin.")

        self.label = Label(master, textvariable=self.status, wraplength=450)
        self.label.pack(pady=10)

        self.select_pdf_btn = Button(master, text="Select PDF File", command=self.select_pdf)
        self.select_pdf_btn.pack()

        self.select_output_btn = Button(master, text="Select Output Folder", command=self.select_output)
        self.select_output_btn.pack()

        self.start_btn = Button(master, text="Start Splitting & Zipping", command=self.start_processing, state="disabled")
        self.start_btn.pack(pady=10)

        self.progress = ttk.Progressbar(master, orient="horizontal", length=400, mode="determinate")
        self.progress.pack(pady=10)

    def select_pdf(self):
        self.pdf_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
        if self.pdf_path:
            self.status.set(f"Selected PDF: {os.path.basename(self.pdf_path)}")
            self.check_ready()

    def select_output(self):
        self.output_folder = filedialog.askdirectory()
        if self.output_folder:
            self.status.set("Output folder selected.")
            self.check_ready()

    def check_ready(self):
        if self.pdf_path and self.output_folder:
            self.start_btn.config(state="normal")
            self.status.set("Ready to start splitting and zipping.")

    def start_processing(self):
        threading.Thread(target=self.process_pdf).start()

    def process_pdf(self):
        try:
            reader = PdfReader(self.pdf_path)
            total_pages = len(reader.pages)
            base_name = os.path.splitext(os.path.basename(self.pdf_path))[0]
            temp_folder = os.path.join(self.output_folder, f"{base_name}_temp")
            os.makedirs(temp_folder, exist_ok=True)

            self.progress["maximum"] = total_pages // 2
            self.status.set("Splitting PDF...")

            for i in range(0, total_pages, 2):
                writer = PdfWriter()
                text = reader.pages[i].extract_text() or ""
                name = extract_name(text) or f"record_{i//2+1}"
                filename = clean_filename(name) + ".pdf"

                writer.add_page(reader.pages[i])
                if i + 1 < total_pages:
                    writer.add_page(reader.pages[i + 1])

                with open(os.path.join(temp_folder, filename), "wb") as f_out:
                    writer.write(f_out)

                self.progress["value"] = i // 2 + 1
                self.master.update_idletasks()

            # Zipping
            self.status.set("Zipping files...")
            zip_path = os.path.join(self.output_folder, f"{base_name}_split.zip")
            with zipfile.ZipFile(zip_path, 'w') as zipf:
                for file in os.listdir(temp_folder):
                    zipf.write(os.path.join(temp_folder, file), arcname=file)

            self.status.set(f"✅ Done! ZIP saved at: {zip_path}")
            messagebox.showinfo("Success", f"ZIP file created:\n{zip_path}")

        except Exception as e:
            self.status.set(f"❌ Error: {str(e)}")
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    root = Tk()
    app = PDFSplitterApp(root)
    root.mainloop()
