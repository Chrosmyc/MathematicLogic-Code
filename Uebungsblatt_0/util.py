"""Utility module used for other modules."""
from __future__ import annotations

import operator
import sys
from collections.abc import Callable, Collection, Container, Iterable, Sequence, Sized
from dataclasses import InitVar, dataclass, fields, is_dataclass
from dis import get_instructions
from functools import lru_cache, reduce, update_wrapper, wraps
from inspect import get_annotations
from itertools import count, groupby, pairwise, repeat, takewhile
from operator import length_hint
from traceback import format_exception
from types import NoneType, UnionType
from typing import (
    Annotated,
    Any,
    ClassVar,
    Final,
    Generic,
    Literal,
    LiteralString,
    Never,
    NoReturn,
    NotRequired,
    Protocol,
    Self,
    TypeVarTuple,
    Union,  # pyright: ignore[reportDeprecated]
    cast,
    get_args,
    get_origin,
    runtime_checkable,
)

from typing_extensions import ParamSpec, ReadOnly, TypeVar

T = TypeVar("T", infer_variance=True)
S = TypeVar("S")
Args = TypeVarTuple("Args")
P = ParamSpec("P")


class PyMaLoError(Exception):
    """Common base class for all custom exceptions raised by the pymalo package."""


@runtime_checkable
class Copyable(Protocol):
    def copy(self) -> Self: ...


@runtime_checkable
class IterableContainer(Iterable[T], Container[T], Protocol[T]):
    pass


def memoize(method: Callable[[T], S]) -> Callable[[T], S]:
    """A method decorator for parameterless methods of immutable classes that
    memoizes the return value to avoid recalculation.

    Parameters:
        method: method to modify.

    Returns:
        The given method, modified so that after its first execution, its
        functionality is replaced with simply returning the value calculated by
        its first execution. If the value calculated by the given method has a
        `copy()` method, then instead of returning this value, each
        execution of the returned method, including the first one, makes a fresh
        call to this `copy()` method and returns the result.
    """
    methodname = method.__name__

    @wraps(method)
    def wrapper(self: T) -> S:
        value = method(self)
        if isinstance(value, Copyable):

            def new() -> S:
                return value.copy()

        else:

            def new() -> S:
                return value

        object.__setattr__(self, methodname, update_wrapper(new, method))
        return new()

    return wrapper


def _get_returning_variable_names() -> tuple[str, ...]:
    """Determines the number and names of the variables that the calling function's return values are assigned to."""
    try:
        raise ValueError  # noqa: TRY301
    except ValueError as e:
        tb = e.__traceback__
        assert tb is not None
        frame = tb.tb_frame.f_back
        assert frame is not None
        frame = frame.f_back
        if frame is None:
            raise ValueError from None
    instr = get_instructions(frame.f_code)
    instr_list = list(instr)
    instr = iter(instr_list)
    for instruction, next_instruction in pairwise(instr):
        if instruction.offset <= frame.f_lasti < next_instruction.offset:
            break
    else:
        raise RuntimeError
    if next_instruction.opname != "UNPACK_SEQUENCE":
        store_instructions = (next_instruction,)
    else:
        store_instructions = tuple(takewhile(lambda i: i.opname.startswith("STORE"), instr))
    out: list[str] = []
    for instruction in store_instructions:
        if isinstance(instruction.argval, tuple):
            out.extend(instruction.argval)
        else:
            out.append(instruction.argval)
    return tuple(out)


@dataclass(frozen=True, kw_only=True)
class CustomTest(Generic[*Args, T]):
    """Defines a custom test that will be run alongside the predefined tests.

    It's recommended to not construct these tests directly, but instead use the `custom_test` decorator.
    """

    input: tuple[*Args]
    """A tuple containing the input values the function will be tested with."""

    output: T | Collection[T] | Callable[[T], bool]
    """The expected output value."""

    name: str | None = None
    """The name of the test as displayed in the VPL output.
    
    If set to `None`, it will default to the input.
    """

    func: Callable[[*Args], T]
    """The tested function."""

    _from_decorator: bool = False

    _tests: ClassVar[list[CustomTest[*tuple[Any, ...], Any]]] = []

    def __post_init__(self) -> None:
        self._tests.append(self)

    def return_type(self) -> object:
        return get_annotations(self.func, eval_str=True)["return"]


