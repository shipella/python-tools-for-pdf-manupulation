import os
import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd

class PDFRenamerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Batch PDF Renamer (Excel Driven)")
        self.root.geometry("500x300")

        self.pdf_folder = ""
        self.excel_path = ""

        # UI elements
        tk.Label(root, text="Batch Rename PDF Files", font=("Arial", 14, "bold")).pack(pady=10)

        tk.Button(root, text="1. Select Folder with PDFs", command=self.select_pdf_folder).pack(pady=5)
        self.folder_label = tk.Label(root, text="No folder selected", fg="gray")
        self.folder_label.pack()

        tk.Button(root, text="2. Select Excel File (Column A)", command=self.select_excel_file).pack(pady=5)
        self.excel_label = tk.Label(root, text="No Excel file selected", fg="gray")
        self.excel_label.pack()

        tk.Button(root, text="3. Rename PDFs", bg="green", fg="white", command=self.rename_pdfs).pack(pady=15)

        self.status = tk.Label(root, text="", fg="blue")
        self.status.pack()

    def select_pdf_folder(self):
        folder = filedialog.askdirectory(title="Select Folder with PDF Files")
        if folder:
            self.pdf_folder = folder
            self.folder_label.config(text=folder, fg="black")

    def select_excel_file(self):
        path = filedialog.askopenfilename(title="Select Excel File", filetypes=[("Excel files", "*.xlsx *.xls")])
        if path:
            self.excel_path = path
            self.excel_label.config(text=path, fg="black")

    def rename_pdfs(self):
        if not self.pdf_folder or not self.excel_path:
            messagebox.showwarning("Missing Info", "Please select both a folder and an Excel file.")
            return

        try:
            # Load names from Excel (Column A)
            names = pd.read_excel(self.excel_path).iloc[:, 0].dropna().tolist()

            # Get list of PDF files and sort by creation time (oldest first)
            pdf_files = [
                f for f in os.listdir(self.pdf_folder)
                if f.lower().endswith('.pdf') and os.path.isfile(os.path.join(self.pdf_folder, f))
            ]
            pdf_files.sort(key=lambda f: os.path.getctime(os.path.join(self.pdf_folder, f)))

            if len(pdf_files) != len(names):
                messagebox.showwarning("Mismatch", f"Number of PDFs ({len(pdf_files)}) does not match names in Excel ({len(names)}).")
                return

            renamed_count = 0
            for i in range(len(pdf_files)):
                old_name = pdf_files[i]
                new_name = f"{names[i]}.pdf"

                old_path = os.path.join(self.pdf_folder, old_name)
                new_path = os.path.join(self.pdf_folder, new_name)

                # Avoid overwriting if file exists
                if os.path.exists(new_path):
                    base, ext = os.path.splitext(new_name)
                    new_name = f"{base}_{i}{ext}"
                    new_path = os.path.join(self.pdf_folder, new_name)

                os.rename(old_path, new_path)
                renamed_count += 1

            self.status.config(text=f"Renamed {renamed_count} PDF files.", fg="green")

        except Exception as e:
            self.status.config(text=f"Error: {e}", fg="red")


# Run the app
if __name__ == "__main__":
    root = tk.Tk()
    app = PDFRenamerApp(root)
    root.mainloop()
