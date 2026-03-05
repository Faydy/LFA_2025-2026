
Dictionar = {
}
def Read(File_Name):
    try:
        with open(File_Name, 'r') as file:
            aux = None
            data = []
            for line in file:
                curr_line = line.strip().split()
                for word in curr_line:
                    if word[:2] == "//":
                        break
                    if aux is None:
                        if word == "End":
                            print("Error")
                        else:
                            aux = word
                    else:
                        if word != "End":
                            data.append(curr_line)
                        else:
                            Dictionar[aux] = []
                            print("TEst", data)
                            for x in data:
                                print(" -> " , x)
                                Dictionar[aux].append(x)
                            aux = None
                            data.clear()
    except:
        return "EROARE: Fisierul nu a fost gasit"

def GET_SECTION(Section_Name):
    if Section_Name not in Dictionar:
        return "Sectiunea nu este in fisier"
    return Dictionar[Section_Name]

Read("program.fady")
print(Dictionar)
