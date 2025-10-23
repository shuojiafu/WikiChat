"""
Template for preprocessing custom corpus data into WikiChat format.

This script shows how to convert your documents into the Block format required by WikiChat.
Choose the example that matches your data source and adapt it accordingly.

REQUIRED OUTPUT FORMAT:
- Each document should be split into Block objects
- Blocks are saved as JSONL (one JSON object per line)
- Each Block must have: document_title, section_title, content
- Optional fields: url, last_edit_date, block_metadata

EXAMPLES PROVIDED:
1. Text files in a directory
2. PDF documents
3. JSON/JSONL data
4. CSV data
5. Web scraping
6. Database queries
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import List, Optional
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, "./")

from preprocessing.block import Block, BlockLanguage, BlockType
from tqdm import tqdm


# ==============================================================================
# EXAMPLE 1: Process Text Files from a Directory
# ==============================================================================

def preprocess_text_files(input_dir: str, output_file: str, language: str = "en"):
    """
    Process plain text files in a directory.
    Each file becomes a document, split into blocks by paragraphs.

    Usage:
        python preprocess_custom_corpus_template.py \\
            --mode text_files \\
            --input_dir /path/to/text/files \\
            --output_file data/my_corpus.jsonl
    """
    blocks = []
    text_files = list(Path(input_dir).glob("**/*.txt"))

    print(f"Processing {len(text_files)} text files...")

    for file_path in tqdm(text_files):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            document_title = file_path.stem.replace("_", " ").title()

            # Split by double newlines (paragraphs)
            paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]

            # Create blocks for each paragraph or group of paragraphs
            for i, paragraph in enumerate(paragraphs):
                # Skip very short paragraphs
                if len(paragraph) < 50:
                    continue

                # Optional: combine consecutive small paragraphs
                combined_content = paragraph

                # Create section title (optional - can be empty string)
                section_title = f"Section {i+1}" if len(paragraphs) > 1 else ""

                block = Block(
                    document_title=document_title,
                    section_title=section_title,
                    content=combined_content,
                    url=f"file://{file_path.absolute()}",
                    last_edit_date=datetime.fromtimestamp(file_path.stat().st_mtime),
                    block_metadata={
                        "language": language,
                        "type": BlockType.TEXT,
                        "source_file": str(file_path)
                    }
                )
                blocks.append(block)

        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            continue

    # Save blocks
    save_blocks_to_jsonl(blocks, output_file)
    print(f"Saved {len(blocks)} blocks to {output_file}")


# ==============================================================================
# EXAMPLE 2: Process PDF Documents
# ==============================================================================

def preprocess_pdf_files(input_dir: str, output_file: str, language: str = "en"):
    """
    Process PDF files using PyPDF2 or pdfplumber.

    Install: pip install pypdf2 pdfplumber

    Usage:
        python preprocess_custom_corpus_template.py \\
            --mode pdf_files \\
            --input_dir /path/to/pdfs \\
            --output_file data/my_corpus.jsonl
    """
    try:
        import pdfplumber
    except ImportError:
        print("Please install pdfplumber: pip install pdfplumber")
        return

    blocks = []
    pdf_files = list(Path(input_dir).glob("**/*.pdf"))

    print(f"Processing {len(pdf_files)} PDF files...")

    for pdf_path in tqdm(pdf_files):
        try:
            with pdfplumber.open(pdf_path) as pdf:
                document_title = pdf_path.stem.replace("_", " ").title()

                for page_num, page in enumerate(pdf.pages, 1):
                    text = page.extract_text()

                    if not text or len(text.strip()) < 50:
                        continue

                    # Split into paragraphs
                    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

                    for para_num, paragraph in enumerate(paragraphs):
                        if len(paragraph) < 50:
                            continue

                        block = Block(
                            document_title=document_title,
                            section_title=f"Page {page_num}",
                            content=paragraph,
                            url=f"file://{pdf_path.absolute()}#page={page_num}",
                            block_metadata={
                                "language": language,
                                "type": BlockType.TEXT,
                                "page_number": page_num
                            }
                        )
                        blocks.append(block)

        except Exception as e:
            print(f"Error processing {pdf_path}: {e}")
            continue

    save_blocks_to_jsonl(blocks, output_file)
    print(f"Saved {len(blocks)} blocks to {output_file}")


# ==============================================================================
# EXAMPLE 3: Process JSON/JSONL Data
# ==============================================================================

def preprocess_json_data(input_file: str, output_file: str, language: str = "en"):
    """
    Process structured JSON/JSONL data.

    Expected format (customize as needed):
    {
        "title": "Document Title",
        "content": "Full text content...",
        "url": "https://example.com/doc",
        "date": "2024-01-01",
        "sections": [
            {"heading": "Section 1", "text": "..."},
            {"heading": "Section 2", "text": "..."}
        ]
    }

    Usage:
        python preprocess_custom_corpus_template.py \\
            --mode json_data \\
            --input_file data/input.jsonl \\
            --output_file data/my_corpus.jsonl
    """
    blocks = []

    with open(input_file, 'r', encoding='utf-8') as f:
        # Handle both JSONL (one object per line) and JSON array
        first_char = f.read(1)
        f.seek(0)

        if first_char == '[':
            # JSON array
            data = json.load(f)
        else:
            # JSONL
            data = [json.loads(line) for line in f if line.strip()]

    print(f"Processing {len(data)} JSON documents...")

    for doc in tqdm(data):
        document_title = doc.get("title", "Untitled")

        # Option 1: Use full content as single block
        if "content" in doc and not doc.get("sections"):
            block = Block(
                document_title=document_title,
                section_title="",
                content=doc["content"],
                url=doc.get("url"),
                last_edit_date=parse_date(doc.get("date")),
                block_metadata={
                    "language": language,
                    "type": BlockType.TEXT
                }
            )
            blocks.append(block)

        # Option 2: Split by sections if available
        elif "sections" in doc:
            for section in doc["sections"]:
                block = Block(
                    document_title=document_title,
                    section_title=section.get("heading", ""),
                    content=section.get("text", ""),
                    url=doc.get("url"),
                    last_edit_date=parse_date(doc.get("date")),
                    block_metadata={
                        "language": language,
                        "type": BlockType.TEXT
                    }
                )
                blocks.append(block)

    save_blocks_to_jsonl(blocks, output_file)
    print(f"Saved {len(blocks)} blocks to {output_file}")


# ==============================================================================
# EXAMPLE 4: Process CSV Data
# ==============================================================================

def preprocess_csv_data(input_file: str, output_file: str, language: str = "en"):
    """
    Process CSV data (e.g., FAQs, product descriptions, support tickets).

    Expected columns (customize as needed):
    - title: Document/item title
    - content: Main text content
    - category: Optional category/section
    - url: Optional URL

    Usage:
        python preprocess_custom_corpus_template.py \\
            --mode csv_data \\
            --input_file data/input.csv \\
            --output_file data/my_corpus.jsonl
    """
    try:
        import pandas as pd
    except ImportError:
        print("Please install pandas: pip install pandas")
        return

    df = pd.read_csv(input_file)
    blocks = []

    print(f"Processing {len(df)} CSV rows...")

    for idx, row in tqdm(df.iterrows(), total=len(df)):
        # Customize these column names to match your CSV
        document_title = row.get("title", f"Document {idx}")
        content = row.get("content", row.get("text", ""))
        section_title = row.get("category", row.get("section", ""))
        url = row.get("url", None)

        if not content or len(str(content).strip()) < 10:
            continue

        block = Block(
            document_title=str(document_title),
            section_title=str(section_title) if section_title else "",
            content=str(content),
            url=str(url) if url and pd.notna(url) else None,
            block_metadata={
                "language": language,
                "type": BlockType.TEXT
            }
        )
        blocks.append(block)

    save_blocks_to_jsonl(blocks, output_file)
    print(f"Saved {len(blocks)} blocks to {output_file}")


# ==============================================================================
# EXAMPLE 5: Web Scraping
# ==============================================================================

def preprocess_web_scraping(urls_file: str, output_file: str, language: str = "en"):
    """
    Scrape web pages and convert to blocks.

    Install: pip install beautifulsoup4 requests

    urls_file: Text file with one URL per line

    Usage:
        python preprocess_custom_corpus_template.py \\
            --mode web_scraping \\
            --input_file urls.txt \\
            --output_file data/my_corpus.jsonl
    """
    try:
        import requests
        from bs4 import BeautifulSoup
    except ImportError:
        print("Please install: pip install beautifulsoup4 requests")
        return

    with open(urls_file, 'r') as f:
        urls = [line.strip() for line in f if line.strip()]

    blocks = []

    print(f"Scraping {len(urls)} URLs...")

    for url in tqdm(urls):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')

            # Extract title
            title = soup.find('title')
            document_title = title.get_text() if title else url

            # Extract main content (customize selectors for your site)
            # Try common content containers
            content_div = (
                soup.find('article') or
                soup.find('main') or
                soup.find('div', class_='content') or
                soup.find('body')
            )

            # Extract paragraphs
            paragraphs = content_div.find_all('p') if content_div else []

            # Extract headings for sections
            current_section = ""
            section_content = []

            for elem in content_div.find_all(['h1', 'h2', 'h3', 'p']):
                if elem.name in ['h1', 'h2', 'h3']:
                    # Save previous section
                    if section_content:
                        block = Block(
                            document_title=document_title,
                            section_title=current_section,
                            content="\n\n".join(section_content),
                            url=url,
                            block_metadata={
                                "language": language,
                                "type": BlockType.TEXT
                            }
                        )
                        blocks.append(block)

                    # Start new section
                    current_section = elem.get_text().strip()
                    section_content = []
                elif elem.name == 'p':
                    text = elem.get_text().strip()
                    if len(text) > 30:  # Skip very short paragraphs
                        section_content.append(text)

            # Save last section
            if section_content:
                block = Block(
                    document_title=document_title,
                    section_title=current_section,
                    content="\n\n".join(section_content),
                    url=url,
                    block_metadata={
                        "language": language,
                        "type": BlockType.TEXT
                    }
                )
                blocks.append(block)

        except Exception as e:
            print(f"Error scraping {url}: {e}")
            continue

    save_blocks_to_jsonl(blocks, output_file)
    print(f"Saved {len(blocks)} blocks to {output_file}")


# ==============================================================================
# EXAMPLE 6: Database Query
# ==============================================================================

def preprocess_database(connection_string: str, query: str, output_file: str, language: str = "en"):
    """
    Query database and convert results to blocks.

    Install: pip install sqlalchemy (+ your database driver)

    Usage:
        python preprocess_custom_corpus_template.py \\
            --mode database \\
            --connection_string "postgresql://user:pass@localhost/db" \\
            --query "SELECT title, content, category FROM documents" \\
            --output_file data/my_corpus.jsonl
    """
    try:
        from sqlalchemy import create_engine, text
    except ImportError:
        print("Please install sqlalchemy: pip install sqlalchemy")
        return

    engine = create_engine(connection_string)
    blocks = []

    print(f"Executing query...")

    with engine.connect() as conn:
        result = conn.execute(text(query))
        rows = result.fetchall()

        print(f"Processing {len(rows)} database rows...")

        for row in tqdm(rows):
            # Customize column access based on your query
            row_dict = dict(row._mapping)

            document_title = row_dict.get("title", "Untitled")
            content = row_dict.get("content", row_dict.get("text", ""))
            section_title = row_dict.get("category", row_dict.get("section", ""))
            url = row_dict.get("url", None)

            if not content or len(str(content).strip()) < 10:
                continue

            block = Block(
                document_title=str(document_title),
                section_title=str(section_title) if section_title else "",
                content=str(content),
                url=str(url) if url else None,
                block_metadata={
                    "language": language,
                    "type": BlockType.TEXT
                }
            )
            blocks.append(block)

    save_blocks_to_jsonl(blocks, output_file)
    print(f"Saved {len(blocks)} blocks to {output_file}")


# ==============================================================================
# Helper Functions
# ==============================================================================

def save_blocks_to_jsonl(blocks: List[Block], output_file: str):
    """Save blocks to JSONL file."""
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        for block in blocks:
            # Convert Block to dict and write as JSON line
            block_dict = block.model_dump(mode='json')
            f.write(json.dumps(block_dict, ensure_ascii=False) + '\n')


def parse_date(date_str: Optional[str]) -> Optional[datetime]:
    """Parse date string to datetime object."""
    if not date_str:
        return None

    try:
        # Try common date formats
        for fmt in ["%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S"]:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        return None
    except Exception:
        return None


# ==============================================================================
# Main Entry Point
# ==============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Convert custom corpus to WikiChat Block format"
    )
    parser.add_argument(
        "--mode",
        type=str,
        required=True,
        choices=["text_files", "pdf_files", "json_data", "csv_data", "web_scraping", "database"],
        help="Processing mode"
    )
    parser.add_argument(
        "--input_dir",
        type=str,
        help="Input directory (for text_files, pdf_files)"
    )
    parser.add_argument(
        "--input_file",
        type=str,
        help="Input file (for json_data, csv_data, web_scraping)"
    )
    parser.add_argument(
        "--connection_string",
        type=str,
        help="Database connection string (for database mode)"
    )
    parser.add_argument(
        "--query",
        type=str,
        help="SQL query (for database mode)"
    )
    parser.add_argument(
        "--output_file",
        type=str,
        required=True,
        help="Output JSONL file path"
    )
    parser.add_argument(
        "--language",
        type=str,
        default="en",
        help="Language code (default: en)"
    )

    args = parser.parse_args()

    # Route to appropriate preprocessing function
    if args.mode == "text_files":
        if not args.input_dir:
            parser.error("--input_dir required for text_files mode")
        preprocess_text_files(args.input_dir, args.output_file, args.language)

    elif args.mode == "pdf_files":
        if not args.input_dir:
            parser.error("--input_dir required for pdf_files mode")
        preprocess_pdf_files(args.input_dir, args.output_file, args.language)

    elif args.mode == "json_data":
        if not args.input_file:
            parser.error("--input_file required for json_data mode")
        preprocess_json_data(args.input_file, args.output_file, args.language)

    elif args.mode == "csv_data":
        if not args.input_file:
            parser.error("--input_file required for csv_data mode")
        preprocess_csv_data(args.input_file, args.output_file, args.language)

    elif args.mode == "web_scraping":
        if not args.input_file:
            parser.error("--input_file required for web_scraping mode")
        preprocess_web_scraping(args.input_file, args.output_file, args.language)

    elif args.mode == "database":
        if not args.connection_string or not args.query:
            parser.error("--connection_string and --query required for database mode")
        preprocess_database(args.connection_string, args.query, args.output_file, args.language)


if __name__ == "__main__":
    main()
