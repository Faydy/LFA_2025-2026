# ============================================================
#  Lab 5 – Gramatici Independente de Context (CFG)
#          + Emulator de derivare
#
#  O gramatica G = (V, T, S, P) unde:
#    V = variabile (non-terminale)
#    T = terminale
#    S = simbolul de start
#    P = productii
#
#  Format fisier .cfg:
#
#    Variables        <- non-terminale
#    S
#    A
#    B
#    End
#
#    Terminals        <- terminale
#    a
#    b
#    End
#
#    Start            <- simbolul de start (un singur rand)
#    S
#    End
#
#    Productions      <- productii (stanga -> dreapta)
#    S A S B          <- S -> ASB
#    S eps            <- S -> epsilon
#    A a              <- A -> a
#    B b              <- B -> b
#    End
#
#  Emulatorul incearca derivarea unui sir prin BFS (derivare stanga).
# ============================================================

import sys
from collections import deque

# ------------------------------------------------------------------ #
#  Parser fisier .cfg                                                 #
# ------------------------------------------------------------------ #

def parse_cfg(file_name):
    """Parseaza un fisier .cfg si returneaza dictionarul de sectiuni."""
    dictionar = {}
    try:
        with open(file_name, 'r') as f:
            aux  = None
            data = []
            for line in f:
                curr_line = line.strip().split()
                clean_line = []
                for word in curr_line:
                    if word[:2] == "//":
                        break
                    word = word.replace(",", "")
                    clean_line.append(word)
                if not clean_line:
                    continue
                if aux is None:
                    aux = clean_line[0]
                else:
                    if clean_line[0] != "End":
                        data.append(clean_line)
                    else:
                        dictionar[aux] = data.copy()
                        aux  = None
                        data.clear()
        print(f"[OK] Fisier '{file_name}' incarcat cu succes.\n")
    except FileNotFoundError:
        print(f"[EROARE] Fisierul '{file_name}' nu a fost gasit.")
    return dictionar


# ------------------------------------------------------------------ #
#  Constructie gramatica                                              #
# ------------------------------------------------------------------ #

def build_grammar(dictionar):
    """
    Extrage componentele gramaticii din dictionar.

    Returneaza:
        variabile  – set de non-terminale
        terminale  – set de terminale
        start      – simbolul de start (str)
        productii  – dict { variabila: [lista_de_productii] }
                     unde fiecare productie e o lista de simboli
    """
    variabile = {row[0] for row in dictionar.get("Variables", [])}
    terminale = {row[0] for row in dictionar.get("Terminals", [])}

    start_rows = dictionar.get("Start", [])
    start      = start_rows[0][0] if start_rows else None

    productii = {}
    for row in dictionar.get("Productions", []):
        if not row:
            continue
        lhs = row[0]               # simbolul din stanga
        rhs = row[1:]              # simbolii din dreapta

        # "eps" inseamna productia lambda
        if rhs == ["eps"]:
            rhs = []

        if lhs not in productii:
            productii[lhs] = []
        productii[lhs].append(rhs)

    return variabile, terminale, start, productii


def print_grammar(variabile, terminale, start, productii):
    """Afiseaza gramatica in forma clasica."""
    print("--- Gramatica ---")
    print(f"  Variables: {sorted(variabile)}")
    print(f"  Terminals: {sorted(terminale)}")
    print(f"  Start:     {start}")
    print("  Productions:")
    for var in sorted(productii):
        for prod in productii[var]:
            rhs_str = " ".join(prod) if prod else "ε"
            print(f"    {var} -> {rhs_str}")
    print()


# ------------------------------------------------------------------ #
#  Emulator de derivare (BFS – derivare stanga)                      #
# ------------------------------------------------------------------ #

