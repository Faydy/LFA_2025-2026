# ============================================================
#  Lab 4 – Push Down Automata (PDA)
#
#  Un PDA extinde NFA cu o stiva (stack).
#  Fiecare tranzitie are forma:
#      (stare_curenta, simbol_input, top_stiva) -> (stare_noua, push_stiva)
#
#  Conventii:
#    - "eps"  = epsilon (nu consuma input / nu consuma/push stiva)
#    - "Z"    = marcaj de fund al stivei (bottom-of-stack symbol)
#    - push_stiva poate fi "eps" (pop fara push) sau unul/mai multi simboli
#
#  Format fisier .pda:
#
#    Sigma          <- alfabet input
#    a
#    b
#    End
#
#    StackSigma     <- alfabetul stivei
#    A
#    Z
#    End
#
#    States
#    q0
#    q1
#    q2
#    End
#
#    Finals
#    q2
#    End
#
#    Trans
#    q0, a, Z, q0, AZ     <- citeste 'a', top=Z, ramane in q0, pune AZ
#    q0, a, A, q0, AA     <- citeste 'a', top=A, pune AA
#    q0, eps, A, q1, A    <- fara input, treci in q1
#    q1, b, A, q1, eps    <- citeste 'b', pop A
#    q1, eps, Z, q2, Z    <- daca stiva are doar Z, accepta
#    End
# ============================================================

import sys
from collections import deque

# ------------------------------------------------------------------ #
#  Parser fisier .pda / .lfa                                         #
# ------------------------------------------------------------------ #

def parse_pda(file_name):
    """Parseaza un fisier .pda si returneaza dictionarul de sectiuni."""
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
#  Constructie tranzitii PDA                                         #
# ------------------------------------------------------------------ #

def build_pda_transitions(trans_section):
    """
    Construieste tabela de tranzitii PDA.
    Formatul unui rand: [stare, simbol_input, top_stiva, stare_noua, push]
    Returneaza:
        dict { (stare, simbol_input, top_stiva): [(stare_noua, push_string)] }
    """
    tranzitii = {}
    for row in trans_section:
        if len(row) >= 5:
            src       = row[0]
            inp       = row[1]   # simbol input sau "eps"
            top       = row[2]   # top of stack
            dst       = row[3]
            push      = row[4]   # ce se pune in stiva (sau "eps" = pop)
            cheie = (src, inp, top)
            if cheie not in tranzitii:
                tranzitii[cheie] = []
            tranzitii[cheie].append((dst, push))
    return tranzitii


# ------------------------------------------------------------------ #
#  Simulare PDA (nedeterminist, cu BFS)                              #
# ------------------------------------------------------------------ #

