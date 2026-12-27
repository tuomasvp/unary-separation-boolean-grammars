# A Normal Sequence Beyond Boolean Grammars

**Square-Root Discrepancy on a Multitape Linear Bounded Automaton**

**Author:** Tuomas Peronvuo (Independent Researcher)
**Date:** 26 December 2026

This repository contains the publication-ready LaTeX manuscript, compiled 11-page PDF, Hexagon submission source bundle, and deterministic verification archive.

---

## Main Results

* **Theorem 1 (Multitape LBA Separation & Discrepancy):** Constructs a unary language $D \subseteq \{a\}^+$ decided by one deterministic guarded multitape LBA in $O(n\log^{10}(n+2))$ time and $o(n)$ work cells, disagreeing with every Boolean grammar $G$ on every arithmetic progression $R$ on $\frac{1}{2}|R \cap [1,x]| + O_{G,R}(\sqrt{x})$ lengths.
* **Delayed-Hit Block Recomputation (Lemmas 2–5):** Evaluates unary Boolean-grammar recurrences in quasi-linear time and sublinear space by discarding redundant witnesses via asymmetric suppression ($2H$) and retrieval ($H$) thresholds.
* **Theorem 6 (Finite-State Prediction & Normality):** Establishes $O_p(\sqrt{x})$ cumulative advantage against arbitrary finite-state predictors with Boolean-grammar probe access (including $u v^n w \in L(G)$ encodings), yielding normality under arbitrary finite-state selection rules.

---

## Reproducible Verification

```bash
python3 replay/replay.py   # Standard Python 3.10+ (reproduces scale.log, balance.log, check.log)
```

---

## AI-Assistance Disclosure

Proof exploration, manuscript drafting, multi-role internal mathematical auditing, verification scripting, and LaTeX typesetting were conducted with AI assistance (OpenAI Astra 6.3). All theorems and proofs in this paper are unconditional and do not rely on numerical or symbolic computation; the accompanying verification archive is provided solely as an independent sanity check on finite identities and instances. Independent human peer review and formal historical priority remain unestablished.

---

## Release SHA-256 Digests

* `paper/A_Normal_Sequence_Beyond_Boolean_Grammars.pdf`: `471efaf0baccc43a75d9b287209a8355e6f6452bf650b04502dd495856a6a242`
* `paper/A_Normal_Sequence_Beyond_Boolean_Grammars.tex`: `7ad483ee94729937f6663941c990a36ad08c4109d9490e829779d3b31382e93b`
* `hexagon/Hexagon_Unary_Separation_Source.zip`: `6746b58c74ab2a601fcfcae9b551b0898e7d51dc04307fdc6c1684e5a86dd8bc`
* `archive/Unary_Separation_Replay.zip`: `37a5cea4b96c25f83fe43e3130247da8903645283f01fc2098344ca6f52b4a3f`
