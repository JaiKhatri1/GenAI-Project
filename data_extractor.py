import os
import pandas as pd
import subprocess
from langchain_google_genai import GoogleGenerativeAI

class ExtractData:
    def __init__(self, file):
        self.file = file

    def read_file(self):
        ext = os.path.splitext(self.file)[-1]
        if ext in [".xlsx", ".xls"]:
            return self.smart_read_excel()
        if ext in [".csv", ".txt"]:
            return self.smart_read_csv()
        if ext in [".docx", ".doc", ".pdf"]:
            return self.smart_read_docx()
        else:
            raise ValueError("Unsupported file type.")
    
    def smart_read_excel(self):
        df_raw = pd.read_excel(self.file, header=None)
        df = df_raw.dropna(axis=1, how='all')
        df = df.dropna(axis=0, how='all')
        header_row = None
        for i, row in df.iterrows():
            if row.notnull().sum() > 1:
                header_row = i
                break
        if header_row is None:
            raise ValueError("Could not detect header row automatically")
        df = pd.read_excel(self.file, skiprows=header_row)
        df = df.dropna(axis=1, how='all')
        return df
    
    def smart_read_csv(self):
        df = pd.read_csv(self.file, header=None, encoding='utf-8')
        df = df.dropna(axis=1, how='all')
        df = df.dropna(axis=0, how='all')
        header_row = None
        for i, row in df.iterrows():
            if row.notnull().sum() > 1:
                header_row = i
                break
        if header_row is None:
            raise ValueError("Could not detect header row automatically")
        df = pd.read_csv(self.file, skiprows=header_row, encoding='utf-8')
        df = df.dropna(axis=1, how='all')
        return df

    def smart_read_docx(self):
        file_name, ext = os.path.splitext(self.file)
        if ext != ".pdf":
            subprocess.run([r"C:\Program Files\LibreOffice\program\soffice.exe", "--headless", "--convert-to", "pdf", "--outdir", "./data", f"./{file_name}{ext}"])
            os.remove(f"./{file_name}{ext}")

file_path = "Book1.xlsx"
E = ExtractData(file_path)
print(E.read_file())




"""
The file getting uploaded must:
    - Columns name should always be fully string.
    - Must be a single sheet if their are multiple sheets than we will consider only 1st one.

"""