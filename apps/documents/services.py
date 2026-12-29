from pypdf import PdfReader
import pandas as pd

class DocumentReader:

    @staticmethod
    def read(document):
        with open(document.file.path, "r", encoding="utf-8") as f:
            return f.read()

    @staticmethod
    def read_pdf(document) -> str:
        """
        Read and extract text from a PDF document.
        """
        with open(document.file.path, "rb") as f:
            reader = PdfReader(f)
            print(f"Pages: {len(reader.pages)}")
            return "".join((page.extract_text() or "") for page in reader.pages)
        
    @staticmethod
    def read_csv(document) -> pd.DataFrame:
        """
        Read and extract data from a CSV document.
        """
        df = pd.read_csv(document.file.path)
        return df



class DocumentWriter:

    @staticmethod
    def write_text(document, content: str):
        with open(document.file.path, "w", encoding="utf-8") as f:
            f.write(content)

    @staticmethod
    def write_csv(document, df: pd.DataFrame):
        df.to_csv(document.file.path, index=False)