def custom_test(
    input: tuple[object, ...] | object,
    output: object | Collection[object] | Callable[[object], bool],
    name: str | None = None,
) -> Callable[[Callable[P, T]], Callable[P, T]]:
    """Defines a custom test that will be run alongside the predefined tests.

    Use this by decorating the function you want to test with this and specify the input and expected output you want
    to use in the test. When you run the predefined tests in the VPL, your custom tests will then also be run and check
    whether the function returns the expected output given that input. You can add tests to any of your functions. To
    add multiple tests for a single function, you can just stack multiple decorators on top of each other.

    For example:
    ```
    @custom_test((0, 1, 2), 3)
    @custom_test((3, 4, 5), 12)
    def add(a: int, b: int, c: int) -> int:
        return b + c
    ```
    Will result in the VPL execution results also including these lines:
    ```
    add(0, 1, 2): passed
    add(3, 4, 5): error; returned 9 instead of 12
    ```

    The output can be specified in any of three ways:
    - A plain value: The test passes if the tested function returns a value that is equal to it.
    - A container of values: The test passes if the returned value is contained in it.
    - A function: The test passes if it returns `True` when called with the value the tested function returned.

    Args:
        input: A tuple containing the input values. If the input is a single value that isn't a tuple,
            it can also be passed directly.
        output: The expected output the tested function should return
        name: The name of this test that will be displayed in the VPL output. Defaults to the name of the function and
            passed parameters.
    Returns:
        A wrapper around the tested function that creates the custom test.
    Example:
        ```
        @custom_test(input=(1,), output=1)
        @custom_test(1, 1)
        @custom_test((1, 2, 3), 6, "my custom test")
        @custom_test(5, [4, 5, 6])
        @custom_test(5, lambda val: val % 5 == 0 and val // 5 == 1)
        def add(*args: int) -> int:
            return sum(args)
        ```
    """

    def inner(func: Callable[P, T]) -> Callable[P, T]:
        nonlocal input
        if not isinstance(input, tuple):
            input = (input,)
        CustomTest(input=input, output=output, name=name, func=cast(Any, func), _from_decorator=True)
        return func

    return inner


def run_custom_tests(*, catch_exceptions: bool = True) -> None:
    """Utility function to run all custom tests.

    This function makes it easy to use the same tests locally and in the VPL. It will produce essentially the same
    output on your local machine as you would normally see in the VPL. There is no advantage to additionally run it in
    the VPL manually.

    The easiest way of using it is including a block like this at the end of your assignment file:
    ```
    if __name__ == "__main__":
        run_custom_tests()
    ```
    and then launch that file with something like `python path/to/assignment.py` in your terminal.

    If you are using an IDE with a debugger it probably is easier to use its functionality rather than relying on just
    reading the formatted exception output. To make it easier for the debugger to recognize them, you can turn off the
    `catch_exceptions` argument. This will let you use things like breakpoints on raised exceptions and interactive
    stack traces more easily.

    Args:
        catch_exceptions: Whether to catch exceptions and add them to the output or ignore them.
    """
    comments = ["Custom Tests:"]
    for key, group in groupby(CustomTest._tests, key=lambda t: (t.func, t._from_decorator)):
        for test in reversed(tuple(group)) if key[1] else group:
            try:
                test_name = test.name or f"{test.func.__name__}({', '.join(str(v) for v in test.input)})"
            except BaseException as e:
                if not catch_exceptions:
                    raise
                err_message = format_exception(e)
                comments.append(f"Error during formatting custom test name:\n    {err_message}")
                continue
            try:
                func_return = test.func(*test.input)
            except BaseException as e:
                if not catch_exceptions:
                    raise
                comments.append(f"{test_name}: error; {format_exception(e)}")
                continue

            try:
                type_check(func_return, test.return_type())
            except (TypeCheckError, ValueError) as e:
                comments.append(f"Function {test.func.__name__} did not return values of the correct type:\n{e}")

            if callable(test.output):
                try:
                    result = test.output(func_return)
                except BaseException as e:
                    if not catch_exceptions:
                        raise
                    err_message = format_exception(e)
                    comments.append(f"{test_name}: error; output test function raised an exception:\n    {err_message}")
                    continue
            elif (
                isinstance(test.output, Container)
                and not isinstance(test.output, type(func_return))
                and not isinstance(func_return, type(test.output))
            ):
                result = func_return in test.output
            else:
                result = func_return == test.output

            try:
                message = "passed" if result else f"failed; function returned {func_return}"
            except BaseException as e:
                if not catch_exceptions:
                    raise
                message = f"error; unexpected error during result formatting:\n    {format_exception(e)}"
            comments.append(f"{test_name}: {message}")
        comments.append("")
    comments.pop()
    print("\n".join(comments))


@dataclass
class UnsupportedTypeForm(ValueError):
    """Raised when an attempt is made to type check a type form that is not implemented."""

    type_form: object

    def __str__(self) -> str:
        return f"Type form {self.type_form} is not currently supported by the runtime type checker."


@dataclass
class UndefinedTypeVar(ValueError):
    """Indicates that a `TypeVar` was given as a type to check against, but was not bound to a concrete type."""

    type_var: TypeVar

    def __str__(self) -> str:
        return f"TypeVar {self.type_var} is not bound to a concrete type."


