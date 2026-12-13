import json
import re
from pypdf import PdfReader

HEADING = re.compile(r"^\s*ARTICLE\s+(\d+)\b.*$", re.IGNORECASE | re.MULTILINE)

def read_pdf(path):
    reader = PdfReader(path)
    full, page_starts = "", []
    for number, page in enumerate(reader.pages, start=1):
        page_starts.append((len(full), number))       # where each page starts in the full text
        full += (page.extract_text() or "") + "\n"
    return full, page_starts

def chunk_by_article(path, treaty, countries):
    full, page_starts = read_pdf(path)
    heads = list(HEADING.finditer(full))
    chunks = []
    for k, m in enumerate(heads):
        start = m.start()
        end = heads[k + 1].start() if k + 1 < len(heads) else len(full)
        text = full[start:end].strip()
        lines = text.splitlines()
        page = max(p for offset, p in page_starts if offset <= start)
        chunks.append({
            "id": f"{countries}-art{m.group(1)}-{k}",
            "treaty": treaty,
            "countries": countries,
            "article": int(m.group(1)),
            "title": lines[1].strip() if len(lines) > 1 else "",
            "page": page,
            "text": text,
        })
    return chunks

all_chunks = (chunk_by_article("data/india_uk.pdf", "India–United Kingdom DTAA", "IN-GB")
              + chunk_by_article("data/india_singapore.pdf", "India–Singapore DTAA", "IN-SG"))

with open("chunks.json", "w", encoding="utf-8") as f:
    json.dump(all_chunks, f, ensure_ascii=False, indent=2)

print("chunks:", len(all_chunks))
print(json.dumps(all_chunks[11], ensure_ascii=False, indent=2)[:800])