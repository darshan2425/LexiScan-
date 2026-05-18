"""
report_generator.py  –  Structured Analysis Report
====================================================
Produces a plain-text report summarising the full compiler pipeline output.
"""

from datetime import datetime
from typing import List, Dict, Any
from lexer import Token, TokenType


def generate_report(
    original_text: str,
    tokens:        List[Token],
    spell_errors:  List[Dict[str, Any]],
    gram_issues:   List[Dict[str, Any]],
    corrected:     str,
    accuracy:      float,
) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    token_counts: Dict[str, int] = {}
    for t in tokens:
        key = t.type.name
        token_counts[key] = token_counts.get(key, 0) + 1

    lines = [
        "=" * 72,
        "  LEXISCAN — English Spelling Analyzer  |  Full Analysis Report",
        f"  Generated : {now}",
        "=" * 72,
        "",
        "─── INPUT STATISTICS ────────────────────────────────────────────────",
        f"  Characters  : {len(original_text)}",
        f"  Total tokens: {len(tokens)}",
    ]
    for tname, cnt in sorted(token_counts.items()):
        lines.append(f"    {tname:<14}: {cnt}")
    lines += [
        "",
        "─── COMPILER PIPELINE PHASES ────────────────────────────────────────",
        "  Phase 1  Lexical Analysis     ✓  Token stream generated",
        "  Phase 2  Spell Validation     ✓  Dictionary lookup complete",
        "  Phase 3  Grammar Analysis     ✓  Rule engine executed",
        "  Phase 4  Code Generation      ✓  Corrected text assembled",
        "",
        "─── SPELLING ANALYSIS ───────────────────────────────────────────────",
        f"  Words checked    : {sum(1 for t in tokens if t.type == TokenType.WORD)}",
        f"  Errors found     : {len(spell_errors)}",
        f"  Spelling accuracy: {accuracy}%",
        "",
    ]

    if spell_errors:
        lines.append("  Error Details:")
        for i, err in enumerate(spell_errors, 1):
            suggs = ", ".join(err["suggestions"]) if err["suggestions"] else "—"
            lines.append(f"    {i:>3}. '{err['token'].value}'  →  [{suggs}]"
                         f"  (edit-distance: {err.get('min_distance','?')},"
                         f" pos {err['token'].position})")
    else:
        lines.append("  ✓ No spelling errors found.")

    lines += [
        "",
        "─── GRAMMAR ANALYSIS ────────────────────────────────────────────────",
        f"  Issues found: {len(gram_issues)}",
        "",
    ]
    if gram_issues:
        for i, iss in enumerate(gram_issues, 1):
            lines.append(f"  {i:>3}. [{iss['rule']}]")
            lines.append(f"       Found      : \"{iss['found']}\"")
            lines.append(f"       Suggestion : \"{iss['suggestion']}\"")
            lines.append(f"       Note       : {iss['explanation']}")
            lines.append("")
    else:
        lines.append("  ✓ No grammar issues detected.")

    lines += [
        "",
        "─── CORRECTED TEXT ──────────────────────────────────────────────────",
        corrected,
        "",
        "=" * 72,
        "  End of report — LexiScan Spelling Analyzer",
        "=" * 72,
    ]

    return "\n".join(lines)
