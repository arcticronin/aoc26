## 1. Syntax, Signatures & Functions

```haskell
-- Module definition (must match filename)
module DataPipeline (processRecords, User(..)) where

-- Explicit type signatures are mandatory for idiomatic code
add :: Int -> Int -> Int
add x y = x + y

-- Automatic currying & partial application
addFive :: Int -> Int
addFive = add 5

-- Anonymous functions (lambdas)
doubleList :: [Int] -> [Int]
doubleList = map (\x -> x * 2)

-- Function composition (.) and application ($)
-- (.) :: (b -> c) -> (a -> b) -> (a -> c)
-- ($) :: (a -> b) -> a -> b  -- replaces parentheses
process :: String -> Int
process = length . filter (/= ' ')

-- Guard syntax and `where` bindings
classify :: Int -> String
classify n
  | n < threshold = "Low"
  | n == threshold = "Exact"
  | otherwise      = "High"
  where
    threshold = 100

```

---

## 2. Types, ADTs & Pattern Matching

Haskell models domains via Sum and Product types. Avoid raw strings and integers where domain types apply (no "stringly typed" code).

```haskell
-- Record syntax (Product type)
data User = User
  { userId    :: !Int       -- Strict field (evaluates to WHNF, prevents memory leaks)
  , userName  :: !String
  , userEmail :: !(Maybe String)
  } deriving stock (Eq, Show)

-- Sum type (Variants / Enums)
data Status
  = Pending
  | Approved !User
  | Rejected !String
  deriving stock (Eq, Show)

-- Newtype: zero-cost abstraction for type safety
newtype AccountId = AccountId { unAccountId :: Int }
  deriving newtype (Eq, Ord, Show)

-- Structural pattern matching
describeStatus :: Status -> String
describeStatus status = case status of
  Pending              -> "Awaiting review"
  Approved (User _ name _) -> "Approved by: " ++ name
  Rejected reason      -> "Declined: " ++ reason

-- Record updates create a new copy (immutable)
renameUser :: String -> User -> User
renameUser newName u = u { userName = newName }

```

---

## 3. The Core Typeclass Hierarchy

Idiomatic Haskell leverages standard categorical abstractions rather than ad-hoc interfaces.

```
       Foldable     Traversable
           \           /
             Functor
                |
           Applicative
                |
              Monad

```

### Functor: Map over a structure

$$\text{fmap} :: (a \to b) \to f\,a \to f\,b$$

```haskell
-- Operator: (<$>)
fmap (+1) (Just 10)      -- Just 11
(+1) <$> [1, 2, 3]       -- [2, 3, 4]
(*2) <$> Right 21        -- Right 42

```

### Applicative: Combine independent contexts

$$(<*>) :: f\,(a \to b) \to f\,a \to f\,b$$

```haskell
-- Apply multi-argument functions across contexts without nesting
pure (+) <*> Just 3 <*> Just 4   -- Just 7
(+) <$> Just 3 <*> Just 4        -- Idiomatic: Just 7

-- Sequence actions, ignoring left or right:
-- (*>) :: f a -> f b -> f b
-- (<*) :: f a -> f b -> f a
putStr "Name: " *> getLine

```

### Monad: Sequence dependent computations

$$(\gg=) :: m\,a \to (a \to m\,b) \to m\,b$$

```haskell
-- 'do' notation desugars to (>>=)
parseAndDivide :: String -> String -> Maybe Double
parseAndDivide s1 s2 = do
  n1 <- readMaybe s1
  n2 <- readMaybe s2
  if n2 == 0
    then Nothing
    else Just (n1 / n2)

```

### Foldable & Traversable

```haskell
-- Foldable: reduce a container
sumOfJust :: Maybe Int -> Int
sumOfJust = foldr (+) 0

-- Traversable: map an action returning an effect, then invert effect and container
-- traverse :: (Applicative f, Traversable t) => (a -> f b) -> t a -> f (t b)
validatePositive :: Int -> Maybe Int
validatePositive x = if x > 0 then Just x else Nothing

allValid :: Maybe [Int]
allValid = traverse validatePositive [1, 2, 3]  -- Just [1, 2, 3]

anyInvalid :: Maybe [Int]
anyInvalid = traverse validatePositive [1, -2, 3] -- Nothing

```

---

## 4. Error Handling: `Maybe` vs `Either`

Idiomatic Haskell uses explicit types instead of runtime exceptions for domain failures.

| Type | When to use |
| --- | --- |
| `Maybe a` | Operation might reasonably produce nothing (lookup misses, optional values). |
| `Either e a` | Operation failed and caller requires the reason/context of the failure. |

