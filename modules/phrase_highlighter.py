"""Escapes user text and highlights only exact spans present in the original message."""
import html

def highlighted_html(message: str, detections: list[dict]) -> str:
    spans = []
    for item in detections:
        phrase = item.get("phrase", "")
        start = 0
        while phrase and (idx := message.lower().find(phrase.lower(), start)) != -1:
            spans.append((idx, idx + len(phrase), item))
            start = idx + len(phrase)
    # Prefer longer spans when overlapping; then render in original order.
    spans.sort(key=lambda x: (x[0], -(x[1] - x[0])))
    selected, end = [], -1
    for span in spans:
        if span[0] >= end:
            selected.append(span)
            end = span[1]
    out, cursor = [], 0
    for start, stop, item in selected:
        out.append(html.escape(message[cursor:start]))
        out.append(f'<mark title="{html.escape(item["reason"], quote=True)}">{html.escape(message[start:stop])}</mark>')
        cursor = stop
    out.append(html.escape(message[cursor:]))
    return "".join(out)
