# ============================================================
#  Lab 6 – Jocul Evadarii din Conac
#          Text adventure bazat pe DFA
#
#  CONCEPTUL DFA:
#    Starea DFA = (locatie, inventar) – un cuplu unic
#    Simbolul   = actiunea jucatorului
#    Tranzitia  = delta(stare_curenta, actiune) = stare_urmatoare
#
#  Conacul are 7 camere:
#    intrare, sala_mare, bucatarie, etaj,
#    biblioteca, camera_secreta, evadare (finala)
#
#  Obiective:
#    1. Ia cheia din bucatarie
#    2. Gaseste harta in biblioteca
#    3. Foloseste cheia + harta pentru usa secreta din sala_mare
# ============================================================

import sys
import time

# ============================================================
#  Inventar si stare
# ============================================================

class Stare:
    """
    Reprezinta starea completa a DFA-ului:
      locatie  – camera curenta
      inventar – frozenset cu obiectele detinute
    """
    def __init__(self, locatie, inventar=None):
        self.locatie  = locatie
        self.inventar = frozenset(inventar or [])

    def are(self, obiect):
        return obiect in self.inventar

    def adauga(self, obiect):
        return Stare(self.locatie, self.inventar | {obiect})

    def __repr__(self):
        inv = sorted(self.inventar)
        if inv:
            return f"{self.locatie} [inventar: {', '.join(inv)}]"
        return self.locatie

    def __eq__(self, other):
        return self.locatie == other.locatie and self.inventar == other.inventar

    def __hash__(self):
        return hash((self.locatie, self.inventar))


# ============================================================
#  Definitia tranzitiilor DFA
# ============================================================

def delta(stare, actiune):
    """
    Functia de tranzitie DFA.
    Primeste starea curenta si o actiune.
    Returneaza noua stare sau None daca tranzitia nu exista.
    """
    loc = stare.locatie
    inv = stare.inventar

    # ---- INTRARE ----
    if loc == "intrare":
        if actiune == "mergi_nord":  return Stare("sala_mare",  inv)
        if actiune == "mergi_est":   return Stare("bucatarie",  inv)

    # ---- SALA MARE ----
    if loc == "sala_mare":
        if actiune == "mergi_sud":   return Stare("intrare",    inv)
        if actiune == "mergi_est":   return Stare("bucatarie",  inv)
        if actiune == "urca_scari":  return Stare("etaj",       inv)
        if actiune == "deschide_usa_secreta":
            if "cheie" in inv and "harta" in inv:
                return Stare("evadare", inv)
            elif "harta" not in inv:
                return Stare("camera_intunecata", inv)  # nu stii de usa
            else:
                return Stare("camera_intunecata", inv)  # nu ai cheia

    # ---- BUCATARIE ----
    if loc == "bucatarie":
        if actiune == "mergi_vest":  return Stare("intrare",    inv)
        if actiune == "mergi_nord":  return Stare("sala_mare",  inv)
        if actiune == "ia_cheie":
            if "cheie" not in inv:
                return stare.adauga("cheie")             # pick up key, stay
            return stare                                  # deja o ai

    # ---- ETAJ ----
    if loc == "etaj":
        if actiune == "cobora_scari": return Stare("sala_mare", inv)
        if actiune == "mergi_est":    return Stare("biblioteca", inv)

    # ---- BIBLIOTECA ----
    if loc == "biblioteca":
        if actiune == "mergi_vest":    return Stare("etaj",      inv)
        if actiune == "citeste_harta":
            if "harta" not in inv:
                return stare.adauga("harta")             # pick up map, stay
            return stare                                  # deja o ai

    # Tranzitie inexistenta
    return None


# ============================================================
#  Descrieri si actiuni disponibile
# ============================================================

