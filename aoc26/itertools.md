## 1. Built-in Functional Foundations

Python provides several core primitives for first-class function handling:

```python
# map: apply function across iterables
nums = [1, 2, 3, 4]
squares = list(map(lambda x: x**2, nums))  # [1, 4, 9, 16]

# filter: select elements satisfying predicate
evens = list(filter(lambda x: x % 2 == 0, nums))  # [2, 4]

# zip: pair elements from multiple iterables
labels = ["a", "b", "c"]
pairs = list(zip(labels, nums))  # [('a', 1), ('b', 2), ('c', 3)]

# any / all: short-circuiting logical reduction
has_even = any(x % 2 == 0 for x in nums)  # True
all_positive = all(x > 0 for x in nums)   # True

```

---

## 2. The `functools` Standard Library

### Function Transformation & Currying

* **`partial`**: Fix a subset of arguments and keyword arguments to create a new callable with a smaller signature.
```python
from functools import partial

def power(base: int, exponent: int) -> int:
    return base ** exponent

square = partial(power, exponent=2)
cube = partial(power, exponent=3)

square(5)  # 25
cube(2)    # 8

```


* **`partialmethod`**: Identical to `partial`, but designed to bind correctly when used as a method descriptor inside classes.
```python
from functools import partialmethod

class Cell:
    def __init__(self):
        self._alive = False

    def set_state(self, state: bool):
        self._alive = state

    set_alive = partialmethod(set_state, True)
    set_dead = partialmethod(set_state, False)

```



---

### Reductions & Aggregations

* **`reduce`**: Successively apply a binary function across a sequence, reducing it to a single value.
```python
from functools import reduce
import operator

numbers = [1, 2, 3, 4, 5]

# Sum via operator
total = reduce(operator.add, numbers, 0)  # 15

# Product
product = reduce(operator.mul, numbers, 1)  # 120

# Flatten a list of lists
matrix = [[1, 2], [3, 4], [5]]
flat = reduce(operator.iconcat, matrix, [])  # [1, 2, 3, 4, 5]

```



---

### Caching & Memoization

* **`cache`**: Unbounded simple memoization wrapper (available Python 3.9+).
```python
from functools import cache

@cache
def fib(n: int) -> int:
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

```


* **`lru_cache`**: Least-Recently-Used cache with bounded memory and performance statistics.
```python
from functools import lru_cache

@lru_cache(maxsize=128, typed=False)
def fetch_data(query_id: int):
    # Expensive network or compute step
    return query_id * 42

# Cache controls:
fetch_data.cache_info()  # CacheInfo(hits=..., misses=..., maxsize=128, currsize=...)
fetch_data.cache_clear() # Reset cache

```



---

### Polymorphism & Composition

* **`singledispatch`**: Transform a function into a generic single-dispatch function based on the type of the first argument.
```python
from functools import singledispatch

@singledispatch
def serialize(val):
    raise NotImplementedError(f"Cannot serialize type: {type(val)}")

@serialize.register(int)
def _(val: int) -> str:
    return f"INT:{val}"

@serialize.register(list)
def _(val: list) -> str:
    return "[" + ", ".join(map(serialize, val)) + "]"

serialize(10)       # "INT:10"
serialize([1, 2])   # "[INT:1, INT:2]"

```


* **`singledispatchmethod`**: Same single-dispatch behavior applied to class methods (dispatches on the first non-`self`/non-`cls` parameter).
* **`wraps`**: Preserves function metadata (`__name__`, `__doc__`, annotations) when constructing custom decorators.
```python
from functools import wraps

def log_call(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        result = fn(*args, **kwargs)
        return result
    return wrapper

```


* **`total_ordering`**: Generates all comparison rich methods (`__le__`, `__gt__`, `__ge__`) from `__eq__` and any one of (`__lt__`, `__le__`, `__gt__`, `__ge__`).
```python
from functools import total_ordering

@total_ordering
class PriorityItem:
    def __init__(self, priority: int):
        self.priority = priority

    def __eq__(self, other):
        return self.priority == other.priority

    def __lt__(self, other):
        return self.priority < other.priority

```



---

## 3. High-Performance Combinators: `itertools`

The `itertools` module provides memory-efficient, lazy evaluation pipelines.

