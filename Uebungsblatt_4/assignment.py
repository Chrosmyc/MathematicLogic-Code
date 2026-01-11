"""Week 4 assignment."""

from propositional import CNF, CNFLiteral, Interpretation, pure_literal_rule, unit_propagation_rule, Symbol, Neg, Or, Impl, And, Constant


def simplify(formula: CNF) -> tuple[CNF, Interpretation]:
    """Simplifies the given formula until it contains no unit clauses or pure literals.

    Args:
        formula: A `CNF` object representing a formula.
    Returns:
        A tuple of the simplified formula and an interpretation of removed symbols such that all models of the input
        are extensions of the returned interpretation.
    Example:
        Given `((X) /\\ (X \\/ ~Y) /\\ (~X \\/ Y \\/ Z \\/ ~Z))` the resulting formula is `()` and the interpretation
        is `{X: True, Y: True, Z: False}`.
    """

    ...  # your code here
    
    #formula = set(formula)
    interpretation = {}
    ret = formula
    
    while True:
        wasNone = False
        current = pure_literal_rule(ret)
        if (current is not None):
            interpretation = interpretation | current[1]
        
        if (current is None):
            wasNone = True
            current = unit_propagation_rule(ret)
        else:
            current = unit_propagation_rule(ret)
        if (current is not None):
            ret = current[0]
            interpretation = interpretation | current[1]
        
        if (current is None and wasNone):
            print(interpretation)
            return ret, interpretation

    
def choose_literal(formula: CNF) -> CNFLiteral:
    """Chooses a literal from the formula, using an arbitrary heuristic.

    You do not need to optimize this heuristic in order to score full marks in this assignment.

    Args:
        formula: A `CNF` object representing a formula.
    Returns:
        A literal occurring in the formula.
    """

    ...  # your code here
    ret = formula[0][0]
    
    if (isinstance(ret, Neg)):
        ret = ret.subformula
    return ret

def dpll(formula: CNF) -> Interpretation | None:
    """The SAT solver DPLL.

    Args:
        formula: A `CNF` object representing a formula.
    Returns:
        A satisfying Interpretation if the formula is satisfiable. Or `None` if the formula is unsatisfiable.
    """

    ...  # your code here
    simple = simplify(formula)
    interpretation = simple[0]
    
    #Check if leere klausel exists
    emptyClause = False
    for clause in simple[0]:
        if len(clause) == 0:
            emptyClause = True
    
    
    if (len(simple[0]) == 0):
        return simple[1]
    elif (emptyClause):
        return None
    else:
        literal = choose_literal(formula)
        tempInterpretation = dpll(CNF(set(simple[0]).add(frozenset(literal))))
        if (tempInterpretation == None):
            tempInterpretation = dpll(CNF(set(simple[0]).add(frozenset(Neg(literal)))))
            if (tempInterpretation == None):
                return None
        return interpretation | tempInterpretation