```haskell
import Text.Read (readMaybe)

data DomainError = NegativeValue | ParseFailure String deriving (Eq, Show)

safeSqrt :: Double -> Either DomainError Double
safeSqrt x
  | x < 0     = Left NegativeValue
  | otherwise = Right (sqrt x)

```

---

## 5. Working with IO (Purity Isolation)

Keep the core domain 100% pure. Confine `IO` to application edges (controllers, CLI endpoints, network boundaries).

```haskell
-- Pure logic: zero IO dependencies
processContent :: String -> [String]
processContent = filter (not . null) . lines

-- Impure shell: performs I/O, feeds data to pure core
main :: IO ()
main = do
  raw <- readFile "input.txt"
  let processed = processContent raw
  traverse_ putStrLn processed

```

---

## 6. Laziness, Strictness & Common Traps

* **Space leaks from accumulator thunks**: Avoid standard `foldl`. Always use `foldl'` from `Data.List`.
```haskell
import Data.List (foldl')

-- BAD: builds a massive chain of unevaluated thunks (1 + (2 + (3 + ...)))
-- badSum = foldl (+) 0 [1..1000000]

-- GOOD: strictly evaluates accumulator to WHNF at each step
goodSum :: [Int] -> Int
goodSum = foldl' (+) 0

```


* **String performance**: The Prelude `String` type is a linked list of characters (`[Char]`). For production code:
* Use `Data.Text` (UTF-8 packed text).
* Use `Data.ByteString` (raw binary / ASCII streams).


* **Common Modern GHC Pragmas**:
Place these at the top of production files:
```haskell
{-# LANGUAGE OverloadedStrings #-}  -- Allows string literals as Text or ByteString
{-# LANGUAGE DerivingStrategies #-} -- Enables 'deriving stock', 'deriving newtype'
{-# LANGUAGE StrictData #-}         -- Makes record fields strict by default

```
# Comprehensive Idiomatic Haskell Cheat Sheet

```haskell
-- Recommended standard file header
{-# LANGUAGE BangPatterns               #-}
{-# LANGUAGE DataKinds                  #-}
{-# LANGUAGE DeriveGeneric              #-}
{-# LANGUAGE DerivingStrategies         #-}
{-# LANGUAGE FlexibleContexts           #-}
{-# LANGUAGE GeneralizedNewtypeDeriving #-}
{-# LANGUAGE LambdaCase                 #-}
{-# LANGUAGE OverloadedStrings          #-}
{-# LANGUAGE ScopedTypeVariables        #-}
{-# LANGUAGE StrictData                 #-}
{-# LANGUAGE TypeApplications           #-}

module CoreCheatsheet where

import Control.Applicative (Alternative(..))
import Control.Concurrent.STM
import Control.DeepSeq (NFData, force)
import Control.Exception (Exception, bracket, try)
import Control.Monad (forM, guard, unless, void, when)
import Control.Monad.Except (ExceptT, MonadError, runExceptT, throwError)
import Control.Monad.IO.Class (MonadIO, liftIO)
import Control.Monad.Reader (MonadReader, ReaderT, asks, runReaderT)
import Data.Bifunctor (Bifunctor(..))
import Data.ByteString (ByteString)
import Data.Function ((&), on)
import Data.List (foldl', sortBy)
import Data.Map.Strict (Map)
import qualified Data.Map.Strict as Map
import Data.Maybe (fromMaybe, listToMaybe)
import Data.Set (Set)
import qualified Data.Set as Set
import Data.Text (Text)
import qualified Data.Text as T
import qualified Data.Text.IO as TIO
import GHC.Generics (Generic)
import Text.Read (readMaybe)

```

---

## 1. Syntax, Signatures & Control Flow

```haskell
-- Explicit type signatures are standard
compute :: Int -> Int -> Int
compute x y = (x + y) * 2

-- Currying & Partial Application
addTen :: Int -> Int
addTen = compute 5

-- Pipelines: composition (.) vs application ($) vs forward pipe (&)
-- (.) :: (b -> c) -> (a -> b) -> (a -> c)
-- ($) :: (a -> b) -> a -> b
-- (&) :: a -> (a -> b) -> b
format :: String -> String
format = ("Result: " ++) . show . (* 2) . (+ 1) . read

formatPipe :: String -> String
formatPipe str = str & read & (+ 1) & (* 2) & show & ("Result: " ++)

-- Pattern matching, Guards, and `where` vs `let`
classifyGrade :: Int -> Text
classifyGrade score
  | score >= passMark = "Passed: " <> desc
  | otherwise         = "Failed: " <> desc
  where
    passMark = 60
    desc = if score > 90 then "Distinction" else "Standard"

-- LambdaCase shorthand (requires {-# LANGUAGE LambdaCase #-})
parseStatus :: Int -> Text
parseStatus = \case
  200 -> "OK"
  404 -> "Not Found"
  500 -> "Internal Error"
  _   -> "Unknown"

-- Tuple section (requires {-# LANGUAGE TupleSections #-})
pairWithTen :: a -> (Int, a)
pairWithTen = (10, )

```

