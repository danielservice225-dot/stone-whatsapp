from pathlib import Path
from .config import settings

def retrieve(query: str, max_chars: int = 5000) -> str:
    root = Path(settings.knowledge_dir)
    if not root.exists():
        return ""
    terms = {w.lower().strip(".,!?;:()[]") for w in query.split() if len(w) > 3}
    ranked = []
    for path in root.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".txt", ".md"}:
            try:
                content = path.read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                continue
            score = sum(content.lower().count(term) for term in terms)
            if score:
                ranked.append((score, path.name, content))
    ranked.sort(key=lambda item: item[0], reverse=True)
    chunks, used = [], 0
    for _, name, content in ranked[:3]:
        chunk = f"[{name}]\n{content[:1800]}"
        if used + len(chunk) > max_chars:
            break
        chunks.append(chunk)
        used += len(chunk)
    return "\n\n".join(chunks)
