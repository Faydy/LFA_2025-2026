# clasa AutomatonParser
class AutomatonParser:
    # constructor de parametru numele fisierului
    def __init__(self, file_name):
        self.__filename = file_name
        self.__dictionar = {}
    # functia read care citeste sectiunile din fisier si le introduce in dictionar
    def Read(self):
        try:
            with open(self.__filename, 'r') as file:
                aux = None
                data = []
                for line in file:
                    curr_line = line.strip().split()
                    clean_line = []
                    for word in curr_line:
                        if word[:2] == "//":
                            break
                        clean_line.append(word)
                    
                    if not clean_line:
                        continue

                    if aux is None:
                        if clean_line[0] == "End":
                            print("Error")
                        else:
                            aux = clean_line[0]
                    else:
                        if clean_line[0] != "End":
                            data.append(clean_line)
                        else:
                            self.__dictionar[aux] = data.copy()
                            aux = None
                            data.clear()
                print("Citirea a fost efectuata cu succes")
        except FileNotFoundError:
            print("EROARE: fisierul nu a fost gasit")
    # afisarea intregului dictionar
    def print_all(self):
        print(self.__dictionar)
    # returneaza toate elementele unui sectiuni
    def GET_SECTION(self, Section_Name):
        if Section_Name not in self.__dictionar:
            return "Sectiunea nu este in fisier"
        return self.__dictionar[Section_Name]
    # afiseaza toate elementele unei sectiuni
    def print_SECTION(self, Section_Name):
        if Section_Name not in self.__dictionar:
            print("Sectiunea nu este in fisier")
        else:
            print(self.__dictionar[Section_Name])
# exemplu:
s = AutomatonParser("program.lfa")
s.Read()
s.print_SECTION("Sigma")
s.print_all()