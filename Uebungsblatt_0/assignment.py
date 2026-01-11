"""Week 0 assignment.

The goal of this assignment is for you to become familiar with the VPL runtime, our provided library code, and the
way the coding assignments work. Before implementing the code below we recommend you read through the provided
documentation on the classes and function in the `propositional` module. Setting up a local dev environment and playing
around with these objects can also help get yourself comfortable with using everything in the following weeks.

The broad overview of how VPL coding assignments work (see also: Moodle FAQ) is the following:

For each assignment you will receive a Python assignment file like this one that contains some scaffolding. Your task
then is to implement these functions. What each of them is supposed to do will always be explained in your assignment
pdf and also in the docstrings you can find in the assignment files.

Together with the assignment files you will also receive some further files containing library code we've made so you
don't have to implement boring boilerplate functionality. In this assignment these e.g. are the `Formula` and
`TruthTable` classes in the `propositional` module. The code you write must work with these particular classes, you
can't e.g. implement an `evaluate` function that tries to take the formula as a plain string.

We've provided extensive documentation with each class and function that tells you how to use everything. You do not
need to understand the implementation of all of them in great detail. Some of them use rather terse Python code that
might not make a lot of sense, especially if you're not very familiar with the language. It's totally fine if you
only read the documentation and use the classes and methods as they are being advertised.

In later weeks you will also see that these library modules will be updated with further code. This will also include
implementations of previous weeks' assignment functionality if it is later needed. This means that you do not need to
copy paste any of your old code into next week's files if you want to reuse something.

Note that while you can write arbitrary code in the assignment file, you need to be careful not to change the names of
the functions you need to implement. During the testing and grading process we will only look for functions with these
specific names and other functions that might even implement the correct algorithms will be ignored.

Not all imports are available and thus, some libraries will give you an error such as "Module `assignment` tries to
import `numpy`, which does not exist". We recommend testing your code at least once, by pressing "Ausführen" or
Ctrl+F11.

If you want to write your code directly in Moodle you can use the VPL editor to do so. It is very limited in its
functionality so we recommend instead setting up a simple local dev environment to make things easier. We heavily
recommend using a local IDE since a linter and type checker catch many bugs that VPL doesn't and might only occurr
during grading of your code. In previous semesters, we often saw people make simple mistakes like typos or using
objects of the wrong type, which then lead to points deductions that would have been easily prevented by using a local
dev environment.

Once you've written all your code you can then just save it in the VPL editor (ctrl + S or the floppy disc icon in the
top left) or upload it from your local machine. You can then do a trial run by clicking the rocket icon at the left of
the top bar. This will tell our code to perform some simple tests and tell you the result. These are just for you to
make sure your code runs fine on the Moodle servers and you can repeat this as often as you like.

You can also write your own tests using the `custom_test` decorator. With it, you can specify an example input and
which output you expect. The test will then call your implementation on that input and tell you if the correct output
was generated. Instead of providing a single correct output, you can also write a function that checks whether the
output is correct or not. The exact functionality is described in the `custom_test` docs in the util module.
Your custom tests will be run together with our tests when clicking the rocket button in VPL. If you just want to run
your tests, you can click the debug button instead. If you want to run your tests locally, just add run the assignment
file as a python script. The `run_custom_tests` docs explain further configuration options for this.

After the submission period is over, the assignment will be graded by us, and points will be awarded to your
"Abgabegruppe". You will then receive your actual assignment points and a feedback comment telling you which parts were
correct and which caused deductions. You do not need to trigger this grading manually, just make sure you've uploaded
the final version you want to be graded before the submission deadline is over.

If there's any questions left, feel free to ask us in the forum!
"""

from propositional import And, Constant, Formula, Impl, Interpretation, Neg, Or, Symbol, TruthTable
from util import custom_test, run_custom_tests

A, B = Symbol.auto()


@custom_test(input=(A & B, {A: True, B: False}), output=False, name="first test")
@custom_test((A | B, {A: True, B: True}), True)
def evaluate(formula: Formula, interpretation: Interpretation) -> bool:
    """Evaluates the truth value of a formula under a given interpretation.

    The passed formula will be an instance of the `Formula` class defined in the `propositional` module. Check the
    documentation there to find out more about how it works and what you can do with them. The interpretation will be a
    simple `dict` mapping Symbol objects to bools. You can assume that the interpretation will always contain all
    symbols occurring within the formula. The return value needs to be a simple bool that is the truth value of the
    formula under that interpretation.

    For example, `formula` might be set to `Or(Symbol("A"), Symbol("B"))` and `interpretation` to
    `{Symbol("A"): True, Symbol("B"): False}`. Your implementation needs to then return `True`.
    """
    assert formula.symbols <= interpretation.keys()

    ...  # your code here

    label = formula.label
    if (label == "/\\"):
        return evaluate(formula.first, interpretation) and evaluate(formula.second, interpretation)
        
    elif (label == "\\/"):
        return evaluate(formula.first, interpretation) or evaluate(formula.second, interpretation)
        
    elif (label == "->"):
        return evaluate(formula.first.__invert__(), interpretation) or evaluate(formula.second, interpretation)
        
    elif (label == "~"):
        return not evaluate(formula.subformula, interpretation)
    
    elif (label == "1"):
        return True
    
    elif (label == "0"):
        return False
        
    else:
        return interpretation[Symbol(label)]
     


def generate_truth_table(formula: Formula) -> TruthTable:
    """Creates a truth table for a formula.

    This function needs to create an instance of the `TruthTable` class found in the `propositional` module and fill
    its data correctly such that it represents the truth value of the given formula for every possible interpretation of
    the formula's symbols. The `TruthTable` class defines a simple mapping of interpretation to truth values, but can be
    used in various ways. Its documentation will give you more detail on how to use it. N.B. it's implementation is
    fairly complex and intimidating looking, you don't need to understand how it works internally, understanding the
    documentation is enough to get how to use it.

    For example, given a formula `Or(Symbol("A"), Symbol("B"))` your implementation should create a `TruthTable`
    with this string representation:
    ```
     A B │ φ
    ╶────┼───
     0 0 │ 0
     0 1 │ 1
     1 0 │ 1
     1 1 │ 1

    ```
    """

    ...  # your code here

    # create Table
    symbolList = formula.symbols
    table = TruthTable(symbolList)
    
    # data insertion
    for i in range(0, len(table._values)):
        pairs = []
        for j in range(0, len(table._symbols)):
            pairs.append((table._symbols[j], table._interpretation_tuple(i)[j]))
        
        table[table._interpretation_tuple(i)] =  evaluate(formula, dict(pairs))
        
    return table


if __name__ == "__main__":
    run_custom_tests()
