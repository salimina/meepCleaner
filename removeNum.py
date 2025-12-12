# save as clean_vtt.py
import re
import sys
from pathlib import Path

ARROW = re.compile(r'\s*-->\s*')
CUE_RANGE = re.compile(
    r'^\s*\d{1,2}:\d{2}(?::\d{2}(?:[.,]\d{1,3})?)?\s*-->\s*'
    r'\d{1,2}:\d{2}(?::\d{2}(?:[.,]\d{1,3})?)?.*$',
    re.MULTILINE
)
CUE_NUMBER = re.compile(r'^\s*\d+\s*$', re.MULTILINE)
HEADER = re.compile(r'^\s*WEBVTT.*(?:\r?\n)+', re.IGNORECASE | re.MULTILINE)
SETTINGS = re.compile(r'^\s*(?:position|align|size|line):[^\n]*$', re.IGNORECASE | re.MULTILINE)
LONE_TIMESTAMP = re.compile(r'^\s*\d{1,2}:\d{2}(?::\d{2}(?:[.,]\d{1,3})?)?\s*$', re.MULTILINE)

def clean_transcript_text(text: str) -> str:
    # Drop BOM and header
    text = text.lstrip("\ufeff")
    text = HEADER.sub('', text)

    # Remove cue numbers and full cue time ranges
    text = CUE_NUMBER.sub('', text)
    text = CUE_RANGE.sub('', text)

    # Nuke any arrows anywhere (even if touching words/newlines)
    text = ARROW.sub(' ', text)

    # Remove any leftover lines that are *just* a timestamp
    text = LONE_TIMESTAMP.sub('', text)

    # Remove common VTT setting lines
    text = SETTINGS.sub('', text)

    # Normalize whitespace
    text = re.sub(r'[ \t]+', ' ', text)     # collapse spaces/tabs
    text = re.sub(r' *\n+', '\n', text)     # trim spaces before newlines
    text = re.sub(r'\n+', ' ', text)        # join lines into flowing text
    text = re.sub(r'\s{2,}', ' ', text)     # collapse any doubles again
    return text.strip()

def clean_transcript_file(inp: str, outp: str) -> None:
    src = Path(inp).read_text(encoding='utf-8', errors='ignore')
    cleaned = clean_transcript_text(src)
    Path(outp).write_text(cleaned, encoding='utf-8')

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 removeNum.py <input.txt|.vtt> <output.txt>")
        sys.exit(1)
    clean_transcript_file(sys.argv[1], sys.argv[2])
    print(f"Cleaned -> {sys.argv[2]}")
