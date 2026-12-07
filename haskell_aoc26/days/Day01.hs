module Main where

import System.Environment (getArgs)
import System.Exit (die)

main :: IO ()
main = do
    args <- getArgs
    path <- case args of
        [] -> pure "inputs/day01test.txt"
        [file] -> pure file
        _ -> die "Usage: cabal run day01 -- [input-file]"
    input <- readFile path
    -- Start here: input is the complete, unparsed file as a String.
    putStr input
    

parse_input :: [[Char]] -> [Int]


count_and_purge :: (Int, Int, [Int]) -> (Int, [Int])
count_and_purge (item, count, []) = (count, [])
count_and_purge (item, count, (x:xs)) =
    if x == item
        then
        count_and_purge(item, count + 1, xs)
        else 
        count_and_purge(item, count, xs)


