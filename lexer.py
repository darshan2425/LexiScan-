"""
lexer.py  –  Lexical Analysis (Compiler Front-End)
====================================================
Implements a hand-written finite-state machine that tokenises
an input string into a stream of Token objects.

Token types  (analogous to terminal symbols in a grammar)
---------------------------------------------------------
  WORD        – one or more alphabetic characters (possibly hyphenated)
  NUMBER      – integer or decimal numeric literal
  PUNCTUATION – single punctuation character
  WHITESPACE  – one or more space / tab characters
  NEWLINE     – newline character(s)
  UNKNOWN     – any character that doesn't fit the above
"""

from enum import Enum, auto
from dataclasses import dataclass, field
from typing import List


class TokenType(Enum):
    WORD        = auto()
    NUMBER      = auto()
    PUNCTUATION = auto()
    WHITESPACE  = auto()
    NEWLINE     = auto()
    UNKNOWN     = auto()


@dataclass
class Token:
    type:     TokenType
    value:    str
    position: int          # character offset in the original string

    def __repr__(self) -> str:
        return f"Token({self.type.name}, {self.value!r}, pos={self.position})"


class Lexer:
    """
    Deterministic Finite Automaton (DFA) tokeniser.

    States
    ------
    START       – initial / reset state after every accepted token
    IN_WORD     – inside an alphabetic run (letters + optional hyphens)
    IN_NUMBER   – inside a numeric run (digits + optional decimal point)
    IN_SPACE    – inside a whitespace run
    """

    PUNCTUATION_CHARS = set('.,;:!?"\'\\/()[]{}@#$%^&*-+=<>|~`_')

    def __init__(self, source: str):
        self.source   = source
        self.pos      = 0
        self.tokens: List[Token] = []

    # ── public API ──────────────────────────────────────────────────────────

    def tokenize(self) -> List[Token]:
        """Run the DFA over the full source and return the token list."""
        self.pos    = 0
        self.tokens = []

        while self.pos < len(self.source):
            ch = self.source[self.pos]

            if ch.isalpha():
                self._read_word()
            elif ch.isdigit():
                self._read_number()
            elif ch in (' ', '\t'):
                self._read_whitespace()
            elif ch == '\n':
                self.tokens.append(Token(TokenType.NEWLINE, ch, self.pos))
                self.pos += 1
            elif ch in self.PUNCTUATION_CHARS:
                self.tokens.append(Token(TokenType.PUNCTUATION, ch, self.pos))
                self.pos += 1
            else:
                self.tokens.append(Token(TokenType.UNKNOWN, ch, self.pos))
                self.pos += 1

        return self.tokens

    # ── private helpers ─────────────────────────────────────────────────────

    def _read_word(self):
        """
        Consume a maximal run of:  [A-Za-z]+ (  '-' [A-Za-z]+  )*
        Allows hyphenated words like "mother-in-law".
        """
        start = self.pos
        while self.pos < len(self.source):
            ch = self.source[self.pos]
            if ch.isalpha():
                self.pos += 1
            elif (ch == '-'
                  and self.pos + 1 < len(self.source)
                  and self.source[self.pos + 1].isalpha()):
                # hyphen inside a word – keep going
                self.pos += 1
            else:
                break
        self.tokens.append(Token(TokenType.WORD, self.source[start:self.pos], start))

    def _read_number(self):
        """
        Consume a maximal run of:  [0-9]+ ( '.' [0-9]+ )?
        """
        start = self.pos
        while self.pos < len(self.source) and self.source[self.pos].isdigit():
            self.pos += 1
        # optional decimal part
        if (self.pos < len(self.source)
                and self.source[self.pos] == '.'
                and self.pos + 1 < len(self.source)
                and self.source[self.pos + 1].isdigit()):
            self.pos += 1  # consume '.'
            while self.pos < len(self.source) and self.source[self.pos].isdigit():
                self.pos += 1
        self.tokens.append(Token(TokenType.NUMBER, self.source[start:self.pos], start))

    def _read_whitespace(self):
        start = self.pos
        while self.pos < len(self.source) and self.source[self.pos] in (' ', '\t'):
            self.pos += 1
        self.tokens.append(Token(TokenType.WHITESPACE, self.source[start:self.pos], start))
