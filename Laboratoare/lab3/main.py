# ============================================================
#  Lab 3 – Emulator DFA si NFA
#
#  Acest program este un emulator interactiv care:
#    - incarca un automat din fisier .lfa
#    - detecteaza automat tipul (DFA sau NFA)
#    - permite testarea mai multor siruri
#    - afiseaza simularea pas cu pas
# ============================================================

import sys
import os

# ------------------------------------------------------------------ #
#  Parser generic de fisiere .lfa                                     #
# ------------------------------------------------------------------ #

def parse_lfa(file_name):
    """
    Parseaza un fisier .lfa si returneaza un dictionar cu sectiunile.
    Returneaza {} daca fisierul nu exista.
    """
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


def build_transitions(trans_section):
    """
    Construieste tabela de tranzitii din sectiunea Trans.
    Returneaza un dict: { (stare, simbol): [lista_stari] }
    """
    tranzitii = {}
    for row in trans_section:
        if len(row) >= 3:
            src, simbol, dst = row[0], row[1], row[2]
            cheie = (src, simbol)
            if cheie not in tranzitii:
                tranzitii[cheie] = []
            tranzitii[cheie].append(dst)
    return tranzitii


def detect_type(tranzitii):
    """
    Detecteaza daca automatul este DFA sau NFA:
      - NFA daca exista tranzitii epsilon sau mai multe destinatii
        pentru aceeasi (stare, simbol)
    """
    for cheie, destinations in tranzitii.items():
        if cheie[1] == "eps":
            return "NFA"
        if len(destinations) > 1:
            return "NFA"
    return "DFA"


# ------------------------------------------------------------------ #
#  Epsilon-closure                                                    #
# ------------------------------------------------------------------ #

def epsilon_closure(stari, tranzitii):
    """Calculeaza inchiderea epsilon a unei multimi de stari."""
    closure = set(stari)
    stiva   = list(stari)
    while stiva:
        s = stiva.pop()
        for dst in tranzitii.get((s, "eps"), []):
            if dst not in closure:
                closure.add(dst)
                stiva.append(dst)
    return frozenset(closure)


# ------------------------------------------------------------------ #
#  Emulator DFA                                                       #
# ------------------------------------------------------------------ #

def emuleaza_dfa(sir, stare_initiala, stari_finale, tranzitii, verbose=True):
    """
    Emuleaza un DFA pas cu pas.

    Parametri:
        sir           – sirul de verificat
        stare_initiala – starea de start
        stari_finale  – multimea starilor de acceptare
        tranzitii     – dict {(stare, simbol): [stare_destinatie]}
        verbose       – afisare pas cu pas

    Returneaza True daca sirul e acceptat, False altfel.
    """
    stare = stare_initiala

    if verbose:
        print(f"  [DFA] Stare initiala: {stare}")

    for i, simbol in enumerate(sir):
        cheie = (stare, simbol)
        if cheie in tranzitii:
            stare_urm = tranzitii[cheie][0]   # DFA: exact o destinatie
            if verbose:
                print(f"  Pas {i+1}: delta({stare}, '{simbol}') --> {stare_urm}")
            stare = stare_urm
        else:
            if verbose:
                print(f"  Pas {i+1}: delta({stare}, '{simbol}') --> TRANZITIE LIPSA")
                print("  => RESPINS")
            return False

    acceptat = stare in stari_finale
    if verbose:
        status = "ACCEPTAT ✓" if acceptat else "RESPINS ✗"
        print(f"  Stare finala: {stare} -> {status}")
    return acceptat


# ------------------------------------------------------------------ #
#  Emulator NFA                                                       #
# ------------------------------------------------------------------ #

def emuleaza_nfa(sir, stare_initiala, stari_finale, tranzitii, verbose=True):
    """
    Emuleaza un NFA pas cu pas folosind multimi de stari.

    Returneaza True daca sirul e acceptat, False altfel.
    """
    stari = epsilon_closure({stare_initiala}, tranzitii)

    if verbose:
        print(f"  [NFA] Stari initiale (dupa eps-closure): {set(stari)}")

    for i, simbol in enumerate(sir):
        urmatoare = set()
        for s in stari:
            for dst in tranzitii.get((s, simbol), []):
                urmatoare.add(dst)
        stari = epsilon_closure(urmatoare, tranzitii)

        if verbose:
            print(f"  Pas {i+1}: simbol='{simbol}' --> stari active={set(stari)}")

        if not stari:
            if verbose:
                print("  => RESPINS (set gol)")
            return False

    acceptat = bool(stari & stari_finale)
    if verbose:
        if acceptat:
            print(f"  Stari finale atinse: {stari & stari_finale} -> ACCEPTAT ✓")
        else:
            print(f"  Stari active la final: {set(stari)} -> RESPINS ✗")
    return acceptat


# ------------------------------------------------------------------ #
#  Meniu interactiv                                                   #
# ------------------------------------------------------------------ #

def meniu():
    print("=" * 55)
    print("   EMULATOR DFA / NFA – Lab 3 LFA")
    print("=" * 55)

    # Selectare fisier
    fisier = input("\nIntroduceti numele fisierului .lfa: ").strip()
    if not fisier:
        fisier = "program.lfa"

    dictionar = parse_lfa(fisier)
    if not dictionar:
        print("Nu s-a putut incarca fisierul. Iesire.")
        return

    # Extragere componente
    states_section = dictionar.get("States", [])
    finals_section = dictionar.get("Finals", [])
    trans_section  = dictionar.get("Trans",  [])

    if not states_section:
        print("EROARE: sectiunea States lipseste in fisier.")
        return

    stare_initiala = states_section[0][0]
    stari_finale   = {row[0] for row in finals_section}
    tranzitii      = build_transitions(trans_section)
    tip            = detect_type(tranzitii)

    print(f"  Tip detectat:      {tip}")
    print(f"  Stare initiala:    {stare_initiala}")
    print(f"  Stari finale:      {stari_finale}")
    print(f"  Nr. tranzitii:     {len(tranzitii)}")
    print()

    # Bucla de testare
    while True:
        sir = input("Introduceti un sir de testat (sau 'exit' pentru iesire): ").strip()
        if sir.lower() == "exit":
            print("La revedere!")
            break

        print()
        if tip == "DFA":
            emuleaza_dfa(sir, stare_initiala, stari_finale, tranzitii)
        else:
            emuleaza_nfa(sir, stare_initiala, stari_finale, tranzitii)
        print()


# ============================================================
#  Rulare
# ============================================================
if __name__ == "__main__":
    # Daca se ofera un fisier ca argument, il folosim direct
    if len(sys.argv) > 1:
        fisier = sys.argv[1]
        dictionar = parse_lfa(fisier)
        if dictionar:
            states_section = dictionar.get("States", [])
            finals_section = dictionar.get("Finals", [])
            trans_section  = dictionar.get("Trans",  [])
            stare_initiala = states_section[0][0]
            stari_finale   = {row[0] for row in finals_section}
            tranzitii      = build_transitions(trans_section)
            tip            = detect_type(tranzitii)
            print(f"Tip automat: {tip}")

            # Ruleaza siruri de test prestabilite
            siruri = ["01", "001", "10", "0101", ""]
            for s in siruri:
                print(f"\nSir: '{s}'")
                if tip == "DFA":
                    emuleaza_dfa(s, stare_initiala, stari_finale, tranzitii)
                else:
                    emuleaza_nfa(s, stare_initiala, stari_finale, tranzitii)
    else:
        meniu()
