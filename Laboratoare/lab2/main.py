# ============================================================
#  Lab 2 – NFA (Automat Finit Nedeterminist)
#
#  Un NFA difera de DFA prin:
#    - mai multe tranzitii posibile pentru (stare, simbol)
#    - tranzitii epsilon (simbol "eps") fara a consuma input
#
#  Format fisier .lfa:
#    - identic cu DFA, dar Trans poate contine "eps" si
#      mai multe linii cu aceeasi stare/simbol
# ============================================================

class NFAParser:
    """Parseaza un fisier .lfa si stocheaza definitia NFA."""

    def __init__(self, file_name):
        self.__filename   = file_name
        self.__dictionar  = {}

    # ------------------------------------------------------------------ #
    #  Citire fisier                                                       #
    # ------------------------------------------------------------------ #
    def Read(self):
        """Citeste fisierul .lfa."""
        try:
            with open(self.__filename, 'r') as f:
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
                            self.__dictionar[aux] = data.copy()
                            aux  = None
                            data.clear()
            print("Citirea NFA a fost efectuata cu succes.")
        except FileNotFoundError:
            print(f"EROARE: fisierul '{self.__filename}' nu a fost gasit.")

    # ------------------------------------------------------------------ #
    #  Utilitare                                                           #
    # ------------------------------------------------------------------ #
    def GET_SECTION(self, section_name):
        if section_name not in self.__dictionar:
            return []
        return self.__dictionar[section_name]

    def print_SECTION(self, section_name):
        print(f"{section_name}: {self.GET_SECTION(section_name)}")

    # ------------------------------------------------------------------ #
    #  Epsilon-closure                                                     #
    # ------------------------------------------------------------------ #
    def _epsilon_closure(self, stari, tranzitii):
        """
        Calculeaza inchiderea epsilon a unei multimi de stari.
        Returneaza toate starile accesibile prin tranzitii eps (inclusiv cele din input).
        """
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
    #  Verificare acceptare NFA                                            #
    # ------------------------------------------------------------------ #
    def verificare(self, sir):
        """
        Verifica daca sirul 'sir' este acceptat de NFA.
        Foloseste simularea pe multimi de stari (subset construction online).

        Returneaza:
            True  – sirul este acceptat
            False – sirul este respins
        """
        states_section = self.GET_SECTION("States")
        finals_section = self.GET_SECTION("Finals")
        trans_section  = self.GET_SECTION("Trans")

        if not states_section:
            print("EROARE: sectiunea States lipseste.")
            return False

        stare_initiala = states_section[0][0]
        stari_finale   = {row[0] for row in finals_section}

        # Tabela de tranzitii NFA: {(stare, simbol): [lista stari]}
        tranzitii = {}
        for row in trans_section:
            if len(row) >= 3:
                src, simbol, dst = row[0], row[1], row[2]
                cheie = (src, simbol)
                if cheie not in tranzitii:
                    tranzitii[cheie] = []
                tranzitii[cheie].append(dst)

        # --- Simulare NFA ---
        # Starea curenta = multime de stari active
        stari_active = self._epsilon_closure({stare_initiala}, tranzitii)

        print(f"\nSimulare NFA pentru sirul: '{sir}'")
        print(f"  Stari initiale (dupa eps-closure): {set(stari_active)}")

        for i, simbol in enumerate(sir):
            stari_urmatoare = set()

            for s in stari_active:
                for dst in tranzitii.get((s, simbol), []):
                    stari_urmatoare.add(dst)

            # Aplica epsilon-closure pe multimea rezultata
            stari_active = self._epsilon_closure(stari_urmatoare, tranzitii)

            print(f"  Pas {i+1}: simbol='{simbol}' -> stari active={set(stari_active)}")

            if not stari_active:
                print("  Rezultat: RESPINS (set gol de stari)")
                return False

        # Acceptare daca cel putin o stare activa e finala
        acceptat = bool(stari_active & stari_finale)
        if acceptat:
            print(f"  Stari finale atinse: {stari_active & stari_finale}")
            print("  Rezultat: ACCEPTAT")
        else:
            print(f"  Stari active la final: {set(stari_active)} (niciuna nu e stare de acceptare)")
            print("  Rezultat: RESPINS")

        return acceptat


# ============================================================
#  Demo
# ============================================================
if __name__ == "__main__":
    nfa = NFAParser("program_nfa.lfa")
    nfa.Read()

    print("\n--- Sectiuni citite ---")
    nfa.print_SECTION("Sigma")
    nfa.print_SECTION("States")
    nfa.print_SECTION("Finals")
    nfa.print_SECTION("Trans")

    # Teste
    siruri_test = ["ab", "aab", "b", "abb", ""]
    for s in siruri_test:
        nfa.verificare(s)
        print()
