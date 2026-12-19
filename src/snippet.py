def make_snippet(text,terms,width=200):
    lower =text.lower()
    positions = [lower.find(term) for term in terms]
    found = [p for p in positions if p != -1]
    if not found:
        return text[:width]
    start = max(0,min(found)-40)
    if start>0:
        start = text.rfind(" ", 0,start)+1
    return text[start:start+width]