@dataclass
class TypeCheckError(PyMaLoError):
    """Indicates that a value is not of a particular type."""

    value: object

    @property
    def _val(self) -> str:
        res = repr(self.value)
        return f"'{res[:17]}...'" if len(res) > 20 else res

    def _details(self) -> Iterable[str]: ...

    def __str__(self) -> str:
        return f"object {self._val} " + "\n".join(self._details())


class NotNone(TypeCheckError):
    def _details(self) -> Iterable[str]:
        return ["is not `None`"]


class NotNever(TypeCheckError):
    def _details(self) -> Iterable[str]:
        return ["exists and thus is not an instance of `Never`"]


@dataclass
class NotInstance(TypeCheckError):
    type: type[Any]

    def _details(self) -> Iterable[str]:
        return [f"is not an instance of '{self.type.__name__}'"]


@dataclass
class NotLiteral(TypeCheckError):
    literals: tuple[object, ...]

    def _details(self) -> Iterable[str]:
        literals = ", ".join(f"'{lit!r}'" for lit in self.literals)
        return [f"is not any of these literal values: {literals}"]


@dataclass
class NotCallable(TypeCheckError):
    def _details(self) -> Iterable[str]:
        return ["is not a callable"]


@dataclass
class NotInUnion(TypeCheckError):
    type_forms: Iterable[Any]
    errors: Iterable[TypeCheckError]

    def _details(self) -> Iterable[str]:
        yield f"is not an element of any members of the union {reduce(operator.or_, self.type_forms)}:"
        for arg, err in zip(self.type_forms, self.errors, strict=True):
            yield f"  {arg.__name__ if isinstance(arg, type) else arg}:"
            for line in err._details():
                yield f"    {line}"


@dataclass
class IncorrectIterable(TypeCheckError):
    index: int | None
    type_form: Any
    err: TypeCheckError

    def _details(self) -> Iterable[str]:
        inner = iter(self.err._details())
        index_message = f" (at index {self.index})" if self.index is not None else ""
        yield f"is not a {self.type_form}:"
        yield f"  element {self.err._val}{index_message} {next(inner)}"
        for line in inner:
            yield f"  {line}"


@dataclass
class IncorrectDict(TypeCheckError):
    key: object
    occurrence: Literal["key", "value"]
    type_form: Any
    err: TypeCheckError

    def _details(self) -> Iterable[str]:
        position = "key" if self.occurrence == "key" else "item at key"
        inner = iter(self.err._details())
        yield f"is not a {self.type_form}, error with {position} {self.key!r}:"
        if self.occurrence == "value":
            yield f"  object {self.err._val} {next(inner)}"
        for line in inner:
            yield f"  {line}"


@dataclass
class IncorrectAttribute(TypeCheckError):
    outer_type: object
    errors: dict[str, TypeCheckError | AttributeError]

    def _details(self) -> Iterable[str]:
        yield f"is not a well-formed {self.outer_type}, the following attributes are incorrect:"
        for name, err in self.errors.items():
            if isinstance(err, AttributeError):
                yield f"{name}: Attribute is missing"
            else:
                inner = iter(err._details())
                yield f"{name}: {err._val} {next(inner)}"
                for line in inner:
                    yield f"    {line}"


@dataclass
class IncorrectTupleLength(TypeCheckError):
    length: int

    def _details(self) -> Iterable[str]:
        assert isinstance(self.value, Sized)
        yield f"has {len(self.value)} elements instead of the required {self.length}"


def type_check(value: object, type_form: Any, *, recheck: bool = False) -> Any:
    """Asserts that a value is of a specific type.

    Does not perform any kind of parsing/coercion, the return value is solely intended to help type checkers via
    `var = type_check(var, ...)` calls.

    Args:
        value: The object to be checked.
        type_form: A type, union of types, or similar type form that the value should be.
        recheck: Whether to type check attributes of dataclasses that have already been type checked.
    """

    _type_check(value, type_form, {}, recheck=recheck)
    return value


TypeMap = dict[TypeVar, Any]


def _get_type_var_default(var: TypeVar) -> object:
    """Gets the un-stringized version of the type var default annotation."""
    if isinstance(var.__default__, str):
        module = sys.modules[var.__module__]
        return eval(var.__default__, module.__dict__)
    else:
        return var.__default__


def _bind_type_vars(origin: type, args: tuple[Any, ...], bound_vars: TypeMap) -> TypeMap:
    """Updates the set of type var bindings using the bindings from the current generic alias.

    Args:
        value: The object to type check.
        origin: The generic type that is the origin of the alias.
        args: The concrete type arguments for the alias.
        bound_vars: The already bound type vars.
    """

    if not hasattr(origin, "__parameters__"):
        return bound_vars
    params = cast(tuple[TypeVar, ...], origin.__parameters__)
    if not args and params:
        args = tuple(_get_type_var_default(var) for var in params if var.has_default())
    try:
        return {var: bound_vars.get(arg, arg) for var, arg in zip(params, args, strict=True)}
    except ValueError:
        raise UnsupportedTypeForm(origin[*args]) from None  # pyright: ignore[reportIndexIssue]


