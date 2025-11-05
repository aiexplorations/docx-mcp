# Copyright (c) 2024 Rajesh
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

"""Document handling utilities."""


from docx import Document

from ..exceptions import DocumentError
from .path_utils import validate_docx_file


def safe_open_document(file_path: str) -> Document:
    """Safely open a Word document."""
    try:
        path = validate_docx_file(file_path)
        doc = Document(str(path))
        return doc
    except DocumentError:
        raise
    except Exception as e:
        raise DocumentError(f"Failed to open document: {str(e)}", file_path)


def safe_save_document(doc: Document, file_path: str) -> None:
    """Safely save a Word document."""
    try:
        from .path_utils import ensure_parent_dir_exists

        path = ensure_parent_dir_exists(file_path)
        doc.save(str(path))
    except DocumentError:
        raise
    except Exception as e:
        raise DocumentError(f"Failed to save document: {str(e)}", file_path)


def get_document_info(file_path: str) -> dict:
    """Get metadata about a document."""
    try:
        doc = safe_open_document(file_path)

        # Count elements
        paragraph_count = len(doc.paragraphs)
        table_count = len(doc.tables)
        image_count = sum(
            1 for rel in doc.part.rels.values()
            if "image" in rel.target_ref
        )

        # Get document properties
        props = doc.core_properties

        return {
            "paragraphs": paragraph_count,
            "tables": table_count,
            "images": image_count,
            "properties": {
                "title": props.title or "",
                "subject": props.subject or "",
                "author": props.author or "",
                "keywords": props.keywords or "",
                "comments": props.comments or "",
            },
        }
    except DocumentError:
        raise
    except Exception as e:
        raise DocumentError(f"Failed to get document info: {str(e)}", file_path)


def extract_all_text(file_path: str) -> str:
    """Extract all text from a document."""
    try:
        doc = safe_open_document(file_path)
        text_parts = []

        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)

        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text_parts.append(cell.text)

        return "\n".join(text_parts)
    except DocumentError:
        raise
    except Exception as e:
        raise DocumentError(f"Failed to extract text: {str(e)}", file_path)


def count_words(text: str) -> int:
    """Count words in text."""
    return len(text.split())
