\# LFA 2025-2026



Acest repository conține proiectele și scripturile dezvoltate pentru laboratoarele disciplinei Limbaje Formale și Automate (LFA), anul universitar 2025-2026.



\## Structura Repository-ului



\* \*\*`lab 1/`\*\* - Parsare fișiere de configurare pentru Automate

&nbsp; \* `Lab1.py`

&nbsp; \* `program.fady`



---



\## Detalii Laboratoare



\### Lab 1: Parser pentru Definiții de Automate



Acest prim proiect este un utilitar scris în Python conceput pentru a citi și parsa fișiere text cu o sintaxă specifică. Scopul este extragerea secțiunilor relevante pentru definirea unui automat (cum ar fi alfabetul, stările și tranzițiile) și stocarea lor într-un dicționar pentru acces rapid.



\*\*Funcționalități cheie:\*\*

\* \*\*Extragere pe secțiuni:\*\* Identifică și grupează automat datele delimitate de un nume de secțiune și cuvântul cheie `End`.

\* \*\*Filtrare inteligentă:\*\* Ignoră complet liniile goale și comentariile (marcate cu `//`).

\* \*\*Încapsulare OOP:\*\* Logica este organizată în clasa `fady` pentru a preveni coliziunile de variabile și a permite reutilizarea ușoară a codului.



\*\*Formatul fișierului de intrare (`program.fady`):\*\*



```text

Sigma

0

1

End



States

q0

q1

q2

End



Transitions

q0 0 q1

q1 1 q2

End

