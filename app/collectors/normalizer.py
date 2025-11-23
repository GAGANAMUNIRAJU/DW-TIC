# app/collectors/normalizer.py
import re
import html
from bs4 import BeautifulSoup

class TextNormalizer:
    """Normalize and canonicalize noisy forum text."""
    def __init__(self):
        # dark-web slang / custom dictionary
        self.replacements = {
            r'\bp@ssw0rd\b': 'password',
            r'\bp@ss\b': 'pass',
            r'\bcredz\b': 'credentials',
            r'\bdumpz\b': 'dumps',
            r'\bcarder\b': 'carder',
            r'(?i)[\[\(]?dot[\]\)]?': '.',
            r'(?i)[\[\(]?at[\]\)]?': '@'
        }
        # simple email obfuscation patterns (a@b DOT com, a (at) b (dot) com)
        self.email_obf_re = re.compile(r'\b([A-Za-z0-9._%+-]+)\s*(?:\(|\[)?\s*(?:at|@)\s*(?:\)|\])?\s*([A-Za-z0-9.-]+)\s*(?:\(|\[)?\s*(?:dot|\.)\s*(?:\)|\])?\s*([A-Za-z]{2,})\b', re.I)

    def strip_html(self, text):
        soup = BeautifulSoup(text or "", "html.parser")
        return soup.get_text(separator=" ")

    def canonicalize_email(self, text):
        # deobfuscate simple patterns
        def repl(m):
            return f"{m.group(1)}@{m.group(2)}.{m.group(3)}"
        return self.email_obf_re.sub(repl, text)

    def deobfuscate(self, text):
        s = text
        for pat, repl in self.replacements.items():
            s = re.sub(pat, repl, s, flags=re.I)
        return s

    def normalize_whitespace(self, text):
        return re.sub(r'\s+', ' ', text).strip()

    def normalize(self, text):
        if not text:
            return ""
        text = html.unescape(text)
        text = self.strip_html(text)
        text = self.canonicalize_email(text)
        text = self.deobfuscate(text)
        text = self.normalize_whitespace(text)
        return text
