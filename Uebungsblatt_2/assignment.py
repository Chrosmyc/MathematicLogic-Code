"""Week 2 assignment."""

from propositional import Formula, And, Or, Neg, Impl, Constant, Symbol, TruthTable, Interpretation
#from propositional import And, Constant, Formula, Impl, Interpretation, Neg, Or, Symbol, TruthTable

from util import run_custom_tests


def nnf_positive(formula: Formula) -> Formula:
    """Returns an equivalent Formula in negation normal form.

    The output needs to be a formula satisfying the following conditions:
        1. It is equivalent to the input formula.
        2. It does not contain any implications (`Impl`).
        3. All negations in it must appear directly in front of symbols.

    For example, given `~(X & Y)` the expected output is `~X | ~Y`.
    """

    ...  # your code here
    
    if isinstance(formula, Neg) :
        subformula = formula.subformula
        if not isinstance(subformula, Symbol) or not isinstance(subformula, Constant):
            if isinstance(subformula, Or):
                formula = nnf_positive(Neg(subformula.first)) & nnf_positive(Neg(subformula.second))
            elif isinstance(subformula, And):
                formula = nnf_positive(Neg(subformula.first)) | nnf_positive(Neg(subformula.second))
            elif isinstance(subformula, Impl):
                formula = nnf_positive(subformula.first) & Neg(nnf_positive(subformula.second))
            elif isinstance(subformula, Neg):
                formula = subformula.subformula
    elif isinstance(formula, Impl):
        formula = nnf_positive(Neg(formula.first)) | nnf_positive(formula.second)
    elif isinstance(formula, Or):
        formula = nnf_positive(formula.first) | nnf_positive(formula.second)
    elif isinstance(formula, And):
        formula = nnf_positive(formula.first) & nnf_positive(formula.second)
    elif isinstance(formula, Constant):
        if formula == Constant(1):
            formula = Formula.parse("0")
        else:
            formula = Formula.parse("1")
    return formula
    

def nnf_negative(formula: Formula) -> Formula:
    """Returns a function in negation normal form that is equivalent _to the negation_ of the input formula.

    The output needs to be a formula satisfying the following conditions:
        1. It is equivalent to the negation of the input formula.
        2. It does not contain any implications (`Impl`).
        3. All negations in it must appear directly in front of symbols.
    """

    ...  # your code here
    return nnf_positive(Neg(formula))


def convert_to_dnf(formula: Formula) -> Formula:
    """Returns an equivalent formula in disjunctive normal form.

    In addition to being equivalent to the input formula, the output must be a tree of disjunctions where each "leaf"
    is a tree of conjunctions. In each of these conjunctions the final parts must be a symbol or the negation of one.

    For example, the following is a valid DNF formula:
    ```
    Or(
        first=Or(
            first=And(
                first=X,
                second=Neg(Y),
            ),
            second=X,
        ),
        second=Or(
            first=And(
                first=And(
                    first=A,
                    second=Neg(B),
                ),
                second=And(
                    first=Neg(A),
                    second=Neg(A),
                ),
            ),
            second=And(
                first=Neg(X),
                second=Y,
            ),
        ),
    )
    ```
    """

    ...  # your code here
    
     # ersetze 0 und 1
    
    formula = nnf_positive(normalize(formula))
    # enter deepest junction
    if isinstance(formula, And) or isinstance(formula, Or):
        first = convert_to_dnf(formula.first)
        second = convert_to_dnf(formula.second)
    
    # distribut
    if isinstance(formula, And):
        if isinstance(formula.first, Or):
            if isinstance(formula.second, Or):
                formula = (formula.first.first & formula.second.first) | (formula.first.second & formula.second.first) | (formula.first.first & formula.second.second) | (formula.first.second & formula.second.second)
            else:
                formula = (formula.first.first & formula.second) | (formula.first.second & formula.second)
        elif isinstance(formula.second, Or):
            formula =  (formula.first & formula.second.first) | (formula.first & formula.second.second)
    return formula
    
#Ein Haufen Hilfsfunktionen
def is_constant_true(f: Formula) -> bool:
    return isinstance(f, Constant) and f == Formula.parse("1")

def is_constant_false(f: Formula) -> bool:
    return isinstance(f, Constant) and f == Formula.parse("0")


def normalize(formula: Formula) -> Formula:
    if isinstance(formula, Neg):
        sub = normalize(formula.subformula)
        if isinstance(sub, Constant):
            return Formula.parse("1") if sub == Formula.parse("0") else Formula.parse("0")
        return Neg(sub)

    elif isinstance(formula, And):
        left = normalize(formula.first)
        right = normalize(formula.second)
        if is_constant_false(left) or is_constant_false(right):
            return Formula.parse("0")
        if is_constant_true(left):
            return right
        if is_constant_true(right):
            return left
        return left & right

    elif isinstance(formula, Or):
        left = normalize(formula.first)
        right = normalize(formula.second)
        if is_constant_true(left) or is_constant_true(right):
            return Formula.parse("1")
        if is_constant_false(left):
            return right
        if is_constant_false(right):
            return left
        return left | right

    elif isinstance(formula, Impl):
        left = normalize(formula.first)
        right = normalize(formula.second)
        return normalize(~left | right)

    else:
        return formula  # Symbol oder Konstante

#braucht man für cnf umformung
def demorgan_dnf(formula: Formula) -> Formula:
    if isinstance(formula, Neg):
        subformula = formula.subformula
        if isinstance(subformula, Or):
            return demorgan_dnf(Neg(subformula.first)) & demorgan_dnf(Neg(subformula.second))
        elif isinstance(subformula, And):
            return demorgan_dnf(Neg(subformula.first)) | demorgan_dnf(Neg(subformula.second))
        elif isinstance(subformula, Neg):
            return demorgan_dnf(subformula.subformula)
        elif isinstance(subformula, Constant):
            return Formula.parse("1") if subformula == Constant(0) else Formula.parse("0")
        else:
            return formula
    else:
        return formula


def convert_to_cnf(formula: Formula) -> Formula:
    """Returns an equivalent formula in conjunctive normal form.

    In addition to being equivalent to the input formula, the output must be a tree of conjunctions where each "leaf"
    is a tree of disjunctions. In each of these disjunctions the final parts must be a symbol or the negation of one.

    For example, the following is a valid CNF formula:
    ```
    And(
        first=And(
            first=Or(
                first=X,
                second=Neg(Y),
            ),
            second=X,
        ),
        second=And(
            first=Or(
                first=Or(
                    first=A,
                    second=Neg(B),
                ),
                second=Or(
                    first=Neg(A),
                    second=Neg(A),
                ),
            ),
            second=Or(
                first=Neg(X),
                second=Y,
            ),
        ),
    )
    ```
    """

    ...  # your code here
    formula = convert_to_dnf(Neg(formula))
    formula = demorgan_dnf(Neg(formula))
    return formula
    


if __name__ == "__main__":
    run_custom_tests()
