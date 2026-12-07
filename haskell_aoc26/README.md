# Advent of Code in Haskell

You need GHC (the compiler, including GHCi) and Cabal (the build tool).
Both are already installed on this machine. uv and Cargo are not needed.
For another machine, install them through [GHCup](https://www.haskell.org/ghcup/).

## Start solving

Run all commands from this project directory.

1. Paste your puzzle input into `inputs/day01.txt`, or the example into
   `inputs/day01-example.txt`. Both files start empty.
2. Edit `days/Day01.hs`. The `input` variable contains the entire file as a
   `String`. The starter just echoes it; write your own parsing and solutions.
3. Run:

   ```sh
   cabal run day01
   # Or choose a different input file:
   cabal run day01 -- inputs/day01-example.txt
   ```

The only dependency is `base`, which comes with GHC.
Personal inputs and build output are ignored by Git.

## Work interactively

```sh
cabal repl day01
```

At the GHCi prompt:

```haskell
input <- readFile "inputs/day01-example.txt"
:type input
-- Try your parsing functions on input here.
:reload
main
:quit
```

Use `:reload` after saving edits. `main` reads `inputs/day01.txt` by default.
To run it with another file inside GHCi:

```haskell
:set args inputs/day01-example.txt
main
```

You can also load the starter directly with `ghci days/Day01.hs`.
Prefer `cabal repl day01` if you add dependencies later.

## Add another day

Copy `days/Day01.hs` to `days/Day02.hs`, change its default input path to
`inputs/day02.txt`, and create that input file. Copy the `executable day01`
block in `aoc2026.cabal`, changing the executable name to `day02` and
`main-is` to `Day02.hs`.

Then use `cabal run day02` or `cabal repl day02`. Each day's file can keep
`module Main where` because each executable is built separately.