```python
import itertools

# Infinite streams
counter = itertools.count(start=10, step=2)  # 10, 12, 14, ...
cycler = itertools.cycle(["A", "B"])         # A, B, A, B, ...
repeater = itertools.repeat(42, times=3)     # 42, 42, 42

# Accumulation (running reductions)
running_sum = list(itertools.accumulate([1, 2, 3, 4]))  # [1, 3, 6, 10]

# Flattening / chaining iterables
merged = list(itertools.chain([1, 2], [3, 4], [5]))    # [1, 2, 3, 4, 5]

# Filtering streams
take_while = list(itertools.takewhile(lambda x: x < 5, [1, 3, 5, 2]))  # [1, 3]
drop_while = list(itertools.dropwhile(lambda x: x < 5, [1, 3, 5, 2]))  # [5, 2]

# Grouping (input must be sorted by key)
data = [("fruit", "apple"), ("fruit", "banana"), ("veg", "carrot")]
grouped = {k: [item[1] for item in g] for k, g in itertools.groupby(data, key=lambda x: x[0])}
# {'fruit': ['apple', 'banana'], 'veg': ['carrot']}

# Combinatorics
combos = list(itertools.combinations([1, 2, 3], 2))      # [(1, 2), (1, 3), (2, 3)]
perms = list(itertools.permutations([1, 2, 3], 2))        # [(1, 2), (1, 3), (2, 1), ...]
prod = list(itertools.product(["x", "y"], [1, 2]))       # [('x', 1), ('x', 2), ('y', 1), ('y', 2)]

```

---

## 4. First-Class Standard Operators: `operator`

Replaces lambda definitions with fast C-level callables.

```python
import operator
from functools import reduce

# Arithmetic & Logic
operator.add(10, 5)   # 15  (lambda a, b: a + b)
operator.mul(4, 2)    # 8   (lambda a, b: a * b)
operator.not_(True)   # False

# Item, attribute, and method extractors
get_second = operator.itemgetter(1)
get_second([10, 20, 30])  # 20

# Multi-field sorting
records = [{"name": "Bob", "age": 25}, {"name": "Alice", "age": 30}]
records.sort(key=operator.itemgetter("age"))

# Attribute access
class User:
    def __init__(self, uid): self.uid = uid

users = [User(3), User(1), User(2)]
get_uid = operator.attrgetter("uid")
sorted_users = sorted(users, key=get_uid)

# Method execution
text_items = ["hello", "world"]
upper_all = list(map(operator.methodcaller("upper"), text_items))  # ['HELLO', 'WORLD']

```

---

## 5. Functional Idioms & Patterns

### Function Pipeline Composition

Python does not provide a native pipe operator, but functional pipelines can be constructed cleanly using `reduce`:

```python
from functools import reduce
from typing import Callable, Any

def pipe(*functions: Callable[[Any], Any]) -> Callable[[Any], Any]:
    return lambda initial: reduce(lambda acc, fn: fn(acc), functions, initial)

# Pipeline usage:
strip_whitespace = str.strip
to_lowercase = str.lower
remove_punctuation = lambda s: s.replace("!", "").replace(".", "")

clean_text = pipe(
    strip_whitespace,
    to_lowercase,
    remove_punctuation
)

clean_text("  HELLO, WORLD!  ")  # "hello, world"

```

### Pure Immutability via Structural Types

```python
from dataclasses import dataclass
from typing import NamedTuple

# Immutable record with types
class Point(NamedTuple):
    x: float
    y: float

# Frozen dataclass preventing in-place mutations
@dataclass(frozen=True)
class AppConfig:
    host: str
    port: int

```


from dataclasses import dataclass
from typing import Callable, Generic, TypeVar, Union

T = TypeVar("T")
E = TypeVar("E")
U = TypeVar("U")

@dataclass(frozen=True)
class Ok(Generic[T]):
    value: T

    def is_ok(self) -> bool:
        return True

    def is_err(self) -> bool:
        return False

    def map(self, fn: Callable[[T], U]) -> "Result[U, E]":
        return Ok(fn(self.value))

    def flat_map(self, fn: Callable[[T], "Result[U, E]"]) -> "Result[U, E]":
        return fn(self.value)


@dataclass(frozen=True)
class Err(Generic[E]):
    error: E

    def is_ok(self) -> bool:
        return False

    def is_err(self) -> bool:
        return True

    def map(self, fn: Callable[[T], U]) -> "Result[U, E]":
        return self  # Short-circuit on error

    def flat_map(self, fn: Callable[[T], "Result[U, E]"]) -> "Result[U, E]":
        return self  # Short-circuit on error


Result = Union[Ok[T], Err[E]]


## 1. Monadic Error Handling (`Result` / `Either`)

Python's standard error model relies on side-effect exceptions (`try`/`except`), which break linear data flow. A functional `Result` type treats success and failure as explicit return values.

### Minimal `Result` Implementation

