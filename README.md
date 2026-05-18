# LexiScan — English Spelling Analyzer
### Compiler-Technique Web Application (Streamlit)

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.9 or higher

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the application
```bash
streamlit run app.py
```

The app will open automatically at `http://localhost:8501`

---

## 📁 Project Structure

```
spelling_analyzer/
├── app.py               ← Main Streamlit UI
├── lexer.py             ← Phase 1: Lexical Analysis (DFA tokeniser)
├── spell_checker.py     ← Phase 2: Spelling Validation (Levenshtein distance)
├── grammar_checker.py   ← Phase 3: Grammar Rule Engine
├── report_generator.py  ← Phase 4: Code Generation (report assembly)
├── requirements.txt     ← Python dependencies
└── README.md
```

---

## 🔬 Compiler Pipeline

| Phase | Compiler Analogy | Implementation |
|-------|-----------------|----------------|
| **Lexical Analysis** | Scanner / Tokeniser | DFA in `lexer.py` — splits text into WORD, NUMBER, PUNCT, WHITESPACE tokens |
| **Spell Validation** | Symbol Table Lookup | Dictionary check + Levenshtein edit-distance in `spell_checker.py` |
| **Grammar Check** | Semantic Analysis | Regex rule engine in `grammar_checker.py` |
| **Code Generation** | Output Generation | Corrected token stream reassembly in `spell_checker.py::get_corrected_text` |

---

## ✨ Features
- Real-time lexical tokenisation with colour-coded token stream
- Edit-distance spell checking with ranked suggestions
- Grammar rule engine (9 rules: article misuse, subject-verb agreement, doubles, etc.)
- File upload (.txt / .md)
- Corrected text download
- Full analysis report download
- Dark-themed, responsive UI

---

## 🎓 Academic Context
This project demonstrates the application of compiler design principles to natural language processing:
- **Finite Automata** → DFA tokeniser in the Lexer
- **Symbol Tables** → Dictionary lookup in the Spell Checker
- **Semantic Rules** → Grammar rule patterns
- **Code Generation** → Token stream reassembly into corrected output
