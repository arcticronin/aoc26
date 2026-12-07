import pathlib
import functools
import operator

def p1() -> int:
    f = pathlib.Path(__file__).parent / "input.txt"
    data = read_input(filepath=f)
    dic1 = count_unique(data).items()
    dic_sort_val = sorted(dic1, key=lambda x : x[1])[::-1]
    result = functools.reduce(operator.mul, [ k for k , _ in dic_sort_val[:3]])
    print(result)
    result = functools.reduce(operator.mul, [ k for k , _ in dic_sort_val[-3:]])
    print(result)
    return result


def read_input(filepath: pathlib.Path) -> list[int]:
    with open(filepath, "r") as f:
        filerawcontent = f.read()
    data = [int(i) for i in filerawcontent.split()]
    return data

def count_and_drop( key: int, data:list[int]) -> tuple[int, list[int]]:
    updated_data = [i for i in data if i!= key]
    return ((len(data) - len(updated_data)), updated_data )


def count_unique(data: list[int]) -> dict[int, int]:
    counts = {}
    remaining_data = data
    while(len(remaining_data) > 0):
        key = remaining_data[0]
        value, remaining_data = count_and_drop(key, remaining_data)
        counts[key] = value
    return counts



if __name__ == "__main__":
    p1()