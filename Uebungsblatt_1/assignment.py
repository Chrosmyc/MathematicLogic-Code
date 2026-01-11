"""Week 1 assignment."""
from typing import Literal

from propositional import *

Entry = Literal[1, 2, 3, 4, 5, 6, 7, 8, 9] | None
Row = tuple[Entry, Entry, Entry, Entry, Entry, Entry, Entry, Entry, Entry]
Sudoku = tuple[Row, Row, Row, Row, Row, Row, Row, Row, Row]

def main():
    generate_sudoku_cnf(Sudoku)

def generate_sudoku_cnf(sudoku: Sudoku) -> Formula:
    """Generates a formula in CNF that models a 9x9 sudoku.

    The input will be a tuple containing 9 entries, each specifying a row of the sudoku. Each row contains nine entries
    that describe what the initial entry in that space of the sudoku is. If it is an `int`, it refers to the
    corresponding digit, if it is `None` it means that space is empty.

    The output formula is most likely going to be a fairly large formula. In principle, that is not an issue, but it
    can lead to problems if it also has a large depth. Since many algorithms that operate on formulas are implemented
    recusively, they traverse the entire tree until they find a leaf and create a new stack frame for every visited
    node. This can lead to the program crashing, since the total number of stack frames is limited. To prevent this,
    we recommend using the `.shallow()` method on the generated formula. It will restructure it in such a way that its
    depth is greatly reduced. For more details, see the method's documentation.

    The output formula must be in CNF. That is, it must be a conjunction of disjunctions of literals.

    For example, this sudoku:
    ```
    ┏━━━┯━━━┯━━━┳━━━┯━━━┯━━━┳━━━┯━━━┯━━━┓
    ┃   │   │ 5 ┃   │   │   ┃   │   │   ┃
    ┠───┼───┼───╂───┼───┼───╂───┼───┼───┨
    ┃   │   │   ┃   │   │   ┃   │   │   ┃
    ┠───┼───┼───╂───┼───┼───╂───┼───┼───┨
    ┃   │   │ 7 ┃   │   │   ┃   │   │   ┃
    ┣━━━┿━━━┿━━━╋━━━┿━━━┿━━━╋━━━┿━━━┿━━━┫
    ┃   │   │   ┃   │   │   ┃   │   │   ┃
    ┠───┼───┼───╂───┼───┼───╂───┼───┼───┨
    ┃   │   │   ┃   │ 3 │   ┃   │   │   ┃
    ┠───┼───┼───╂───┼───┼───╂───┼───┼───┨
    ┃   │   │   ┃   │   │   ┃   │   │   ┃
    ┣━━━┿━━━┿━━━╋━━━┿━━━┿━━━╋━━━┿━━━┿━━━┫
    ┃   │   │   ┃   │   │   ┃   │   │   ┃
    ┠───┼───┼───╂───┼───┼───╂───┼───┼───┨
    ┃   │   │   ┃   │   │ 8 ┃   │   │   ┃
    ┠───┼───┼───╂───┼───┼───╂───┼───┼───┨
    ┃   │   │   ┃   │   │   ┃   │   │   ┃
    ┗━━━┷━━━┷━━━┻━━━┷━━━┷━━━┻━━━┷━━━┷━━━┛
    ```
    Is represented in Python like this:
    ```py
    (
        (None, None,    5, None, None, None, None, None, None),
        (None, None, None, None, None, None, None, None, None),
        (None, None,    7, None, None, None, None, None, None),
        (None, None, None, None, None, None, None, None, None),
        (None, None, None, None,    3, None, None, None, None),
        (None, None, None, None, None, None, None, None, None),
        (None, None, None, None, None, None, None, None, None),
        (None, None, None, None, None,    8, None, None, None),
        (None, None, None, None, None, None, None, None, None),
    )
    ```
    And a valid output looks something like this:
    ```
    And(
        first=And(
            first=Or(
                first=Or(
                    first=X,
                    second=Y,
                ),
                second=Neg(X),
            ),
            second=And(
                first=Or(
                    first=X,
                    second=Neg(Y),
                ),
                second=Y,
            ),
        ),
        second=Neg(X),
    )
    ```

    The above sudoku is solvable, so your function needs to output a satisfiable formula for it.
    On the other hand, the following sudoku has no valid solutions and thus needs to lead to an unsatisfiable formula:
    ```
    ┏━━━┯━━━┯━━━┳━━━┯━━━┯━━━┳━━━┯━━━┯━━━┓
    ┃   │   │ 5 ┃   │ 5 │   ┃   │   │   ┃
    ┠───┼───┼───╂───┼───┼───╂───┼───┼───┨
    ┃   │   │   ┃   │   │   ┃   │   │   ┃
    ┠───┼───┼───╂───┼───┼───╂───┼───┼───┨
    ┃   │   │   ┃   │   │   ┃   │   │   ┃
    ┣━━━┿━━━┿━━━╋━━━┿━━━┿━━━╋━━━┿━━━┿━━━┫
    ┃   │   │   ┃   │   │   ┃   │   │   ┃
    ┠───┼───┼───╂───┼───┼───╂───┼───┼───┨
    ┃   │   │   ┃   │   │   ┃   │   │   ┃
    ┠───┼───┼───╂───┼───┼───╂───┼───┼───┨
    ┃   │   │   ┃   │   │   ┃   │   │   ┃
    ┣━━━┿━━━┿━━━╋━━━┿━━━┿━━━╋━━━┿━━━┿━━━┫
    ┃   │   │   ┃   │   │   ┃   │   │   ┃
    ┠───┼───┼───╂───┼───┼───╂───┼───┼───┨
    ┃   │   │   ┃   │   │   ┃   │   │   ┃
    ┠───┼───┼───╂───┼───┼───╂───┼───┼───┨
    ┃   │   │   ┃   │   │   ┃   │   │   ┃
    ┗━━━┷━━━┷━━━┻━━━┷━━━┷━━━┻━━━┷━━━┷━━━┛
    ```
    """

    ...  # your code here
    #Auf jedem Feld steht mindestens eine Zahl
    phi1 = ""
    temp1 = ""
    for i in range (1,10):
        for j in range (1,10):
            for k in range (1,10):
                if(k != 1):
                    temp1 = "(" + temp1 + "\\/P" + str(i) + str(j) + str(k) + ")"
                else:
                    temp1 = "P" + str(i) + str(j) + str(k)
            if(j != 1):
                phi1 = "(" + phi1 + "/\\" + temp1 +")"
            else:
                phi1 = temp1
            temp1 = ""
    formula_phi1 = Formula.parse(phi1)
    formula_phi1.shallow()


    #Auf jedem Feld steht höchstens eine Zahl
    phi2 = ""
    for i in range (1,3):
        for j in range (1,3):
            for k in range (1,3):
                for l in range (1,3):
                    if(k != l):
                        if(l == 1 and k == 2):
                            phi2 = "(P" + str(i) + str(j) + str(k) + "/\\P" + str(i) + str(j) + str(l)+ ")"
                        else:
                            phi2 = "(" + phi2 + "/\\~(P" + str(i) + str(j) + str(k) + "/\\P" + str(i) + str(j) + str(l)+ "))"
    formula_phi2 = Formula.parse(phi2)
    formula_phi2.shallow()


    #Jede Zahl kommt in jeder Zeile vor
    phi3 = ""
    temp3 = ""
    for i in range (1,10):
        for k in range (1,10):
            for j in range (1,10):
                if(j != 1):
                    temp3 = "(" + temp3 + "\\/P" + str(i) + str(j) + str(k) + ")"
                else:
                    temp3 = "P" + str(i) + str(j) + str(k)
            if(k != 1):
                phi3 = "(" + phi3 + "/\\" + temp3 +")"
            else:
                phi3 = temp3
            temp3 = ""
    formula_phi3 = Formula.parse(phi3)
    formula_phi3.shallow()

    


    #Jede Zahl kommt in jeder Spalte vor
    phi4 = ""
    temp4 = ""
    for j in range (1,10):
        for k in range (1,10):
            for i in range (1,10):
                if(i != 1):
                    temp4 = "(" + temp4 + "\\/P" + str(i) + str(j) + str(k) + ")"
                else:
                    temp4 = "P" + str(i) + str(j) + str(k)
            if(k != 1):
                temp4 = phi4 = "(" + phi4 + "/\\" + temp4 +")"
            else:
                phi4 = temp4
            temp4 = ""
    formula_phi4 = Formula.parse(phi4)
    formula_phi4.shallow()


    #Jede Zahl kommt in jedem Block vor“
    phi5 = ""
    temp5 = ""
    for i in range (0,3):
        for j in range (0,3):
            for k in range (1,10):
                for l in range (1,4):
                    for m in range (1,4):
                        if(m == 1 and l == 1):
                            temp5 = "P" + str(3*i+l) + str(3*j+m) + str(k)
                        else:
                            temp5 = "(" + temp5 + "\\/P" + str(3*i+l) + str(3*j+m) + str(k) + ")"
                if(k != 1):
                    phi5 = "(" + phi5 + "/\\" + temp5 +")"
                else:
                    phi5 = temp5
                temp5 = ""
    formula_phi5 = Formula.parse(phi5)
    formula_phi5.shallow()


    #combining formulas phi1 to phi5
    phi = And(formula_phi1, And(formula_phi2, And(formula_phi3, And(formula_phi4, formula_phi5))))
    phi.shallow()
    return phi

if __name__ == "__main__":
    main()