def deriveaza(sir_tinta, start, variabile, productii, max_pasi=1000, verbose=True):
    """
    Incearca sa derive sirul 'sir_tinta' din simbolul 'start'.
    Foloseste BFS si derivare cea mai din stanga (leftmost derivation).

    Parametri:
        sir_tinta  – sirul de derivat (lista de simboli terminali)
        start      – simbolul de start
        variabile  – multimea variabilelor
        productii  – dictionarul de productii
        max_pasi   – limita de pasi pentru a evita bucle infinite
        verbose    – afisare pas cu pas

    Returneaza (True, derivare) sau (False, None)
    """
    # Fiecare element din coada: (forma_sententiala, istoric_derivari)
    coada = deque([ ([start], [[start]]) ])
    vazut = set()

    if verbose:
        print(f"  Tinta: '{' '.join(sir_tinta) if sir_tinta else 'ε'}'")
        print(f"  Incep derivarea din: {start}\n")

    pasi = 0
    while coada and pasi < max_pasi:
        forma, istoric = coada.popleft()
        pasi += 1

        cheie = tuple(forma)
        if cheie in vazut:
            continue
        vazut.add(cheie)

        # Daca forma = sirul tinta => success
        if forma == sir_tinta or (not forma and not sir_tinta):
            if verbose:
                print("  Derivare gasita:")
                for pas_i, pas_forma in enumerate(istoric):
                    forma_str = " ".join(pas_forma) if pas_forma else "ε"
                    if pas_i == 0:
                        print(f"    {forma_str}")
                    else:
                        print(f"    => {forma_str}")
            return True, istoric

        # Daca forma contine doar terminale dar != tinta, abandon
        are_variabila = any(s in variabile for s in forma)
        if not are_variabila:
            continue

        # Gasim cel mai din stanga non-terminal (leftmost)
        for i, simbol in enumerate(forma):
            if simbol in variabile:
                # Aplicam fiecare productie posibila
                for prod in productii.get(simbol, []):
                    forma_noua  = forma[:i] + prod + forma[i+1:]
                    coada.append((forma_noua, istoric + [forma_noua]))
                break  # derivare stanga: doar primul non-terminal

    if verbose:
        print(f"  => Nu s-a gasit o derivare in {max_pasi} pasi. RESPINS.")
    return False, None


# ------------------------------------------------------------------ #
#  Generare siruri din gramatica (bonus)                             #
# ------------------------------------------------------------------ #

def genereaza_siruri(start, variabile, productii, lungime_max=6, numar_max=10):
    """
    Genereaza primele 'numar_max' siruri ale limbajului,
    cu lungime <= lungime_max.
    """
    coada   = deque([ [start] ])
    siruri  = []
    vazut   = set()

    while coada and len(siruri) < numar_max:
        forma = coada.popleft()

        if len(forma) > lungime_max:
            continue

        cheie = tuple(forma)
        if cheie in vazut:
            continue
        vazut.add(cheie)

        are_variabila = any(s in variabile for s in forma)
        if not are_variabila:
            sir_str = "".join(forma) if forma else "ε"
            if sir_str not in siruri:
                siruri.append(sir_str)
            continue

        for i, simbol in enumerate(forma):
            if simbol in variabile:
                for prod in productii.get(simbol, []):
                    forma_noua = forma[:i] + prod + forma[i+1:]
                    coada.append(forma_noua)
                break

    return siruri


# ------------------------------------------------------------------ #
#  Meniu interactiv                                                   #
# ------------------------------------------------------------------ #

def meniu():
    print("=" * 55)
    print("   EMULATOR GRAMATICI CFG – Lab 5 LFA")
    print("=" * 55)

    fisier = input("\nIntroduceti fisierul .cfg: ").strip()
    if not fisier:
        fisier = "program.cfg"

    dictionar = parse_cfg(fisier)
    if not dictionar:
        return

    variabile, terminale, start, productii = build_grammar(dictionar)
    print_grammar(variabile, terminale, start, productii)

    if not start:
        print("EROARE: simbolul de start lipseste.")
        return

    print("  Cateva siruri generate de gramatica:")
    siruri_gen = genereaza_siruri(start, variabile, productii)
    print(f"  {siruri_gen}\n")

    while True:
        sir_input = input("Introduceti un sir de derivat (sau 'exit'): ").strip()
        if sir_input.lower() == "exit":
            print("La revedere!")
            break

        sir_lista = list(sir_input) if sir_input else []
        print()
        deriveaza(sir_lista, start, variabile, productii)
        print()


# ============================================================
#  Rulare
# ============================================================
if __name__ == "__main__":
    if len(sys.argv) > 1:
        fisier = sys.argv[1]
        dictionar = parse_cfg(fisier)
        if dictionar:
            variabile, terminale, start, productii = build_grammar(dictionar)
            print_grammar(variabile, terminale, start, productii)

            print("Siruri generate:")
            for s in genereaza_siruri(start, variabile, productii):
                print(f"  '{s}'")
            print()

            # Teste
            teste = ["ab", "aabb", "aaabbb", "ba", "a"]
            for sir in teste:
                print(f"Derivare pentru '{sir}':")
                deriveaza(list(sir), start, variabile, productii)
                print()
    else:
        meniu()
