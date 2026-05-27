# ============================================================
#  Lab 1 – DFA (Automat Finit Determinist)
#  Citeste un automat din fisier .lfa si verifica acceptarea
# ============================================================

class AutomatonParser:
    """Parseaza un fisier .lfa si stocheaza sectiunile intr-un dictionar."""

    def __init__(self, file_name):
        self.__filename = file_name
        self.__dictionar = {}

    # ------------------------------------------------------------------ #
    #  Citire fisier                                                       #
    # ------------------------------------------------------------------ #
    def Read(self):
        """Citeste fisierul .lfa si populeaza dictionarul intern."""
        try:
            with open(self.__filename, 'r') as file:
                aux  = None   # numele sectiunii curente
                data = []     # liniile acumulate in sectiunea curenta

                for line in file:
                    curr_line = line.strip().split()
                    clean_line = []

                    for word in curr_line:
                        if word[:2] == "//":   # ignora comentariile
                            break
                        word = word.replace(",", "")
                        clean_line.append(word)

                    if not clean_line:         # ignora liniile goale
                        continue

                    if aux is None:
                        aux = clean_line[0]    # primul token = nume sectiune
                    else:
                        if clean_line[0] != "End":
                            data.append(clean_line)
                        else:
                            self.__dictionar[aux] = data.copy()
                            aux  = None
                            data.clear()

            print("Citirea a fost efectuata cu succes.")
        except FileNotFoundError:
            print(f"EROARE: fisierul '{self.__filename}' nu a fost gasit.")

    # ------------------------------------------------------------------ #
    #  Utilitare                                                           #
    # ------------------------------------------------------------------ #
    def print_all(self):
        """Afiseaza tot dictionarul intern."""
        print(self.__dictionar)

    def GET_SECTION(self, section_name):
        """Returneaza toate elementele unei sectiuni."""
        if section_name not in self.__dictionar:
            return "Sectiunea nu este in fisier"
        return self.__dictionar[section_name]

    def print_SECTION(self, section_name):
        """Afiseaza elementele unei sectiuni."""
        result = self.GET_SECTION(section_name)
        print(result)

    # ------------------------------------------------------------------ #
    #  Verificare acceptare DFA                                            #
    # ------------------------------------------------------------------ #
    def verificare(self, sir):
        """
        Verifica daca sirul 'sir' este acceptat de DFA.

        Parametri:
            sir (str): sirul de caractere de verificat

        Returneaza:
            True  – sirul este acceptat
            False – sirul este respins
        """
        # --- Extragere componente automat ---
        states_section = self.GET_SECTION("States")
        finals_section = self.GET_SECTION("Finals")
        trans_section  = self.GET_SECTION("Trans")

        if isinstance(states_section, str):   # sectiunea lipseste
            print("EROARE: sectiunea States lipseste.")
            return False

        stare_initiala = states_section[0][0]  # prima stare din sectiune = initiala
        stari_finale   = {row[0] for row in finals_section}

        # Construieste tabela de tranzitii: {(stare, simbol): stare_urmatoare}
        tranzitii = {}
        for row in trans_section:
            if len(row) >= 3:
                src, simbol, dst = row[0], row[1], row[2]
                tranzitii[(src, simbol)] = dst

        # --- Simulare DFA ---
        stare_curenta = stare_initiala
        print(f"\nSimulare DFA pentru sirul: '{sir}'")
        print(f"  Stare initiala: {stare_curenta}")

        for i, simbol in enumerate(sir):
            cheie = (stare_curenta, simbol)
            if cheie in tranzitii:
                stare_urmatoare = tranzitii[cheie]
                print(f"  Pas {i+1}: delta({stare_curenta}, {simbol}) -> {stare_urmatoare}")
                stare_curenta = stare_urmatoare
            else:
                print(f"  Pas {i+1}: delta({stare_curenta}, {simbol}) -> TRANZITIE INEXISTENTA")
                print("  Rezultat: RESPINS (tranzitie lipsa)")
                return False

        # --- Verificare stare finala ---
        acceptat = stare_curenta in stari_finale
        if acceptat:
            print(f"  Stare finala: {stare_curenta} (stare de acceptare)")
            print("  Rezultat: ACCEPTAT")
        else:
            print(f"  Stare finala: {stare_curenta} (NU este stare de acceptare)")
            print("  Rezultat: RESPINS")

        return acceptat


# ============================================================
#  Demo
# ============================================================
if __name__ == "__main__":
    parser = AutomatonParser("program.lfa")
    parser.Read()

    print("\n--- Sectiuni citite ---")
    parser.print_SECTION("Sigma")
    parser.print_SECTION("States")
    parser.print_SECTION("Finals")
    parser.print_SECTION("Trans")

    # Testeaza mai multe siruri
    siruri_test = ["01", "001", "0101", "10", ""]
    for s in siruri_test:
        parser.verificare(s)
        print()