```python
from dataclasses import dataclass
from typing import Callable, Generic, TypeVar, Union

T = TypeVar("T")
E = TypeVar("E")
U = TypeVar("U")

@dataclass(frozen=True)
class Ok(Generic[T]):
    value: T

    def is_ok(self) -> bool:
        return True

    def is_err(self) -> bool:
        return False

    def map(self, fn: Callable[[T], U]) -> "Result[U, E]":
        return Ok(fn(self.value))

    def flat_map(self, fn: Callable[[T], "Result[U, E]"]) -> "Result[U, E]":
        return fn(self.value)


@dataclass(frozen=True)
class Err(Generic[E]):
    error: E

    def is_ok(self) -> bool:
        return False

    def is_err(self) -> bool:
        return True

    def map(self, fn: Callable[[T], U]) -> "Result[U, E]":
        return self  # Short-circuit on error

    def flat_map(self, fn: Callable[[T], "Result[U, E]"]) -> "Result[U, E]":
        return self  # Short-circuit on error


Result = Union[Ok[T], Err[E]]

```

### Pipeline Usage Without Exceptions

```python
import json

def parse_json(raw: str) -> Result[dict, str]:
    try:
        return Ok(json.loads(raw))
    except json.JSONDecodeError as exc:
        return Err(f"JSON decode failure: {exc}")

def extract_user_id(payload: dict) -> Result[int, str]:
    if "user_id" in payload:
        return Ok(int(payload["user_id"]))
    return Err("Missing 'user_id' field")

def fetch_permissions(user_id: int) -> Result[list[str], str]:
    db = {101: ["read", "write"], 102: ["read"]}
    if user_id in db:
        return Ok(db[user_id])
    return Err(f"User {user_id} not found")

# Chaining operations using flat_map (monadic bind):
valid_payload = '{"user_id": 101}'
invalid_payload = '{"invalid_key": 0}'

result = (
    parse_json(valid_payload)
    .flat_map(extract_user_id)
    .flat_map(fetch_permissions)
)
# Ok(value=['read', 'write'])

failed_result = (
    parse_json(invalid_payload)
    .flat_map(extract_user_id)
    .flat_map(fetch_permissions)
)
# Err(error="Missing 'user_id' field")

```

---

## 2. Trampolining (Tail-Call Optimization Emulation)

CPython does not optimize tail calls; deep recursion causes `RecursionError` at stack limit (~1000 frames). A trampoline replaces call stack frames with an iterative loop by having the recursive function return a suspended computation (thunk) instead of directly calling itself.

### The Bounce Wrapper & Decorator

```python
from typing import Callable, Any

class Thunk:
    """Encapsulates a deferred call."""
    __slots__ = ("fn", "args", "kwargs")

    def __init__(self, fn: Callable, *args: Any, **kwargs: Any):
        self.fn = fn
        self.args = args
        self.kwargs = kwargs

    def call(self):
        return self.fn(*self.args, **self.kwargs)


def trampoline(fn: Callable) -> Callable:
    """Executes a chain of thunks iteratively in constant stack space."""
    def wrapper(*args, **kwargs):
        result = fn(*args, **kwargs)
        while isinstance(result, Thunk):
            result = result.call()
        return result
    return wrapper

```

### Stack-Safe Deep Recursion Example

```python
# Standard recursion fails on n = 2000:
# def sum_range(n, acc=0):
#     return acc if n == 0 else sum_range(n - 1, acc + n)

@trampoline
def sum_range_trampolined(n: int, acc: int = 0):
    if n == 0:
        return acc
    # Return a Thunk instead of invoking the next frame directly
    return Thunk(sum_range_trampolined, n - 1, acc + n)

# 100,000 recursive steps run without RecursionError
result = sum_range_trampolined(100_000)
# 5000050000

```

---

## 3. Structural Pattern Matching on Functional Types

Python 3.10+ `match`/`case` natively decomposes custom dataclass containers and tuples.

```python
def handle_response(res: Result[list[str], str]) -> str:
    match res:
        case Ok(value=permissions) if "write" in permissions:
            return f"Access granted. Privileges: {', '.join(permissions)}"
        case Ok(value=permissions):
            return "Read-only access granted."
        case Err(error=msg):
            return f"Authentication failed: {msg}"

print(handle_response(result))
# Access granted. Privileges: read, write

```

---

## 4. Currying via Decorators

Unlike `functools.partial`, which requires explicit invocation, an auto-currying decorator inspects arity and returns new partially applied functions until all arguments are satisfied.

```python
import inspect

def curry(fn: Callable) -> Callable:
    total_args = len(inspect.signature(fn).parameters)

    def curried(*args, **kwargs):
        if len(args) + len(kwargs) >= total_args:
            return fn(*args, **kwargs)
        return lambda *more_args, **more_kwargs: curried(
            *(args + more_args), **{**kwargs, **more_kwargs}
        )
    return curried

@curry
def calculate_tax(rate: float, discount: float, amount: float) -> float:
    return (amount - discount) * (1.0 + rate)

# Usage styles:
vat_calculator = calculate_tax(0.20)         # Fixed rate
standard_purchase = vat_calculator(0.0)      # Fixed discount = 0
final_price = standard_purchase(100.0)       # 120.0

# Direct chaining:
total = calculate_tax(0.20)(5.0)(105.0)      # 120.0

```