def descriere(stare):
    loc = stare.locatie
    inv = sorted(stare.inventar)

    texte = {
        "intrare": (
            "Te afli in INTRAREA conacului.\n"
            "Peretii sunt tapetati cu portrete sumbre. O usa masiva blocheaza iesirea.\n"
            "Un curent rece vine dinspre nord. La est auzi zgomote din bucatarie."
        ),
        "sala_mare": (
            "Te afli in SALA MARE.\n"
            "Un candelabru imens atarna din tavan. O scara in spirala urca la etaj.\n"
            "Peretele de vest pare usor diferit de ceilalti..." +
            ("\n  [OBSERVI: Exista o USA SECRETA in peretele de vest!]" if "harta" in stare.inventar else "") +
            ("\n  [POTI DESCHIDE USA SECRETA cu cheia!]" if "harta" in stare.inventar and "cheie" in stare.inventar else "")
        ),
        "bucatarie": (
            "Te afli in BUCATARIE.\n"
            "Vase murdare imprastiate, miros de mucegai." +
            ("\n  [Pe masa e o CHEIE ruginita. O poti lua!]" if "cheie" not in stare.inventar else
             "\n  [Ai luat deja cheia de pe masa.]")
        ),
        "etaj": (
            "Te afli la ETAJ.\n"
            "Un coridor lung se intinde spre est. Umbrele danseaza pe pereti.\n"
            "Scara coboara spre sala mare."
        ),
        "biblioteca": (
            "Te afli in BIBLIOTECA.\n"
            "Rafturi cu carti prafoase. Pe masa centrala" +
            (" e o HARTA a conacului! O poti citi!" if "harta" not in stare.inventar else
             " este harta pe care ai citit-o deja.") +
            ("\n  [STII: Exista o usa secreta in sala mare!]" if "harta" in stare.inventar else "")
        ),
        "evadare": (
            "Ai EVADAT din conac!\n"
            "Aerul proaspat umple plamanii tai. Soarele rasare la orizont.\n"
            "Esti LIBER! Felicitari!"
        ),
        "camera_intunecata": (
            "Te afli intr-o CAMERA INTUNECATA.\n"
            "Usa s-a inchis in urma ta si nu gasesti iesirea...\n"
            "Esti prins pentru totdeauna. GAME OVER."
        ),
    }
    baza = texte.get(loc, f"[Camera: {loc}]")
    if inv:
        baza += f"\n  Inventar: {', '.join(inv)}"
    return baza


def actiuni_posibile(stare):
    loc = stare.locatie
    inv = stare.inventar
    actiuni = []

    if loc == "intrare":
        actiuni = ["mergi_nord", "mergi_est"]
    elif loc == "sala_mare":
        actiuni = ["urca_scari", "mergi_sud", "mergi_est"]
        if "harta" in inv:
            actiuni.append("deschide_usa_secreta")
    elif loc == "bucatarie":
        actiuni = ["mergi_vest", "mergi_nord"]
        if "cheie" not in inv:
            actiuni.insert(0, "ia_cheie")
    elif loc == "etaj":
        actiuni = ["mergi_est", "cobora_scari"]
    elif loc == "biblioteca":
        actiuni = ["mergi_vest"]
        if "harta" not in inv:
            actiuni.insert(0, "citeste_harta")
    return actiuni


AJUTOR = {
    "mergi_nord":             "Mergi spre nord",
    "mergi_sud":              "Mergi spre sud",
    "mergi_est":              "Mergi spre est",
    "mergi_vest":             "Mergi spre vest",
    "urca_scari":             "Urci scarile la etaj",
    "cobora_scari":           "Cobori scarile",
    "ia_cheie":               "Iei cheia de pe masa",
    "citeste_harta":          "Citesti harta conacului",
    "deschide_usa_secreta":   "Deschizi usa secreta (necesita cheie + harta)",
}


# ============================================================
#  Afisare
# ============================================================

def tipareste_lent(text, intarziere=0.02):
    for ch in text:
        print(ch, end='', flush=True)
        time.sleep(intarziere)
    print()


def afiseaza_stare(stare, sir_actiuni):
    print("\n" + "=" * 60)
    tipareste_lent(descriere(stare), intarziere=0.008)
    print("-" * 60)
    print(f"  Stare DFA: [{stare}]")
    if sir_actiuni:
        print(f"  Actiuni:   {' -> '.join(sir_actiuni)}")

    actiuni = actiuni_posibile(stare)
    if actiuni:
        print("\n  Ce poti face:")
        for i, act in enumerate(actiuni, 1):
            desc = AJUTOR.get(act, act)
            print(f"    [{i}] {act:<32} ({desc})")
    print("=" * 60)


