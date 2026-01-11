"""Week 3 assignment.

In this and the following week, we are going to implement the DPLL algorithm as presented in the lecture.
Formally, it operates on formulas, which we have so far represented in Python using the `Formula` class and its
children. But conceptually, the algorithm does not think of the formulas as tree structures but rather as sets of
clauses, which are sets of literals. Because this representation makes implementing this algorithm much easier and is
closer to what a real-world implementation would look like, we will use it rather than the `Formula` classes.

The `propositional` module now implements the `CNF` and `Clause` classes. These are what the functions you will implement
this and next week will be passed and are expected to return. They behave largely the same as Python's `frozenset`
(that is, they are an immutable unordered collection of elements), whith some added utility functions to make our work
with them slightly easier.

You can construct a `CNF` object in several ways. The first is to simply pass a `Formula` object to the constructor:
`CNF(X | Y)`. This will traverse the formula and convert it from its tree representation to a set of `Clause`s. Note
that the input formula must already be in conjunctive normal form, or an error will be raised.
Alternatively, you can also pass an `Iterable` (e.g. a list or a set) of `Formula`s, which will be interpreted as the
clauses of the CNF. Again, an error will be raised if one of the input formulas is not a disjunctive clause.
Lastly, you can pass an `Iterable[Iterable[CNFLiteral]]`. That is an iterable of iterable that all yield literal
formulas. Each inner literal will then become a disjunctive clause in the CNF.
More detailed documentation on the remaining parts of the `CNF` and `Clause` classes is contained in their definitions.
"""

from propositional import CNF, Interpretation


def pure_literal_rule(formula: CNF) -> tuple[CNF, Interpretation] | None:
    """Tries to apply the pure literal rule to the given cnf.

    A pure literal is one whose complement does not occur within the formula. If one of the literals in the input
    formula is pure this function creates a new formula that is identical to the input, except that all clauses
    containing the pure literal are removed. The generated interpretation assigns the symbol of the found pure literal
    such that the literal is true, and all other symbols that only occurred in removed clauses to false.

    Args:
        formula: A `CNF` object representing a formula.
    Returns:
        If the pure literal rule can be applied, the tuple of the resulting CNF formula and interpretation of removed
        symbols. Or `None` if there are no pure literals.
    Example:
        In `((X \\/ Y) /\\ (X \\/ ~Y)) /\\ (Z \\/ ~Z)` the literal `X` is pure. The resulting formula should be
        `((Z \\/ ~Z))` and the interpretation `{X: True, Y: False}`.
    """

    ...  # your code here
    conjunctive = set(formula)
    symbols = formula.symbols
    
    #seraching pure literal
    pure = None
    flag = False
    for s in symbols:
        for clause in conjunctive:
            if (flag):
                break
            for c in clause:
                if (isinstance(c, Neg) and c.label == s):
                    flag = True
                    break
        if (not flag):
            pure = s
            break
        break
    if(pure == None):
        return pure

    #Simplify
    pure_list = []
    for i in conjunctive:
        if(pure in clause.symbols):
            pure_list.insert(0, i)
    for clause in range (len(pure_list)):
        conjunctive.remove(pure_list[clause])

    return (CNF(conjunctive), {pure: True})


def unit_propagation_rule(formula: CNF) -> tuple[CNF, Interpretation] | None:
    """Tries to apply the unit propagation rule to the given cnf.

    A unit is a clause which contains only a single literal. If the input formula contains a unit this function creates
    a new formula that is identical to it, except that all clauses containing the unit clause's literal are removed and
    that literal's complement is removed from all other clauses. The generated interpretation assigns the symbol of
    that literal such that the literal is true, and all other symbols that only occurred in removed clauses to false.

    Args:
        formula: A `CNF` object representing a formula.
    Returns:
        If the unit propagation rule can be applied, the tuple of the resulting CNF formula and interpretation of
        removed symbols. Or `None` if there are no units.
    Example:
        In `((X) /\\ (X \\/ ~Y)) /\\ (Z \\/ ~Z)` the clause `(X)` is a unit. The resulting formula should be
        `((Z \\/ ~Z))` and the interpretation `{X: True, Y: False}`.
    """

    ...  # your code here
    conjunctive = set(formula)
    
    #searching unit clause
    unit = None
    for clause in conjunctive:
        if ((len(clause) == 1) and (not isinstance(clause, Neg))):
            unit = next(iter(clause))
            break
    if (unit == None):
        return None

    #Simplify
    new_formula = set()
    for clause in conjunctive:
        if (unit in clause):
            continue
        new_clause = set(l for l in clause if l != Neg(unit))
        new_formula.add(new_clause)

    return (CNF(new_formula), {unit: True})
