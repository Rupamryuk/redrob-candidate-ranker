import zipfile
import xml.etree.ElementTree as ET
import sys
import glob

def extract_text(docx_path):
    try:
        with zipfile.ZipFile(docx_path) as docx:
            xml_content = docx.read('word/document.xml')
            tree = ET.fromstring(xml_content)
            ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            paragraphs = []
            for p in tree.iterfind('.//w:p', ns):
                texts = [node.text for node in p.iterfind('.//w:t', ns) if node.text]
                if texts:
                    paragraphs.append(''.join(texts))
            return '\n'.join(paragraphs)
    except Exception as e:
        return f"Error: {e}"

files = glob.glob("*.docx")
with open("docx_contents.txt", "w", encoding="utf-8") as out:
    for f in files:
        out.write(f"=== START {f} ===\n")
        out.write(extract_text(f) + "\n")
        out.write(f"=== END {f} ===\n\n")