# ============================================================
#  Motor de joc
# ============================================================

def joc():
    print("\n" + "#" * 60)
    tipareste_lent("   EVADAREA DIN CONACUL BLESTEMAT", intarziere=0.04)
    tipareste_lent("   Text adventure bazat pe DFA – Lab 6 LFA", intarziere=0.02)
    print("#" * 60)
    print()
    tipareste_lent(
        "Povestea: Te-ai trezit inchis intr-un conac misterios.\n"
        "Gaseste cheia, descopera harta si deschide usa secreta!\n",
        intarziere=0.015
    )
    input("  Apasa ENTER pentru a incepe...")

    stare         = Stare("intrare")
    sir_actiuni   = []
    pasi          = 0

    while True:
        afiseaza_stare(stare, sir_actiuni)

        # Verificare stare finala / capcana
        if stare.locatie == "evadare":
            print()
            tipareste_lent("  🎉 FELICITARI! Ai reusit sa evadezi! 🎉", intarziere=0.03)
            print(f"\n  Pasi totali: {pasi}")
            print(f"  Actiuni:     {' -> '.join(sir_actiuni)}")
            break

        if stare.locatie == "camera_intunecata":
            print()
            tipareste_lent("  💀 GAME OVER. Prins pentru vecie... 💀", intarziere=0.03)
            break

        # Input
        actiuni = actiuni_posibile(stare)
        print()
        alegere = input("  Actiunea ta (sau 'exit'/'dfa'): ").strip().lower()
        print()

        if alegere in ("exit", "quit"):
            print("  La revedere!")
            break

        if alegere == "dfa":
            print(f"  Stare curenta: {stare}")
            print(f"  Stare finala:  evadare")
            print(f"  Actiuni valide: {actiuni}")
            continue

        # Shortcut numeric
        if alegere.isdigit():
            idx = int(alegere) - 1
            if 0 <= idx < len(actiuni):
                alegere = actiuni[idx]
            else:
                print("  Numar invalid.")
                continue

        # Aplicare tranzitie DFA
        stare_noua = delta(stare, alegere)

        if stare_noua is None:
            print(f"  Actiunea '{alegere}' nu e valida aici.")
            print(f"  Actiuni disponibile: {actiuni}")
            continue

        sir_actiuni.append(alegere)
        stare = stare_noua
        pasi += 1

    input("\n  Apasa ENTER pentru iesire...")


# ============================================================
#  Demo automat (demonstratie DFA)
# ============================================================

def demo():
    print("\n=== DEMO: Secventa optima de evadare (DFA trace) ===\n")

    secventa = [
        "mergi_est",           # intrare -> bucatarie
        "ia_cheie",            # bucatarie -> bucatarie [+cheie]
        "mergi_nord",          # bucatarie -> sala_mare
        "urca_scari",          # sala_mare -> etaj
        "mergi_est",           # etaj -> biblioteca
        "citeste_harta",       # biblioteca -> biblioteca [+harta]
        "mergi_vest",          # biblioteca -> etaj
        "cobora_scari",        # etaj -> sala_mare
        "deschide_usa_secreta" # sala_mare [cheie+harta] -> evadare
    ]

    stare = Stare("intrare")
    print(f"  Stare initiala: [{stare}]")

    for act in secventa:
        stare_noua = delta(stare, act)
        if stare_noua is None:
            print(f"  delta({stare}, {act}) --> TRANZITIE LIPSA ✗")
        else:
            print(f"  delta({stare}, '{act}') --> {stare_noua}")
            stare = stare_noua
            if stare.locatie == "evadare":
                print(f"\n  ✓ ACCEPTAT – stare finala: [{stare}]")
                break
            if stare.locatie == "camera_intunecata":
                print(f"\n  ✗ RESPINS – stare capcana: [{stare}]")
                break


# ============================================================
#  Entry point
# ============================================================
if __name__ == "__main__":
    if "--demo" in sys.argv:
        demo()
    else:
        joc()
