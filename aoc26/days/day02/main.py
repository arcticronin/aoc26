import functools
import os
import pathlib
import pandas as pd

class Grid:
    def __init__(self, seq:str):
        self.number_grid = { letter:i for i,letter in enumerate(seq)}
        self.l = len(seq)

    def goto(self, f:str, i:str) -> int:
        m = (self.number_grid[f] - self.number_grid[i] + self.l)%self.l
        if m == 0:
            return self.l
        else:
            return m

class Robot:
    def __init__(self, grid_shape:str):
        self.steps = 0
        self.grid:Grid =  Grid(grid_shape)
        self.pos = 'r'
    def walk_inst(self, instr:str)-> int:
        for i in instr:
            self.steps += self.grid.goto(i, self.pos)
            self.pos = i
        return self.steps

   

def read_instructions(filepath: pathlib.Path) -> str:
    with open(filepath, "r") as f:
        instrs = f.read()
    return instrs

def main() -> int: 
    f = pathlib.Path(__file__).parent / "input2.txt"
    instructions = read_instructions(filepath=f)

    grid_shape_string = "roygbv"

    r = Robot(grid_shape= grid_shape_string)
    r.walk_inst(instr=instructions)
    print(r.steps)

    ## p2 
    element_left = pd.DataFrame([i for i in instructions]).value_counts().to_dict()
    print(element_left)

    current_element = "r"
    grid = Grid(grid_shape_string)
    total_steps = 0

    while(len(list(element_left.items())) > 0):
        max_dist = -1
        next_el = ""

        for el in list(element_left.keys()):
            x = grid.goto(str(el[0]), current_element)
            
            if x > max_dist:
                max_dist = x
                next_el = el[0]

        print(element_left, max_dist, next_el)
        val = element_left.pop(tuple(next_el)) - 1
        total_steps += (max_dist + (val * grid.l))
        print("steps taken", total_steps)
        current_element = next_el
    print(total_steps)
    return 0



if __name__ == "__main__":
    main()