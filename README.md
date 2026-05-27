# LFA 2025-2026

Acest repository conține proiectele și scripturile dezvoltate pentru laboratoarele disciplinei **Limbaje Formale și Automate (LFA)**, anul universitar 2025-2026. Toate implementările sunt în Python 3, fără dependențe externe.

---

## Structura Repository-ului

```
Laboratoare/
├── lab1/   – DFA (Automat Finit Determinist)
├── lab2/   – NFA (Automat Finit Nedeterminist)
├── lab3/   – Emulator interactiv DFA și NFA
├── lab4/   – Push Down Automata (PDA)
├── lab5/   – Gramatici independente de context (CFG) + emulator
└── lab6/   – Jocul evadării din conac (text adventure pe DFA)
```

---

## Formatul fișierelor `.lfa`

Toate automatele folosesc un format text cu secțiuni delimitate de `End`. Comentariile încep cu `//`.

```text
Sigma          // alfabetul de intrare
0
1
End

States         // lista stărilor (prima = starea inițială)
q0
q1
q2
End

Finals         // stările de acceptare
q2
End

Trans          // tranzițiile: stare_src, simbol, stare_dst
q0, 0, q1
q1, 1, q2
q2, 0, q2
End
```

---

## Detalii Laboratoare

### Lab 1 – DFA (Automat Finit Determinist)

**Fișiere:** `lab1/main.py`, `lab1/program.lfa`

Parsează un fișier `.lfa` și simulează rularea unui DFA pe un șir de intrare. Funcția `verificare(sir)` urmărește starea curentă pas cu pas și decide dacă șirul este acceptat sau respins.

**Exemplu rulare:**
```
python3 lab1/main.py
```

**Limbaj exemplu:** șiruri binare ce conțin cel puțin o apariție a secvenței `01`.

---

### Lab 2 – NFA (Automat Finit Nedeterminist)

**Fișiere:** `lab2/main.py`, `lab2/program_nfa.lfa`

Extinde DFA-ul cu nedeterminism: mai multe tranziții posibile pentru același `(stare, simbol)` și tranziții epsilon (simbol `eps`). Simularea folosește **epsilon-closure** și menține un set de stări active la fiecare pas.

**Exemplu rulare:**
```
python3 lab2/main.py
```

**Limbaj exemplu:** șiruri peste `{a, b}` care se termină cu `ab`.

---

### Lab 3 – Emulator DFA și NFA

**Fișiere:** `lab3/main.py`

Emulator interactiv care:
- încarcă orice fișier `.lfa`
- detectează automat tipul (DFA sau NFA) — NFA dacă există tranziții `eps` sau mai multe destinații pentru același `(stare, simbol)`
- permite testarea repetată a șirurilor cu afișare pas cu pas

**Exemplu rulare:**
```
python3 lab3/main.py                  # meniu interactiv
python3 lab3/main.py fisier.lfa       # cu fișier specificat
```

---

### Lab 4 – Push Down Automata (PDA)

**Fișiere:** `lab4/main.py`, `lab4/program.pda`

Implementează un PDA nedeterminist cu stivă. Simularea folosește **BFS** pe configurații `(stare, input_rămas, stivă)`.

**Formatul fișierului `.pda`** adaugă secțiunile `StackSigma` și tranzițiile de 5 componente:
```text
Trans
stare_src, simbol_input, top_stiva, stare_dst, push_stiva
q0, a, Z, q0, AZ
q1, b, A, q1, eps      // eps = pop fără push
End
```

**Exemplu rulare:**
```
python3 lab4/main.py                  # meniu interactiv
python3 lab4/main.py program.pda      # cu fișier specificat
```

**Limbaj exemplu:** `aⁿbⁿ` (același număr de `a`-uri și `b`-uri).

---

### Lab 5 – Gramatici CFG + Emulator

**Fișiere:** `lab5/main.py`, `lab5/program.cfg`

Implementează gramatici independente de context `G = (V, T, S, P)` și un emulator care derivează un șir pas cu pas prin **derivare stângă** (leftmost derivation) cu BFS. Include și o funcție de generare a primelor `n` șiruri din limbaj.

**Formatul fișierului `.cfg`:**
```text
Variables
S
End

Terminals
a
b
End

Start
S
End

Productions
S a S b     // S → aSb
S a b       // S → ab
End
```

**Exemplu rulare:**
```
python3 lab5/main.py                  # meniu interactiv
python3 lab5/main.py program.cfg      # cu fișier specificat
```

**Limbaj exemplu:** `aⁿbⁿ` cu `n ≥ 1`.

---

### Lab 6 – Jocul Evadării din Conac (DFA)

**Fișiere:** `lab6/main.py`

Text adventure în care structura jocului este un DFA:
- **Starea DFA** = `(locație, inventar)` — fiecare combinație cameră + obiecte deținute este o stare unică
- **Simbolul** = acțiunea jucătorului (`mergi_nord`, `ia_cheie`, etc.)
- **Tranziția** = funcția `delta(stare, acțiune)` → stare nouă
- **Starea finală** = `evadare`

**Obiectiv:** Ia cheia din bucătărie → citește harta din bibliotecă → deschide ușa secretă din sala mare.

**Exemplu rulare:**
```
python3 lab6/main.py          # joc interactiv
python3 lab6/main.py --demo   # trace DFA al secvenței optime
```

**Demo output:**
```
delta(intrare, 'mergi_est')              --> bucatarie
delta(bucatarie, 'ia_cheie')             --> bucatarie [inventar: cheie]
delta(bucatarie [inventar: cheie], ...)  --> ...
delta(sala_mare [inventar: cheie, harta], 'deschide_usa_secreta') --> evadare
✓ ACCEPTAT
```
