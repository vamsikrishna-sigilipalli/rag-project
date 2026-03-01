import os
from PyPDF2 import PdfReader
import docx
from openpyxl import load_workbook
import pandas as pd
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Process different document types and extract text"""

    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        """Extract text from PDF files"""
        try:
            reader = PdfReader(file_path)
            text = ""
            for page_num, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    text += f"Page {page_num + 1}:\n{page_text}\n\n"
            return text.strip()
        except Exception as e:
            logger.error(f"Error reading PDF {file_path}: {str(e)}")
            return f"Error extracting text from PDF: {str(e)}"

    @staticmethod
    def extract_text_from_txt(file_path: str) -> str:
        """Extract text from TXT files"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            logger.error(f"Error reading TXT {file_path}: {str(e)}")
            return f"Error reading text file: {str(e)}"

    @staticmethod
    def extract_text_from_docx(file_path: str) -> str:
        """Extract text from DOCX files"""
        try:
            doc = docx.Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            logger.error(f"Error reading DOCX {file_path}: {str(e)}")
            return f"Error reading DOCX file: {str(e)}"

    @staticmethod
    def extract_text_from_xlsx(file_path: str) -> str:
        """Extract text from Excel files"""
        try:
            workbook = load_workbook(file_path)
            text = ""
            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                text += f"=== Sheet: {sheet_name} ===\n"

                for row_num, row in enumerate(sheet.iter_rows(values_only=True), 1):
                    row_data = []
                    for cell in row:
                        if cell is not None:
                            row_data.append(str(cell))
                    if row_data:
                        text += f"Row {row_num}: {' | '.join(row_data)}\n"
                text += "\n"
            return text.strip()
        except Exception as e:
            logger.error(f"Error reading Excel {file_path}: {str(e)}")
            return f"Error reading Excel file: {str(e)}"

    @staticmethod
    def extract_text_from_csv(file_path: str) -> str:
        """Extract text from CSV files"""
        try:
            df = pd.read_csv(file_path)
            text = f"CSV Data ({len(df)} rows, {len(df.columns)} columns):\n\n"

            # Add column names
            text += f"Columns: {', '.join(df.columns)}\n\n"

            # Add sample data (first 10 rows)
            for idx, row in df.head(10).iterrows():
                row_text = " | ".join([str(val) for val in row.values])
                text += f"Row {idx + 1}: {row_text}\n"

            if len(df) > 10:
                text += f"\n... and {len(df) - 10} more rows"

            return text
        except Exception as e:
            logger.error(f"Error reading CSV {file_path}: {str(e)}")
            return f"Error reading CSV file: {str(e)}"

    def process_document(self, file_path: str, filename: str) -> str:
        """Process document based on file extension"""
        file_extension = filename.split('.')[-1].lower()

        if file_extension == 'pdf':
            return self.extract_text_from_pdf(file_path)
        elif file_extension == 'txt':
            return self.extract_text_from_txt(file_path)
        elif file_extension == 'docx':
            return self.extract_text_from_docx(file_path)
        elif file_extension == 'xlsx':
            return self.extract_text_from_xlsx(file_path)
        elif file_extension == 'csv':
            return self.extract_text_from_csv(file_path)
        else:
            return f"Unsupported file type: {file_extension}. Content extraction not implemented."