---

## 2. Algebraic Data Types & Deriving Strategies

```haskell
-- 1. Newtypes: Zero runtime cost, unique compile-time identities
newtype UserId = UserId { unUserId :: Int }
  deriving stock (Eq, Ord, Show)
  deriving newtype (Num, NFData)

-- 2. Sum Types (Enums & Tagged Unions)
data Role = Admin | Member | Guest
  deriving stock (Eq, Ord, Show, Enum, Bounded, Generic)
  deriving anyclass (NFData)

-- 3. Product Types (Records)
-- Use '!' strict fields unless lazy semantics are explicitly required
data Profile = Profile
  { profileId    :: !UserId
  , profileBio   :: !Text
  , profileRoles :: !(Set Role)
  } deriving stock (Eq, Show, Generic)
    deriving anyclass (NFData)

-- Pattern matching with RecordWildCards or field extractors
hasAdmin :: Profile -> Bool
hasAdmin Profile{profileRoles = roles} = Set.member Admin roles

-- Pure functional updates (creates a new structure)
updateBio :: Text -> Profile -> Profile
updateBio newBio p = p { profileBio = newBio }

```

---

## 3. The Functional Hierarchy

$$\text{Foldable / Traversable} \rightarrow \text{Functor} \rightarrow \text{Applicative} \rightarrow \text{Monad}$$

```haskell
-- FUNCTOR: Transform contents inside a context
-- (<$>) :: Functor f => (a -> b) -> f a -> f b
-- (<$)  :: Functor f => a -> f b -> f a  (replace value)
f1 = (+ 1) <$> Just 10           -- Just 11
f2 = "constant" <$ [1, 2, 3]      -- ["constant","constant","constant"]

-- APPLICATIVE: Combine independent operations
-- (<*>) :: Applicative f => f (a -> b) -> f a -> f b
-- (*>)  :: Applicative f => f a -> f b -> f b  (discard left)
-- (<*)  :: Applicative f => f a -> f b -> f a  (discard right)
a1 = (+) <$> Just 3 <*> Just 4   -- Just 7
a2 = (,,) <$> Just 1 <*> Just 'a' <*> Just True -- Just (1, 'a', True)

-- MONAD: Sequence dependent operations
-- (>>=) :: Monad m => m a -> (a -> m b) -> m b
-- (>=>) :: Monad m => (a -> m b) -> (b -> m c) -> (a -> m c) (Kleisli fish)
lookupUser :: Int -> Maybe Profile
lookupUser = undefined

fetchRoles :: Profile -> Maybe (Set Role)
fetchRoles = Just . profileRoles

userRoleChain :: Int -> Maybe (Set Role)
userRoleChain = lookupUser >=> fetchRoles

-- ALTERNATIVE / MONADPLUS: Fallback and choice
-- (<|>) :: Alternative f => f a -> f a -> f a
altConfig :: Maybe Text
altConfig = Nothing <|> Just "fallback.yaml" <|> Just "default.yaml" -- Just "fallback.yaml"

-- TRAVERSABLE & FOLDABLE
-- traverse :: (Traversable t, Applicative f) => (a -> f b) -> t a -> f (t b)
-- sequenceA :: (Traversable t, Applicative f) => t (f a) -> f (t a)
parseSafe :: Text -> Maybe Int
parseSafe = readMaybe . T.unpack

allParsed :: Maybe [Int]
allParsed = traverse parseSafe ["1", "2", "3"]   -- Just [1, 2, 3]

anyFailed :: Maybe [Int]
anyFailed = traverse parseSafe ["1", "nan", "3"] -- Nothing

-- SEMIGROUP & MONOID
-- (<>)   :: Semigroup a => a -> a -> a
-- mempty :: Monoid a => a
mergedMap :: Map Text Int
mergedMap = Map.unionWith (<>) (Map.singleton "a" 1) (Map.singleton "a" 2) -- {"a": 3}

```

---

## 4. Production Monad Transformer Architecture (`ReaderT` Pattern)

