import os
import re
from typing import Optional, Dict, Any, Tuple, List
import fitz
import pdfplumber
from pathlib import Path


class PDFParser:
    def __init__(self):
        pass

    def parse(self, file_path: str, use_plumber: bool = False) -> Dict[str, Any]:
        if use_plumber:
            return self._parse_with_plumber(file_path)
        else:
            return self._parse_with_fitz(file_path)

    def _parse_with_fitz(self, file_path: str) -> Dict[str, Any]:
        doc = fitz.open(file_path)
        result = {
            "metadata": self._extract_metadata_fitz(doc),
            "text": self._extract_text_fitz(doc),
            "pages": [],
            "total_pages": len(doc)
        }

        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            page_text = page.get_text()
            result["pages"].append({
                "page_number": page_num + 1,
                "text": page_text
            })

        doc.close()
        return result

    def _parse_with_plumber(self, file_path: str) -> Dict[str, Any]:
        with pdfplumber.open(file_path) as pdf:
            result = {
                "metadata": self._extract_metadata_plumber(pdf),
                "text": "",
                "pages": [],
                "total_pages": len(pdf.pages)
            }

            full_text = []
            for page_num, page in enumerate(pdf.pages):
                page_text = page.extract_text() or ""
                full_text.append(page_text)
                result["pages"].append({
                    "page_number": page_num + 1,
                    "text": page_text
                })

            result["text"] = "\n\n".join(full_text)

        return result

    def _extract_metadata_fitz(self, doc) -> Dict[str, Any]:
        meta = doc.metadata
        return {
            "title": meta.get("title") or "",
            "author": meta.get("author") or "",
            "subject": meta.get("subject") or "",
            "keywords": meta.get("keywords") or "",
            "creator": meta.get("creator") or "",
            "producer": meta.get("producer") or "",
            "creation_date": str(meta.get("creationDate")) if meta.get("creationDate") else "",
            "mod_date": str(meta.get("modDate")) if meta.get("modDate") else ""
        }

    def _extract_metadata_plumber(self, pdf) -> Dict[str, Any]:
        meta = pdf.metadata or {}
        return {
            "title": meta.get("Title") or "",
            "author": meta.get("Author") or "",
            "subject": meta.get("Subject") or "",
            "keywords": meta.get("Keywords") or "",
            "creator": meta.get("Creator") or "",
            "producer": meta.get("Producer") or "",
            "creation_date": str(meta.get("CreationDate")) if meta.get("CreationDate") else "",
            "mod_date": str(meta.get("ModDate")) if meta.get("ModDate") else ""
        }

    def _extract_text_fitz(self, doc) -> str:
        full_text = []
        for page in doc:
            text = page.get_text()
            full_text.append(text)
        return "\n\n".join(full_text)

    def extract_structured_info(self, text: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        result = {
            "title": metadata.get("title") or "",
            "authors": metadata.get("author") or "",
            "abstract": "",
            "keywords": metadata.get("keywords") or "",
            "introduction": "",
            "methodology": "",
            "results": "",
            "discussion": "",
            "conclusions": "",
            "references": "",
            "sections": []
        }

        result["title"] = self._extract_title(text, result["title"])
        result["authors"] = self._extract_authors(text, result["authors"])
        result["abstract"] = self._extract_abstract(text)
        result["keywords"] = self._extract_keywords(text, result["keywords"])

        sections = self._extract_sections(text)
        result["sections"] = sections

        for section in sections:
            section_name = section["name"].lower()
            section_text = section["text"]

            if "introduction" in section_name:
                result["introduction"] = section_text
            elif "method" in section_name or "methodology" in section_name:
                result["methodology"] = section_text
            elif "result" in section_name:
                result["results"] = section_text
            elif "discussion" in section_name:
                result["discussion"] = section_text
            elif "conclusion" in section_name:
                result["conclusions"] = section_text
            elif "reference" in section_name:
                result["references"] = section_text

        return result

    def _extract_title(self, text: str, existing_title: str) -> str:
        if existing_title and len(existing_title) > 5:
            return existing_title.strip()

        lines = text.split('\n')
        for i, line in enumerate(lines[:20]):
            line = line.strip()
            if len(line) > 10 and len(line) < 200:
                if not any(kw in line.lower() for kw in ['abstract', 'introduction', 'method', 'result']):
                    return line

        return ""

    def _extract_authors(self, text: str, existing_authors: str) -> str:
        if existing_authors and len(existing_authors) > 2:
            return existing_authors.strip()

        patterns = [
            r'(?:authors?|by)\s*[:：]?\s*(.+?)(?=\n\n|\n[A-Z][a-z])',
            r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)(?:,|\s+et\s+al\.|$)',
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                return match.group(1).strip()

        return ""

    def _extract_abstract(self, text: str) -> str:
        patterns = [
            r'(?:abstract|summary)\s*[:：]?\s*(.+?)(?=\n\n\s*(?:1\.\s*Introduction|Keywords?|1\s*Introduction|I\.\s*Introduction))',
            r'(?:abstract|summary)\s*[:：]?\s*(.+?)(?=\n{2,}\s*[A-Z][a-z])',
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                abstract = match.group(1).strip()
                if len(abstract) > 50:
                    return abstract

        return ""

    def _extract_keywords(self, text: str, existing_keywords: str) -> str:
        if existing_keywords and len(existing_keywords) > 2:
            return existing_keywords.strip()

        patterns = [
            r'(?:keywords?|key\s+words|index\s+terms)\s*[:：]?\s*(.+?)(?=\n\n|\n\s*(?:1\.|I\.|\d+[.．]|Introduction))',
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                return match.group(1).strip()

        return ""

    def _extract_sections(self, text: str) -> List[Dict[str, Any]]:
        sections = []

        section_patterns = [
            r'^(?:\d+\.\s*|\d+\s+|I{1,3}\.\s*)([A-Z][A-Za-z\s\-]+?)(?:\n|\s*\n)',
            r'^([A-Z][A-Z\s\-]{3,})(?:\n|\s*\n)',
        ]

        lines = text.split('\n')
        current_section = None
        current_text = []

        for line in lines:
            line = line.strip()

            is_section_header = False
            for pattern in section_patterns:
                match = re.match(pattern, line, re.MULTILINE)
                if match:
                    is_section_header = True
                    section_name = match.group(1).strip()

                    if current_section and current_text:
                        sections.append({
                            "name": current_section,
                            "text": "\n".join(current_text).strip()
                        })

                    current_section = section_name
                    current_text = []
                    break

            if not is_section_header and current_section:
                if line:
                    current_text.append(line)

        if current_section and current_text:
            sections.append({
                "name": current_section,
                "text": "\n".join(current_text).strip()
            })

        return sections

    def clean_text(self, text: str) -> str:
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r'[ \t]+', ' ', text)
        text = re.sub(r'(\w)-\n(\w)', r'\1\2', text)
        text = text.strip()

        return text
