# Hexagon (`hexagonmath.org`) Submission Package

Upload file: `hexagon/Hexagon_Unary_Separation_Source.zip`
- Format: **pdfLaTeX source only** (`main.tex`, pure ASCII, verified 3-pass `pdflatex` to 11 pages with 0 errors, 0 warnings, and 0 overfull hboxes; no code files included, per Hexagon policy).
- Author in `main.tex`: `Tuomas Peronvuo (Independent Researcher)`
- AI-Assistance Disclosure: Included (OpenAI Astra 6.3).
- SHA-256: `6746b58c74ab2a601fcfcae9b551b0898e7d51dc04307fdc6c1684e5a86dd8bc`

---

## 1. Title
```text
A Normal Sequence Beyond Boolean Grammars: Square-Root Discrepancy on a Multitape Linear Bounded Automaton
```

## 2. Contributor
- **Name:** `Tuomas Peronvuo`
- **Affiliation:** `Independent Researcher`

## 3. Abstract
```text
We construct a unary language D over {a}+ decided by a single deterministic multitape linear bounded automaton in O(n log^10(n+2)) time and o(n) working space (excluding the input), addressing Okhotin's Problem 1 under the guarded multitape LBA convention. For every Boolean grammar G in the standard strongly unique family and every fixed arithmetic progression R of positive integers, D disagrees with L(G) on half of R up to O_{G,R}(sqrt(x)) error. More generally, any finite-state predictor reading finitely many Boolean-grammar probes and previous bits achieves only O(sqrt(x)) cumulative advantage, implying that the characteristic sequence of D is normal even under arbitrary finite-state selection rules. The key algorithmic ingredient is a delayed-hit block recomputation schedule with asymmetric suppression (2H) and retrieval (H) thresholds that discards redundant convolution witnesses while preserving exact raw channel answers.
```

## 4. Subject Classification
- Categories: `cs.FL (Formal Languages and Automata Theory) / cs.CC (Computational Complexity)`
- MSC 2020: `68Q05, 68Q45, 68Q15, 11K16`