```haskell
-- Core Environment: DB connection, environment variables, config
data AppEnv = AppEnv
  { envDbConn :: !Text
  , envApiKey :: !Text
  }

-- Domain Errors: explicit sum type for business failures
data DomainError
  = NotFound Text
  | Unauthorized
  | DatabaseError Text
  deriving stock (Eq, Show)

-- Concrete Application Monad Stack
newtype AppM a = AppM
  { unAppM :: ReaderT AppEnv (ExceptT DomainError IO) a
  } deriving newtype
    ( Functor
    , Applicative
    , Monad
    , MonadReader AppEnv
    , MonadError DomainError
    , MonadIO
    )

-- Pure Runner: unwrap layers into IO
runAppM :: AppEnv -> AppM a -> IO (Either DomainError a)
runAppM env action = runExceptT (runReaderT (unAppM action) env)

-- Business Logic: seamless state reading, early error returns, and IO lifting
executeWorkflow :: UserId -> AppM Text
executeWorkflow (UserId uid) = do
  conn <- asks envDbConn
  liftIO $ putStrLn ("Running query against: " <> T.unpack conn)
  
  when (uid < 0) $
    throwError (NotFound "Invalid User ID")
    
  pure "Workflow Succeeded"

```

---

## 5. Memory Management, Laziness & Concurrency

### Weak Head Normal Form (WHNF) vs. Normal Form (NF)

* **WHNF**: Evaluated only until the outermost constructor or lambda (`Just <thunk>`, `(:) <thunk> <thunk>`).
* **NF**: Fully evaluated down to every subcomponent, zero remaining thunks.

```haskell
-- 1. Space-safe reductions (always use foldl', never foldl)
sumStrict :: [Int] -> Int
sumStrict = foldl' (+) 0

-- 2. BangPatterns: force arguments to WHNF upon call
sumStrictTail :: Int -> [Int] -> Int
sumStrictTail !acc []     = acc
sumStrictTail !acc (x:xs) = sumStrictTail (acc + x) xs

-- 3. Deepseq: eliminate nested thunks completely
strictCompute :: NFData a => a -> a
strictCompute val = force val

```

### Software Transactional Memory (STM)

```haskell
-- Atomically transfer balance between two accounts without locks
transfer :: TVar Int -> TVar Int -> Int -> STM ()
transfer fromAcc toAcc amount = do
  fromVal <- readTVar fromAcc
  if fromVal < amount
    then retry -- Suspends thread until fromAcc changes
    else do
      writeTVar fromAcc (fromVal - amount)
      modifyTVar' toAcc (+ amount) -- modifyTVar' is strict in accumulator

executeTransfer :: IO ()
executeTransfer = do
  src <- newTVarIO 1000
  dst <- newTVarIO 200
  atomically $ transfer src dst 150

```

---

## 6. Real-World Type Mappings & Replacements

| Task | ❌ Avoid (Legacy / Flawed) | Use (Production Idiom) | Module |
| --- | --- | --- | --- |
| **Unicode Text** | `String` (`[Char]`, 32-byte nodes) | `Text` (UTF-8 binary payload) | `Data.Text` |
| **Binary Streams** | `String`, `[Word8]` | `ByteString` (Packed array) | `Data.ByteString` |
| **Linear Search** | `lookup` on `[(k, v)]` ($O(n)$) | `Map k v` ($O(\log n)$ balanced tree) | `Data.Map.Strict` |
| **Unique Sets** | `nub` on `[a]` ($O(n^2)$) | `Set a` ($O(\log n)$) | `Data.Set` |
| **Random Access** | `(!!)` on `[a]` ($O(n)$) | `Vector a` ($O(1)$) | `Data.Vector` |
| **Exceptions** | Throwing pure errors (`error`) | `Either Error a` or `ExceptT` | `Control.Monad.Except` |
| **Resource Safety** | Manual `open` ... `close` | `bracket` (deterministic teardown) | `Control.Exception` |

---

## 7. Essential Idiomatic Combinators

```haskell
-- 1. Monadic Conditionals
-- when   :: Applicative f => Bool -> f () -> f ()
-- unless :: Applicative f => Bool -> f () -> f ()
logDebug :: Bool -> Text -> IO ()
logDebug isVerbose msg = when isVerbose (TIO.putStrLn msg)

-- 2. Discarding output
-- void :: Functor f => f a -> f ()
cleanupTask :: IO ()
cleanupTask = void (TIO.readFile "temp.lock")

-- 3. Looping: forM is traverse with arguments reversed
processItems :: [Int] -> IO [Text]
processItems items = forM items $ \item -> do
  let !val = item * 2
  pure ("Item: " <> T.pack (show val))

-- 4. Resource cleanup with bracket
-- bracket :: IO a -> (a -> IO b) -> (a -> IO c) -> IO c
safeFileRead :: FilePath -> IO Text
safeFileRead path =
  bracket
    (putStrLn "Acquiring lock" >> pure path)
    (\_ -> putStrLn "Releasing lock")
    (\p -> TIO.readFile p)

```
