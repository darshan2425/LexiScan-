import re
from typing import List, Dict, Any


class GrammarChecker:

    def __init__(self):
        self._rules = self._build_rules()

    # ── PUBLIC API ─────────────────────────────────────────────

    def check(self, text: str) -> List[Dict[str, Any]]:
        issues = []
        for rule_fn in self._rules:
            issues.extend(rule_fn(text))
        return issues

    # ── RULE REGISTRATION ─────────────────────────────────────

    def _build_rules(self):
        return [
            self._rule_double_word,
            self._rule_article_vowel,
            self._rule_article_consonant,
            self._rule_subject_verb,
            self._rule_your_youre,
            self._rule_their_there,
            self._rule_its_its,
            self._rule_missing_space,
            self._rule_double_punctuation,

            # 🔥 NEW RULES
            self._rule_capital_start,
            self._rule_full_stop,
        ]

    # ── RULES ────────────────────────────────────────────────

    def _rule_double_word(self, text):
        issues = []
        for m in re.finditer(r'\b(\w+)\s+\1\b', text, re.IGNORECASE):
            issues.append({
                "rule": "Double word repetition",
                "found": m.group(0),
                "suggestion": m.group(1),
                "explanation": f'The word "{m.group(1)}" is repeated.',
                "position": m.start(),
            })
        return issues

    def _rule_article_vowel(self, text):
        issues = []
        for m in re.finditer(r'\ba\s+([aeiouAEIOU]\w*)', text):
            issues.append({
                "rule": "Incorrect article (a/an)",
                "found": m.group(0),
                "suggestion": "an " + m.group(1),
                "explanation": "Use 'an' before vowel sounds.",
                "position": m.start(),
            })
        return issues

    def _rule_article_consonant(self, text):
        issues = []
        for m in re.finditer(r'\ban\s+([bcdfghjklmnpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ]\w*)', text):
            issues.append({
                "rule": "Incorrect article (an/a)",
                "found": m.group(0),
                "suggestion": "a " + m.group(1),
                "explanation": "Use 'a' before consonant sounds.",
                "position": m.start(),
            })
        return issues

    def _rule_subject_verb(self, text):
        issues = []

        patterns = [
            (r"\b(he|she|it)\s+dont\b", "doesn't", "Use 'doesn't' with he/she/it."),
            (r"\b(i)\s+doesn't\b", "don't", "Use 'don't' with I."),
            (r"\b(they|we|you)\s+doesn't\b", "don't", "Use 'don't' with they/we/you."),
            (r"\b(he|she|it)\s+were\b", "was", "Use 'was' with he/she/it."),
            (r"\b(i)\s+are\b", "am", "Use 'am' with I."),
            (r"\b(he|she|it)\s+are\b", "is", "Use 'is' with he/she/it."),
        ]

        for pat, fix, expl in patterns:
            for m in re.finditer(pat, text, re.IGNORECASE):
                issues.append({
                    "rule": "Subject–verb agreement",
                    "found": m.group(0),
                    "suggestion": m.group(1) + " " + fix,
                    "explanation": expl,
                    "position": m.start(),
                })
        return issues

    def _rule_your_youre(self, text):
        issues = []
        for m in re.finditer(r'\byour\s+(is|are|going|doing|trying|making)\b', text, re.IGNORECASE):
            issues.append({
                "rule": "your / you're confusion",
                "found": m.group(0),
                "suggestion": "you're " + m.group(1),
                "explanation": "'your' is possessive; 'you're' = you are.",
                "position": m.start(),
            })
        return issues

    def _rule_their_there(self, text):
        issues = []
        for m in re.finditer(r'\bthere\s+(house|car|book|bag|home|office|friend|family|phone)\b', text, re.IGNORECASE):
            issues.append({
                "rule": "their / there confusion",
                "found": m.group(0),
                "suggestion": "their " + m.group(1),
                "explanation": "'their' shows possession; 'there' is a place.",
                "position": m.start(),
            })
        return issues

    def _rule_its_its(self, text):
        issues = []
        for m in re.finditer(r"\bit's\s+\w+\s+(is|was|are|were)\b", text, re.IGNORECASE):
            issues.append({
                "rule": "its / it's confusion",
                "found": m.group(0),
                "suggestion": "its ...",
                "explanation": "'it's' = it is; 'its' is possessive.",
                "position": m.start(),
            })
        return issues

    def _rule_missing_space(self, text):
        issues = []
        for m in re.finditer(r'[,;:!?][A-Za-z]', text):
            issues.append({
                "rule": "Missing space after punctuation",
                "found": m.group(0),
                "suggestion": m.group(0)[0] + " " + m.group(0)[1],
                "explanation": "Add space after punctuation.",
                "position": m.start(),
            })
        return issues

    def _rule_double_punctuation(self, text):
        issues = []
        for m in re.finditer(r'([.!?,;:])\1+', text):
            issues.append({
                "rule": "Double punctuation",
                "found": m.group(0),
                "suggestion": m.group(1),
                "explanation": "Avoid repeating punctuation.",
                "position": m.start(),
            })
        return issues

    # 🔥 NEW RULES

    def _rule_capital_start(self, text):
        issues = []
        sentences = re.split(r'[.!?]', text)

        for s in sentences:
            s = s.strip()
            if s and not s[0].isupper():
                issues.append({
                    "rule": "Capitalization",
                    "found": s[:15],
                    "suggestion": s.capitalize(),
                    "explanation": "Sentence should start with a capital letter.",
                    "position": 0,
                })
        return issues

    def _rule_full_stop(self, text):
        issues = []
        if not text.strip().endswith(('.', '!', '?')):
            issues.append({
                "rule": "Missing punctuation",
                "found": text[-10:],
                "suggestion": text + ".",
                "explanation": "Sentence should end with proper punctuation.",
                "position": len(text),
            })
        return issues