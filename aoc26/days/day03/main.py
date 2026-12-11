
import os
from pathlib import Path
import numpy as np
import numpy.typing as npt



def read_input(filepath: Path) -> list[str]:
    with open(filepath, "r") as f:
        filerawcontent = f.readlines()
    return filerawcontent

def preprocess_input(data_raw:list[str]) -> npt.NDArray[np.int64]:
    data_matrix = np.zeros([len(data_raw), len(data_raw[0].strip())],
                           dtype=np.int64)
    for i,line in enumerate(data_raw):
        for j,char in enumerate(line.strip()):
            if char == '#':
                data_matrix[i,j] = 1
    return data_matrix


def get_squares_from_ul_corner(i:int, 
                               j:int, 
                               hash_pos_list_r:list[int],
                               data:npt.NDArray[np.int64]) -> int:
    corner_counts = 0

    for idx in hash_pos_list_r:

        d = idx - j

        if i + d < data.shape[0] \
            and j + d < data.shape[1] \
                and data[i + d, j] == 1 \
                    and data[ i + d, j + d] == 1:
            corner_counts += 1
    return corner_counts


def solve_part1(data:npt.NDArray[np.int64])-> int|None:
    square_count = 0
    for line in range(data.shape[0]):
        hash_pos_list = ((np.where(data[line,] == 1))[0]).tolist()
        if len(hash_pos_list) > 1:
            for ul_corner_idx, hash_pos in enumerate(hash_pos_list):
                square_count += get_squares_from_ul_corner(data=data, 
                                           i=line,
                                           j=int(hash_pos),
                                           hash_pos_list_r=hash_pos_list[
                                               ul_corner_idx+1:])
    return square_count


import numpy as np
import numpy.typing as npt


def solve_part2(data: npt.NDArray[np.int64]) -> int:
    square_count: int = 0
    for (i, j), val in np.ndenumerate(data):
        if val == 1:
            square_count += get_tilted_squares(data, i, j)
    return square_count


def get_tilted_squares(data: npt.NDArray[np.int64], i: int, j: int) -> int:
    squares: int = 0
    for (ii, jj), val in np.ndenumerate(data[i:, j:]):
        if val == 1 and jj > 0:
            # topleft -> topright (ii, jj)
            top_left_top_right= complex(ii, jj)
            downwards = -1j * top_left_top_right
            deltarighe = int(downwards.real)
            deltacolonne = int(downwards.imag)
            # bottomleft
            bottom_left = i + deltarighe, j + deltacolonne
            # Bottom right
            bottom_right = i + ii + deltarighe, j + jj + deltacolonne

            if (np.array([bottom_left, bottom_right])>= 0).all() and \
                (np.array([bottom_left, bottom_right]) < data.shape).all():
                if data[bottom_left] == 1 and data[bottom_right] == 1:
                        # print(f"square at {i,j} {i+ii,j+jj} {bottom_left},\
                        #      {bottom_right}")
                        squares += 1
    return squares


def main()-> int:
    f = Path(__file__).parent / "input.txt"
    data_raw = read_input(filepath=f)
    data = preprocess_input(data_raw=data_raw)
    print("part 1") 
    print(solve_part1(data))

    print(data)

    print("part 2")
    print(solve_part2(data))
    return -1

if __name__ == "__main__":
    main()