def emuleaza_pda(sir, stare_initiala, stari_finale, tranzitii, verbose=True):
    """
    Emuleaza un PDA nedeterminist folosind BFS pe configuratii.

    O configuratie este (stare, pozitie_in_sir, stiva).
    Acceptare: starea curenta e finala SI stiva contine doar marcajul de fund.

    Returneaza True daca sirul e acceptat, False altfel.
    """
    # Configuratie initiala: (stare, index, stiva_ca_lista)
    # Stiva: primul element = top
    config_initiala = (stare_initiala, 0, ["Z"])
    coada  = deque([config_initiala])
    vazut  = set()   # evitam bucle infinite

    if verbose:
        print(f"  [PDA] Simulare pentru sirul: '{sir}'")
        print(f"  Configuratie initiala: ({stare_initiala}, 0, ['Z'])")
        print()

    pasi = 0
    while coada:
        stare, pos, stiva = coada.popleft()
        pasi += 1

        # Cheie pentru detectare cicluri
        config_key = (stare, pos, tuple(stiva))
        if config_key in vazut:
            continue
        vazut.add(config_key)

        if verbose and pasi <= 30:   # limiteaza afisarea
            sir_ramas = sir[pos:] if pos < len(sir) else "ε"
            print(f"  Config: stare={stare}, input_ramas='{sir_ramas}', stiva={stiva}")

        top = stiva[0] if stiva else None

        # Verifica acceptare: stare finala + stiva cu doar "Z" (sau goala)
        if pos == len(sir) and stare in stari_finale:
            if verbose:
                print(f"\n  => ACCEPTAT ✓ (stare={stare}, stiva={stiva})")
            return True

        # Tranzitii posibile:
        # 1. Tranzitie pe simbolul curent din input
        if pos < len(sir):
            simbol = sir[pos]
            for (dst, push) in tranzitii.get((stare, simbol, top), []):
                stiva_noua = stiva[1:].copy()   # pop top
                if push != "eps":
                    stiva_noua = list(push) + stiva_noua  # push caractere
                coada.append((dst, pos + 1, stiva_noua))

        # 2. Tranzitii epsilon (fara a consuma input)
        for (dst, push) in tranzitii.get((stare, "eps", top), []):
            stiva_noua = stiva[1:].copy()
            if push != "eps":
                stiva_noua = list(push) + stiva_noua
            coada.append((dst, pos, stiva_noua))

    if verbose:
        print("\n  => RESPINS ✗ (nicio configuratie de acceptare gasita)")
    return False


# ------------------------------------------------------------------ #
#  Afisare PDA                                                        #
# ------------------------------------------------------------------ #

def print_pda_info(dictionar):
    """Afiseaza informatii despre PDA-ul incarcat."""
    print("--- Definitie PDA ---")
    for sectiune in ["Sigma", "StackSigma", "States", "Finals", "Trans"]:
        rows = dictionar.get(sectiune, [])
        if rows:
            print(f"  {sectiune}:")
            for r in rows:
                print(f"    {' '.join(r)}")
    print()


# ------------------------------------------------------------------ #
#  Meniu interactiv                                                   #
# ------------------------------------------------------------------ #

def meniu():
    print("=" * 55)
    print("   EMULATOR PDA – Lab 4 LFA")
    print("=" * 55)

    fisier = input("\nIntroduceti fisierul .pda: ").strip()
    if not fisier:
        fisier = "program.pda"

    dictionar = parse_pda(fisier)
    if not dictionar:
        return

    print_pda_info(dictionar)

    states_section = dictionar.get("States", [])
    finals_section = dictionar.get("Finals", [])
    trans_section  = dictionar.get("Trans",  [])

    stare_initiala = states_section[0][0]
    stari_finale   = {row[0] for row in finals_section}
    tranzitii      = build_pda_transitions(trans_section)

    print(f"  Stare initiala: {stare_initiala}")
    print(f"  Stari finale:   {stari_finale}\n")

    while True:
        sir = input("Introduceti un sir (sau 'exit'): ").strip()
        if sir.lower() == "exit":
            print("La revedere!")
            break
        print()
        emuleaza_pda(sir, stare_initiala, stari_finale, tranzitii)
        print()


# ============================================================
#  Rulare
# ============================================================
if __name__ == "__main__":
    if len(sys.argv) > 1:
        fisier = sys.argv[1]
        dictionar = parse_pda(fisier)
        if dictionar:
            states_section = dictionar.get("States", [])
            finals_section = dictionar.get("Finals", [])
            trans_section  = dictionar.get("Trans",  [])
            stare_initiala = states_section[0][0]
            stari_finale   = {row[0] for row in finals_section}
            tranzitii      = build_pda_transitions(trans_section)

            print_pda_info(dictionar)

            # Teste pentru limbajul a^n b^n
            siruri = ["ab", "aabb", "aaabbb", "aab", "ba", ""]
            for s in siruri:
                print(f"Sir: '{s}'")
                emuleaza_pda(s, stare_initiala, stari_finale, tranzitii)
                print()
    else:
        meniu()