@lru_cache
def _get_field_annotations(cls: type) -> dict[str, object]:
    """Returns a dict containung un-stringized field annotations for a dataclass."""
    class_globals = sys.modules.get(cls.__module__).__dict__
    class_locals = dict(vars(cls))
    return {
        field.name: field.type if not isinstance(field.type, str) else eval(field.type, class_globals, class_locals)
        for field in fields(cls)
    }


def _type_check(value: object, type_form: object, type_args: TypeMap, *, recheck: bool) -> None:
    """Internal API for type checking."""
    if isinstance(type_form, TypeVar):
        try:
            type_form = type_args[type_form]
        except KeyError:
            raise UndefinedTypeVar(type_form) from None
    origin = get_origin(type_form) or type_form
    args: tuple[object, ...] = get_args(type_form)

    if origin is NoneType:
        if value is not None:
            raise NotNone(value)
        else:
            return value
    elif origin in (Never, NoReturn):
        raise NotNever(value)
    elif origin in (object, Any):
        return
    elif origin is LiteralString:
        return _type_check(value, str, type_args, recheck=recheck)
    elif origin is Literal:
        if any(type(literal_value) is type(value) and literal_value == value for literal_value in args):
            return
        else:
            raise NotLiteral(value, args)
    elif origin is Callable:
        if callable(value):
            return
        else:
            raise NotCallable(value)
    elif origin in (UnionType, Union):  # pyright: ignore[reportDeprecated]
        errors = list[TypeCheckError]()
        for element in args:
            try:
                _type_check(value, element, type_args, recheck=recheck)
            except TypeCheckError as e:
                errors.append(e)
            else:
                return
        raise NotInUnion(value, args, errors)
    elif isinstance(origin, InitVar):
        return _type_check(value, origin.type, type_args, recheck=recheck)
    elif origin in (NotRequired, ReadOnly, ClassVar, Final, Annotated):
        if not args:
            return
        else:
            return _type_check(value, args[0], type_args, recheck=recheck)
    elif isinstance(origin, type):
        if not isinstance(value, origin):
            raise NotInstance(value, origin)
    else:
        raise UnsupportedTypeForm(type_form)

    # origin is a type and value is an instance of it
    # we now want to (possibly) type check the internal structure of `value`
    if is_dataclass(value):
        if not recheck and getattr(value, "__type_checked__", False):
            return
        value_origin: type = type(value)
        if not (set(getattr(value_origin, "__parameters__", ())) <= set(getattr(origin, "__parameters__", ()))):
            raise UnsupportedTypeForm(value_origin)
        type_args = _bind_type_vars(origin, args, type_args)
        attr_errors: dict[str, AttributeError | TypeCheckError] = {}
        for name, annotation in _get_field_annotations(value_origin).items():
            try:
                _type_check(getattr(value, name), annotation, type_args, recheck=recheck)
            except (AttributeError, TypeCheckError) as e:
                attr_errors[name] = e
        if attr_errors:
            raise IncorrectAttribute(value, type_form, attr_errors)
        if value_origin.__dataclass_params__.frozen:
            object.__setattr__(value, "__type_checked__", True)
        return
    elif not args:
        return
    elif origin is dict:
        value = cast(dict[object, object], value)
        if len(args) != 2:
            raise UnsupportedTypeForm(type_form)
        key_type, value_type = args
        for key, val in value.items():
            try:
                _type_check(key, key_type, type_args, recheck=recheck)
            except TypeCheckError as e:
                raise IncorrectDict(value, key, "key", type_form, e) from e
            try:
                _type_check(val, value_type, type_args, recheck=recheck)
            except TypeCheckError as e:
                raise IncorrectDict(value, key, "value", type_form, e) from e
    elif origin in (list, tuple, set, frozenset, Iterable):
        value = cast(Iterable[object], value)
        if origin is tuple and (len(args) != 2 or args[1] is not ...):
            assert isinstance(value, tuple)
            inner_types = args
            if len(value) != len(args):
                raise IncorrectTupleLength(value, len(args))
        else:
            inner_types = repeat(args[0])

        counter = count() if length_hint(value, -1) >= 0 else range(100)
        for i, element, inner_type in zip(counter, value, inner_types, strict=False):
            try:
                _type_check(element, inner_type, type_args, recheck=recheck)
            except TypeCheckError as e:
                raise IncorrectIterable(value, i if issubclass(origin, Sequence) else None, type_form, e) from e
    else:
        raise UnsupportedTypeForm(type_form)
