# ============================================================
#  Lab 6 – Jocul Omulețului cu Cheie
#          Text adventure bazat pe DFA
#
#  DFA-ul este citit dintr-un fisier .txt cu formatul:
#    stari=s1,s2,...
#    alfabet=N,S,E,V
#    stare_initiala=s0
#    stari_finale=sf1,sf2
#    stare,simbol=stare_urmatoare
#    ...
#
#  Stările encodează locația + inventarul:
#    ex: hall_faraCheie_faraPotiune
#        garden_cuCheie_cuPotiune
#
#  Finale: heaven (victorie) sau hell (înfrângere)
# ============================================================

import sys
import time

# ============================================================
#  Parser fișier DFA
# ============================================================

def parse_dfa(file_name):
    """
    Citeste un fisier DFA in formatul:
        stari=...
        alfabet=...
        stare_initiala=...
        stari_finale=...
        stare,simbol=stare_urmatoare
    Returneaza un dict cu toate componentele.
    """
    dfa = {
        "stari":          set(),
        "alfabet":        set(),
        "stare_initiala": None,
        "stari_finale":   set(),
        "tranzitii":      {},
    }

    try:
        with open(file_name, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue

                if line.startswith("stari="):
                    dfa["stari"] = set(line[len("stari="):].split(","))

                elif line.startswith("alfabet="):
                    dfa["alfabet"] = set(line[len("alfabet="):].split(","))

                elif line.startswith("stare_initiala="):
                    dfa["stare_initiala"] = line[len("stare_initiala="):]

                elif line.startswith("stari_finale="):
                    dfa["stari_finale"] = set(line[len("stari_finale="):].split(","))

                elif "=" in line and "," in line.split("=")[0]:
                    # format: stare,simbol=stare_urmatoare
                    stanga, dreapta = line.split("=", 1)
                    parti = stanga.rsplit(",", 1)
                    if len(parti) == 2:
                        stare, simbol = parti[0].strip(), parti[1].strip()
                        dfa["tranzitii"][(stare, simbol)] = dreapta.strip()

        print(f"[OK] DFA incarcat: {len(dfa['stari'])} stari, "
              f"{len(dfa['tranzitii'])} tranzitii.\n")
    except FileNotFoundError:
        print(f"[EROARE] Fisierul '{file_name}' nu a fost gasit.")
    return dfa


# ============================================================
#  Descrieri și hărți (cosmetic layer peste DFA)
# ============================================================

# Descrierea fiecarei camere (indiferent de inventar)
DESCRIERI_CAMERA = {
    "hall":     "HOLUL CENTRAL al conacului. Praf si umbrele. Scari spre nord, laborator la vest.",
    "lab":      "LABORATORUL. Sticle cu lichide colorate pe rafturi. Miroase a sulf.",
    "library":  "BIBLIOTECA. Mii de carti prafoase. Un pasaj secret se ghiceste la vest.",
    "workshop": "ATELIERUL. Unelte vechi si lacate ruginite. Pe bancul de lucru sta o CHEIE.",
    "garden":   "GRADINA. Iarba inalta, cerul intunecat. O poarta sudica duce spre necunoscut.",
    "heaven":   "🌟 HEAVEN! Lumina orbitoare. Ai reusit — esti salvat! 🌟",
    "hell":     "🔥 HELL! Flacari si intuneric. Ai intrat fara potiunea de protectie... 🔥",
}

# Ce spune jocul cand ai sau nu ai obiectele
DESCRIERI_INVENTAR = {
    ("workshop", False, False): "\n  [Pe bancul de lucru e o CHEIE. O iei automat cand esti aici.]",
    ("lab",      True,  False): "\n  [Pe raft e o POTIUNE. O iei automat cand esti aici cu cheia!]",
    ("lab",      True,  True):  "\n  [Ai deja potiunea. Laboul si-a facut treaba.]",
    ("garden",   True,  True):  "\n  [Ai cheia SI potiunea. Poarta de sud te asteapta!]",
    ("garden",   True,  False): "\n  [Ai cheia dar NU ai potiunea. Nu intra pe poarta de sud!]",
}

DIRECTII = {
    "N": "Nord",
    "S": "Sud",
    "E": "Est",
    "V": "Vest",
}


def extrage_info(stare):
    """
    Din numele starii (ex: hall_cuCheie_faraPotiune)
    extrage (camera, are_cheie, are_potiune).
    """
    parti = stare.split("_")

    camera = parti[0]
    are_cheie   = "cuCheie"   in stare
    are_potiune = "cuPotiune" in stare

    return camera, are_cheie, are_potiune


def descrie_stare(stare):
    """Genereaza textul de descriere pentru starea curenta."""
    if stare in ("heaven", "hell"):
        return DESCRIERI_CAMERA.get(stare, stare)

    camera, are_cheie, are_potiune = extrage_info(stare)

    inventar = []
    if are_cheie:   inventar.append("cheie")
    if are_potiune: inventar.append("potiune")

    text = DESCRIERI_CAMERA.get(camera, camera)
    extra = DESCRIERI_INVENTAR.get((camera, are_cheie, are_potiune), "")
    text += extra

    if inventar:
        text += f"\n  Inventar: {', '.join(inventar)}"
    else:
        text += "\n  Inventar: gol"

    return text


# ============================================================
#  Motor de joc
# ============================================================

def tipareste_lent(text, intarziere=0.015):
    for ch in text:
        print(ch, end="", flush=True)
        time.sleep(intarziere)
    print()


def afiseaza_stare(stare, tranzitii, alfabet, sir_actiuni):
    print("\n" + "=" * 60)
    tipareste_lent(descrie_stare(stare), intarziere=0.008)
    print("-" * 60)
    print(f"  Stare DFA: [{stare}]")
    if sir_actiuni:
        print(f"  Pasi:      {' -> '.join(sir_actiuni)}")

    # Afiseaza directiile disponibile (doar cele care schimba starea)
    directii_utile = []
    for simbol in sorted(alfabet):
        urmatoare = tranzitii.get((stare, simbol))
        if urmatoare and urmatoare != stare:
            directii_utile.append((simbol, urmatoare))

    if directii_utile:
        print("\n  Directii posibile:")
        for i, (simbol, dst) in enumerate(directii_utile, 1):
            print(f"    [{i}/{simbol}] Mergi {DIRECTII.get(simbol, simbol)}")
    print("=" * 60)


def joc(dfa):
    """Ruleaza jocul interactiv."""
    tranzitii     = dfa["tranzitii"]
    stari_finale  = dfa["stari_finale"]
    alfabet       = dfa["alfabet"]
    stare         = dfa["stare_initiala"]
    sir_actiuni   = []

    print("\n" + "#" * 60)
    tipareste_lent("   JOCUL OMULEȚULUI CU CHEIE", intarziere=0.04)
    tipareste_lent("   Text adventure bazat pe DFA – Lab 6 LFA", intarziere=0.02)
    print("#" * 60)
    print()
    tipareste_lent(
        "Esti blocat intr-un conac misterios.\n"
        "Misiunea ta: gaseste CHEIA din atelier, ia POTIUNEA din laborator,\n"
        "apoi traverseaza GRADINA spre sud... daca ai curaj!\n",
        intarziere=0.012
    )
    input("  Apasa ENTER pentru a incepe...")

    while True:
        afiseaza_stare(stare, tranzitii, alfabet, sir_actiuni)

        # Verificare finale
        if stare == "heaven":
            print()
            tipareste_lent("  🎉 AI CASTIGAT! Felicitari! 🎉", intarziere=0.04)
            print(f"\n  Total pasi: {len(sir_actiuni)}")
            print(f"  Ruta: {' -> '.join(sir_actiuni)}")
            break
        if stare == "hell":
            print()
            tipareste_lent("  💀 AI PIERDUT! Ai intrat in gradina fara potiune... 💀", intarziere=0.04)
            print(f"\n  Total pasi: {len(sir_actiuni)}")
            break

        print()
        intrare = input("  Directia (N/S/E/V) sau 'dfa'/'exit': ").strip().upper()
        print()

        if intrare in ("EXIT", "Q"):
            print("  La revedere!")
            break

        if intrare == "DFA":
            print(f"  Stare curenta:  {stare}")
            print(f"  Stari finale:   {stari_finale}")
            print(f"  Nr. tranzitii:  {len(tranzitii)}")
            continue

        if intrare not in alfabet:
            print(f"  Directie invalida. Alege din: {sorted(alfabet)}")
            continue

        # Aplica tranzitia DFA
        stare_noua = tranzitii.get((stare, intrare))
        if stare_noua is None:
            print(f"  Nu exista tranzitie din [{stare}] cu '{intrare}'.")
            continue

        sir_actiuni.append(intrare)
        stare = stare_noua

    input("\n  Apasa ENTER pentru iesire...")


# ============================================================
#  Mod demo – trace DFA pentru ruta optima
# ============================================================

def demo(dfa):
    """
    Afiseaza trace-ul DFA pentru ruta optima spre heaven:
    hall -> library -> workshop (+cheie) -> library -> hall
         -> lab (+potiune) -> hall -> library -> workshop -> garden -> heaven
    """
    tranzitii = dfa["tranzitii"]

    # Ruta optima spre heaven
    secventa = ["N", "V", "E", "S", "V", "E", "N", "V", "V", "S"]

    print("\n=== DEMO: Ruta optima spre HEAVEN (DFA trace) ===\n")

    stare = dfa["stare_initiala"]
    print(f"  Stare initiala: [{stare}]")

    for i, simbol in enumerate(secventa, 1):
        stare_noua = tranzitii.get((stare, simbol))
        if stare_noua is None:
            print(f"  Pas {i}: delta({stare}, {simbol}) --> TRANZITIE LIPSA ✗")
            break
        print(f"  Pas {i}: delta([{stare}], '{simbol}') --> [{stare_noua}]")
        stare = stare_noua
        if stare in dfa["stari_finale"]:
            emoji = "✓ HEAVEN" if stare == "heaven" else "✗ HELL"
            print(f"\n  Stare finala: [{stare}] --> {emoji}")
            break


# ============================================================
#  Vizualizare DFA (afisare tabela de tranzitii)
# ============================================================

def print_dfa(dfa):
    """Afiseaza tabela de tranzitii completa a DFA-ului."""
    print("\n=== Tabela de tranzitii DFA ===\n")
    alfabet = sorted(dfa["alfabet"])
    header = f"  {'Stare':<45}" + "".join(f"{s:>8}" for s in alfabet)
    print(header)
    print("  " + "-" * (45 + 8 * len(alfabet)))
    for stare in sorted(dfa["stari"]):
        marca = " (*)" if stare in dfa["stari_finale"] else \
                " (I)" if stare == dfa["stare_initiala"] else "    "
        rand = f"  {stare + marca:<45}"
        for simbol in alfabet:
            dst = dfa["tranzitii"].get((stare, simbol), "-")
            rand += f"{dst:>8}" if len(dst) <= 7 else f"  {dst[:5]+'..'}"
        print(rand)
    print()


# ============================================================
#  Entry point
# ============================================================

if __name__ == "__main__":
    fisier = "dfa_joc.txt"
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            fisier = arg

    dfa = parse_dfa(fisier)
    if not dfa["stare_initiala"]:
        print("DFA invalid. Iesire.")
        sys.exit(1)

    if "--demo" in sys.argv:
        demo(dfa)
    elif "--dfa" in sys.argv:
        print_dfa(dfa)
    else:
        joc(dfa)
