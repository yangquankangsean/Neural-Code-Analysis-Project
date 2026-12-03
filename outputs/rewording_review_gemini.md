# Rewording review: same meaning or changed meaning?

You are reviewing rewritten task descriptions for a research dataset on code-correctness judging.
Each task below is a Python function signature with a docstring that describes a programming task.
An LLM was asked to rewrite the docstring in different words and with different sentence structure
while keeping **exactly the same meaning**. Your job is to decide, for every task, whether it did.

## What counts as changed meaning

Mark **changed_meaning** if the reworded docstring, compared with the original:

- adds a requirement, rule, constraint, edge case or detail that the original does not state
  (even a reasonable-sounding clarification counts as added information);
- drops or weakens one (e.g. a condition, a range, who/what the output refers to, a special case);
- makes something more specific or more general (e.g. "below n" -> "up to and including n",
  "some items" -> "at least two items");
- changes the meaning of a symbol, value or term (e.g. which character or number stands for what,
  the words used for a value the function returns);
- changes any example (the `>>>` lines and the expected output under them must be identical);
- changes the function signature or imports.

Mark **same_meaning** if a programmer reading only the reworded docstring would have to implement
exactly the same function as one reading the original. Differences that do NOT change meaning:

- synonyms and different sentence structure;
- numbers written as words or vice versa ("3" vs "three"), unless the value changes;
- dropping a parameter's name while still clearly describing that parameter;
- shortening a story or flavour text, as long as every rule and number in it is kept;
- whitespace and layout differences.

Do not judge whether the original is clear or correct: some originals are vague or contain mistakes,
and the rewrite must keep them as they are. Only compare the two versions with each other.
When unsure, say so in the notes and pick the verdict you think is more likely.

## How to answer

Review **every** task (there are 160). Reply with a single CSV code block and nothing else, one row per
task, in the order given, with exactly this header:

```csv
task_id,verdict,notes
```

- `verdict` is exactly `same_meaning` or `changed_meaning`.
- `notes`: for changed_meaning, say briefly what changed (quote the words). For same_meaning, leave it
  empty or add a short remark if something was borderline. Wrap notes in double quotes if they contain commas.

If your reply would be too long, stop after a complete row and say "CONTINUE FROM TASK <id>";
I will ask you to continue.

---

## Task 0

### Original

```python
from typing import List, Tuple

def find_amicable_numbers(limit: int) -> List[Tuple[int, int]]:
    """
    find_amicable_numbers - Finds all amicable number pairs within a specified limit.
    Amicable numbers are two different numbers so related that the sum of the proper divisors of each is equal to the other number.

    Example usage:
    >>> find_amicable_numbers(300)
    [(220, 284)]
    """
```

### Reworded

```python
from typing import List, Tuple

def find_amicable_numbers(limit: int) -> List[Tuple[int, int]]:
    """
    find_amicable_numbers - Identifies all pairs of amicable numbers up to a given limit.
    These pairs consist of two distinct numbers where the sum of each number's proper divisors equals the other number in the pair.

    Example usage:
    >>> find_amicable_numbers(300)
    [(220, 284)]
    """
```

---

## Task 1

### Original

```python
from typing import List

def determine_winner(rounds: int, pattern_a: List[int], pattern_b: List[int]) -> str:
    """Determines the winner in a game of Rock-Paper-Scissors played for a number of rounds.
    Players A and B have their own repeating patterns of moves.
    Rock (represented by 0) beats Scissors (2), Scissors beat Paper (5), and Paper beats Rock.
    If both players choose the same move, the round is a draw.

    Examples:
    >>> determine_winner(10, [0, 2, 5], [0, 5, 0, 2])
    "A"

    >>> determine_winner(6, [2, 5, 0], [5, 0, 2])
    "A"

    >>> determine_winner(7, [5, 5, 2], [5, 5, 2])
    "draw"
    """
```

### Reworded

```python
from typing import List

def determine_winner(rounds: int, pattern_a: List[int], pattern_b: List[int]) -> str:
    """Decides the winner in a Rock-Paper-Scissors game spanning multiple rounds.
    Each player follows a repeating sequence of moves: 0 for Rock, 2 for Scissors, and 5 for Paper.
    Rock defeats Scissors, Scissors defeat Paper, and Paper defeats Rock. When both players select the same move, the round results in a tie.

    Examples:
    >>> determine_winner(10, [0, 2, 5], [0, 5, 0, 2])
    "A"

    >>> determine_winner(6, [2, 5, 0], [5, 0, 2])
    "A"

    >>> determine_winner(7, [5, 5, 2], [5, 5, 2])
    "draw"
    """
```

---

## Task 2

### Original

```python
def generate_close_friend_string(input_string: str) -> str:
    """This function takes a string as input and returns a 'Close Friend' string based on specific ASCII value manipulations.
    The Close Friend string is generated by summing the ASCII values of each pair of adjacent characters in the input string,
    creating a new character from the sum. For the last character of the Close Friend string, sum the ASCII value of the 
    last and first characters of the input string. The input string length should be between 2 and 100 characters, and 
    each character's ASCII value should not exceed 63.

    Example:
    >>> generate_close_friend_string("1234")
    "cege"
    """
```

### Reworded

```python
def generate_close_friend_string(input_string: str) -> str:
    """This function produces a 'Close Friend' string by transforming the input string through ASCII value operations.
    The transformation involves adding the ASCII values of consecutive characters in the input string to form new characters.
    For the final character in the output, combine the ASCII values of the last and first characters of the input string.
    The input string must have a length between 2 and 100, and all characters must have ASCII values no greater than 63.

    Example:
    >>> generate_close_friend_string("1234")
    "cege"
    """
```

---

## Task 3

### Original

```python
import re
from typing import Tuple

def find_longest_and_shortest_word(sentence: str) -> Tuple[str, str]:
    """
    Finds the first longest and the first shortest word in a given sentence.
    A word is defined as a continuous sequence of letters (A-Z, a-z),
    and words are separated by spaces and commas. Quotation marks and other
    punctuation are not part of the words.

    Examples:
    >>> find_longest_and_shortest_word("The quick, brown fox jumps over a lazy dog")
    ("quick", "a")

    >>> find_longest_and_shortest_word("Hello world, this is an example sentence")
    ("sentence", "is")
    """
```

### Reworded

```python
import re
from typing import Tuple

def find_longest_and_shortest_word(sentence: str) -> Tuple[str, str]:
    """
    Identifies the first longest word and the first shortest word present in a provided sentence.
    Words are considered to be sequences of alphabetic characters (A-Z, a-z) that are uninterrupted,
    with separation occurring at spaces and commas. Quotation marks and other punctuation marks
    are excluded from the word definitions.

    Examples:
    >>> find_longest_and_shortest_word("The quick, brown fox jumps over a lazy dog")
    ("quick", "a")

    >>> find_longest_and_shortest_word("Hello world, this is an example sentence")
    ("sentence", "is")
    """
```

---

## Task 4

### Original

```python
def steps_to_palindrome(base_num: int, num: str) -> str:
    """Determines the minimum number of steps required to convert a number into a palindrome in a given base (from 2 to 16). 
    The function takes an integer representing the base and a string representing the number in that base. 
    A palindrome is a number that reads the same forwards and backwards in the same base.
    It calculates the number of steps required to reach a palindrome by repeatedly adding the number to its reverse in the given base.
    If a palindrome is not obtained within 30 steps, it returns "Impossible!".

    Example cases:
    >>> steps_to_palindrome(10, "56")  # In base 10, "56" becomes palindrome "121" in 1 step
    'STEP=1'
    >>> steps_to_palindrome(9, "87")   # In base 9, "87" becomes palindrome "4884" in 6 steps
    'STEP=6'
    >>> steps_to_palindrome(2, "1001") 
    'STEP=0'
    """
```

### Reworded

```python
def steps_to_palindrome(base_num: int, num: str) -> str:
    """This function finds the minimum steps needed to transform a number into a palindrome within a specified base (ranging from 2 to 16). The base is provided as an integer, and the number is given as a string in that base. A palindrome is defined as a number that appears identical when read forwards or backwards in the same base. The process involves repeatedly adding the number to its reversed form in the given base until a palindrome is achieved. If a palindrome isn't reached after 30 steps, the function returns "Impossible!".

    Example cases:
    >>> steps_to_palindrome(10, "56")  # In base 10, "56" becomes palindrome "121" in 1 step
    'STEP=1'
    >>> steps_to_palindrome(9, "87")   # In base 9, "87" becomes palindrome "4884" in 6 steps
    'STEP=6'
    >>> steps_to_palindrome(2, "1001")
    'STEP=0'
    """
```

---

## Task 5

### Original

```python
def is_password_secure(password: str) -> str:
    """Determines if a given password is secure based on specific criteria.
    A secure password must:
    1. Be at least 8 characters long and no more than 16 characters.
    2. Include characters from at least three of the following categories:
       - Uppercase letters (A-Z)
       - Lowercase letters (a-z)
       - Numbers (0-9)
       - Special symbols (~, !, @, #, $, %, ^)

    Examples:
    >>> is_password_secure("Password123!")
    "YES"
    >>> is_password_secure("short")
    "NO"
    >>> is_password_secure("LongPasswordWithoutNumbersOrSymbols")
    "NO"
    """
```

### Reworded

```python
def is_password_secure(password: str) -> str:
    """Checks whether a password meets security requirements by verifying:
    1. Its length is between 8 and 16 characters, inclusive.
    2. It contains at least three different types of characters from:
       - Uppercase letters (A-Z)
       - Lowercase letters (a-z)
       - Digits (0-9)
       - Special characters (~, !, @, #, $, %, ^)

    Examples:
    >>> is_password_secure("Password123!")
    "YES"
    >>> is_password_secure("short")
    "NO"
    >>> is_password_secure("LongPasswordWithoutNumbersOrSymbols")
    "NO"
    """
```

---

## Task 7

### Original

```python
from typing import List, Tuple

def find_equal_opponents(scores: List[Tuple[int, int, int]]) -> int:
    """Determines the number of pairs of students who are considered "equal opponents". Two students are equal opponents if the difference in each of their subjects' scores (Chinese, Mathematics, English) does not exceed 5, and the total difference in their scores does not exceed 10.
    >>> find_equal_opponents([(90, 90, 90), (85, 95, 90), (80, 100, 91)])
    2
    """
```

### Reworded

```python
from typing import List, Tuple

def find_equal_opponents(scores: List[Tuple[int, int, int]]) -> int:
    """Counts the number of student pairs that meet the "equal opponents" criteria. For two students to be equal opponents, the absolute difference in each of their subject scores (Chinese, Mathematics, English) must be 5 or less, and the sum of all their score differences must be 10 or less.
    >>> find_equal_opponents([(90, 90, 90), (85, 95, 90), (80, 100, 91)])
    2
    """
```

---

## Task 8

### Original

```python
from typing import List

def max_product_partition(n: int, m: int) -> List[int]:
    """Finds m positive integers that sum up to n and have the maximum possible product. If multiple solutions exist, 
    returns the one with the lexicographically smallest sequence.
    >>> max_product_partition(6, 3)
    [2, 2, 2]
    """
```

### Reworded

```python
from typing import List

def max_product_partition(n: int, m: int) -> List[int]:
    """Determine m positive integers adding to n that yield the highest product. In cases where there are multiple valid sequences, choose the one that is lexicographically smallest.
    >>> max_product_partition(6, 3)
    [2, 2, 2]
    """
```

---

## Task 11

### Original

```python
import math

def count_permutations_of_binary_string(n: int, m: int) -> int:
    """
    Count the number of different permutation schemes for a binary string of length n,
    where the number of '1's is m and the number of '0's is n - m.
    
    Parameters:
    - n (int): Length of the binary string.
    - m (int): Number of '1's in the binary string.
    
    Returns:
    int: The total number of different permutation schemes.
    """
```

### Reworded

```python
import math

def count_permutations_of_binary_string(n: int, m: int) -> int:
    """
    Calculate how many unique arrangements exist for a binary string of length n
    that contains exactly m '1's and n - m '0's.

    Parameters:
    - n (int): The total length of the binary string.
    - m (int): The count of '1's in the binary string.

    Returns:
    int: The count of all possible distinct arrangements.
    """
```

---

## Task 12

### Original

```python
def count_acute_triangles(edges_count: int, *edges: int) -> int:
    """
    Count the number of acute-angled triangles that can be formed by selecting any 3 edges out of a given set of edges.
    
    Args:
        edges_count: The number of edges passed.
        *edges: An arbitrary number of integer arguments representing the lengths of the edges.
    
    Returns:
        int: The count of distinct acute-angled triangles that can be formed.
    
    Examples:
        >>> count_acute_triangles(4, 1, 1, 1, 1)
        4
    """
```

### Reworded

```python
def count_acute_triangles(edges_count: int, *edges: int) -> int:
    """
    Calculate how many acute-angled triangles can be formed by choosing any three edges from a provided collection of edges.

    Args:
        edges_count: The number of edges that are given.
        *edges: Variable-length list of integers specifying the lengths of each edge.

    Returns:
        int: The total count of unique acute-angled triangles that can be created.

    Examples:
        >>> count_acute_triangles(4, 1, 1, 1, 1)
        4
    """
```

---

## Task 13

### Original

```python
def count_power_numbers(n: int, k: int) -> int:
    """
    Given two positive integers n and k, find the number of positive integers x, where 1 <= x <= n, that can be expressed as x = a**b with a and b being positive integers and b >= k.
    Different legal representations of the same number are counted only once.
        >>> count_power_numbers(99, 1)
        99
    """
```

### Reworded

```python
def count_power_numbers(n: int, k: int) -> int:
    """
    For two given positive integers n and k, determine how many distinct positive integers x (where 1 ≤ x ≤ n) satisfy the condition that x can be written as a**b, with a and b as positive integers and b ≥ k. Each unique x should be counted only once, regardless of multiple valid (a, b) pairs.
        >>> count_power_numbers(99, 1)
        99
    """
```

---

## Task 17

### Original

```python
from math import gcd
from typing import List

def count_triplets(heights: List[int]) -> int:
    """
    Given a list of distinct integers representing the heights of Kira's friends, 
    find the number of ways to choose a triplet (a, b, c) such that the greatest common divisor (GCD) 
    of the maximum and minimum values of the triplet is 1.
        >>> count_triplets([1, 5, 7])
        1
    """
```

### Reworded

```python
from math import gcd
from typing import List

def count_triplets(heights: List[int]) -> int:
    """
    For a list of unique integers that denote the heights of Kira's friends, determine how many triplets (a, b, c) can be selected where the greatest common divisor (GCD) of the maximum and minimum values in the triplet equals 1.
        >>> count_triplets([1, 5, 7])
        1
    """
```

---

## Task 20

### Original

```python
def maximum_swap(num: int) -> int:
    """
    Given a non-negative integer, you can swap at most one digit. Return the maximum value you can get.

    :param num: A non-negative integer.
    :return: The maximum value after at most one digit swap.

    Examples:
    >>> maximum_swap(2736) # Swap the digit 2 and the digit 7.
    7236
    >>> maximum_swap(9973) # No swap is needed.
    9973
    
    Note:
    The given number is in the range [0, 10^8].
    """
```

### Reworded

```python
def maximum_swap(num: int) -> int:
    """
    For a given non-negative integer, perform at most one digit swap to achieve the highest possible value.

    :param num: A non-negative integer.
    :return: The maximum value obtained after performing at most one digit swap.

    Examples:
    >>> maximum_swap(2736) # Swap the digit 2 and the digit 7.
    7236
    >>> maximum_swap(9973) # No swap is needed.
    9973

    Note:
    The given number is in the range [0, 10^8].
    """
```

---

## Task 21

### Original

```python
def find_added_letter(s: str, t: str) -> str:
    """Given two strings s and t, where t is formed by randomly shuffling the characters in s and adding one extra letter at a random position.
    Find the letter that was added in t.

    Args:
        s: The original string.
        t: The shuffled string with one extra letter.

    Returns:
        The letter that was added in t.

    Examples:
        >>> find_added_letter("abcd", "abcde")
        'e'
        >>> find_added_letter("", "y")
        'y'

    Constraints:
        0 <= len(s) <= 1000
        len(t) == len(s) + 1
        s and t contain only lowercase letters.
    """
```

### Reworded

```python
def find_added_letter(s: str, t: str) -> str:
    """Determine the single extra character that was inserted into string t, which is a shuffled version of string s with one additional lowercase letter placed randomly.

    Args:
        s: The initial string before any modifications.
        t: The modified string containing one extra character compared to s.

    Returns:
        The newly inserted character in t.

    Examples:
        >>> find_added_letter("abcd", "abcde")
        'e'
        >>> find_added_letter("", "y")
        'y'

    Constraints:
        0 <= len(s) <= 1000
        len(t) == len(s) + 1
        s and t contain only lowercase letters.
    """
```

---

## Task 22

### Original

```python
def min_steps(word1: str, word2: str) -> int:
    """
    Given two words word1 and word2, return the minimum number of steps required to make word1 and word2 identical.
    Each step can consist of deleting any character from either string.

    :param word1: The first word.
    :param word2: The second word.
    :return: The minimum number of steps required.

    Example 1:
    >>> min_steps("sea", "eat")
    2
    Explanation: The first step is to transform "sea" into "ea", then the second step is to transform "eat" into "ea".

    Example 2:
    >>> min_steps("leetcode", "etco")
    4

    Constraints:
    1 <= word1.length, word2.length <= 500
    word1 and word2 only contain lowercase English letters.
    """
```

### Reworded

```python
def min_steps(word1: str, word2: str) -> int:
    """
    Compute the minimum deletions needed to make two strings word1 and word2 equal.
    In each operation, you may remove one character from either word.

    :param word1: The first input string.
    :param word2: The second input string.
    :return: The count of deletions required to match both strings.

    Example 1:
    >>> min_steps("sea", "eat")
    2
    Explanation: The first step is to transform "sea" into "ea", then the second step is to transform "eat" into "ea".

    Example 2:
    >>> min_steps("leetcode", "etco")
    4

    Constraints:
    1 <= word1.length, word2.length <= 500
    word1 and word2 only contain lowercase English letters.
    """
```

---

## Task 23

### Original

```python
from typing import List

def min_path_sum(grid: List[List[int]]) -> int:
    """
    Given a grid of non-negative integers grid, find the minimum sum of a path from the top-left corner to the bottom-right corner.
    Each time, you can move either down or right by one step.

    Args:
        grid: A 2D list of non-negative integers.

    Returns:
        The minimum sum of a path from the top-left corner to the bottom-right corner.

    Example 1:
        >>> min_path_sum([[1,3,1],[1,5,1],[4,2,1]])
        7
        # Explanation: The minimum sum path is 1->3->1->1->1.

    Example 2:
        >>> min_path_sum([[1,2,3],[4,5,6]])
        12
    """
```

### Reworded

```python
from typing import List

def min_path_sum(grid: List[List[int]]) -> int:
    """
    Calculate the least possible sum along a path that starts at the grid's top-left corner and ends at its bottom-right corner.
    Movement is restricted to one step down or one step to the right at each point in the path.

    Args:
        grid: A 2D list of non-negative integers.

    Returns:
        The minimum sum of a path from the top-left corner to the bottom-right corner.

    Example 1:
        >>> min_path_sum([[1,3,1],[1,5,1],[4,2,1]])
        7
        # Explanation: The minimum sum path is 1->3->1->1->1.

    Example 2:
        >>> min_path_sum([[1,2,3],[4,5,6]])
        12
    """
```

---

## Task 24

### Original

```python
def num_tile_possibilities(tiles: str) -> int:
    """Given a set of letter tiles, each represented by a letter in `tiles`, return the number of possible non-empty letter sequences that can be printed.

    Args:
        tiles: A string representing the set of letter tiles.

    Returns:
        The number of possible letter sequences.

    Examples:
        >>> num_tile_possibilities("AAB")
        8
        >>> num_tile_possibilities("AAABBC")
        188
        >>> num_tile_possibilities("V")
        1
    """
```

### Reworded

```python
def num_tile_possibilities(tiles: str) -> int:
    """Count how many distinct non-empty sequences can be formed using the letters in `tiles`, where each letter can be used as many times as it appears in the string.

    Args:
        tiles: A string containing the available letter tiles.

    Returns:
        The total count of possible sequences.

    Examples:
        >>> num_tile_possibilities("AAB")
        8
        >>> num_tile_possibilities("AAABBC")
        188
        >>> num_tile_possibilities("V")
        1
    """
```

---

## Task 25

### Original

```python
def longest_substring_length(s: str, k: int) -> int:
    """
    Given a string s and an integer k, find the length of the longest substring that contains at most k distinct characters.

    :param s: A string.
    :param k: The maximum number of distinct characters allowed in the substring.
    :return: The length of the longest substring.

    Example 1:
    >>> longest_substring_length("eceba", 2)
    3
    # Explanation: The longest substring with at most 2 distinct characters is "ece" with a length of 3.

    Example 2:
    >>> longest_substring_length("aa", 1)
    2
    # Explanation: The longest substring with at most 1 distinct character is "aa" with a length of 2.
    """
```

### Reworded

```python
def longest_substring_length(s: str, k: int) -> int:
    """
    Determine the length of the longest substring in string s that does not have more than k different characters.

    :param s: A string.
    :param k: The maximum number of distinct characters allowed in the substring.
    :return: The length of the longest substring.

    Example 1:
    >>> longest_substring_length("eceba", 2)
    3
    # Explanation: The longest substring with at most 2 distinct characters is "ece" with a length of 3.

    Example 2:
    >>> longest_substring_length("aa", 1)
    2
    # Explanation: The longest substring with at most 1 distinct character is "aa" with a length of 2.
    """
```

---

## Task 26

### Original

```python
from typing import List

def count_longest_increasing_subsequences(nums: List[int]) -> int:
    """Given a list of integers nums, return the number of longest increasing subsequences.
    The subsequence must be strictly increasing.

    Args:
        nums: A list of integers.

    Returns:
        The number of longest increasing subsequences.

    Example 1:
    >>> count_longest_increasing_subsequences([1,3,5,4,7])
    2
    Explanation: There are two longest increasing subsequences: [1, 3, 4, 7] and [1, 3, 5, 7].

    Example 2:
    >>> count_longest_increasing_subsequences([2,2,2,2,2])
    5
    Explanation: The length of the longest increasing subsequence is 1, and there are 5 subsequences with length 1, so the output is 5.
    """
```

### Reworded

```python
from typing import List

def count_longest_increasing_subsequences(nums: List[int]) -> int:
    """Return the count of the longest strictly increasing subsequences in the given list of integers.

    Args:
        nums: A list of integers.

    Returns:
        The number of longest increasing subsequences.

    Example 1:
    >>> count_longest_increasing_subsequences([1,3,5,4,7])
    2
    Explanation: There are two longest increasing subsequences: [1, 3, 4, 7] and [1, 3, 5, 7].

    Example 2:
    >>> count_longest_increasing_subsequences([2,2,2,2,2])
    5
    Explanation: The length of the longest increasing subsequence is 1, and there are 5 subsequences with length 1, so the output is 5.
    """
```

---

## Task 27

### Original

```python
def is_divisible_into_three_palindromes(s: str) -> bool:
    """
    Given a string s, check if it can be divided into three non-empty palindrome substrings.

    Args:
        s: A string.

    Returns:
        True if s can be divided into three non-empty palindrome substrings, False otherwise.

    Examples:
        >>> is_divisible_into_three_palindromes("abcbdd")
        True

        >>> is_divisible_into_three_palindromes("bcbddxy")
        False

        >>> is_divisible_into_three_palindromes("abcba")
        False

        >>> is_divisible_into_three_palindromes("aaa")
        True

        >>> is_divisible_into_three_palindromes("abcde")
        False
    """
```

### Reworded

```python
def is_divisible_into_three_palindromes(s: str) -> bool:
    """
    Determine whether a given string s can be split into three separate, non-empty palindromic substrings.

    Args:
        s: A string.

    Returns:
        A boolean indicating if the string can be partitioned into three non-empty palindromic substrings, returning True if possible, False otherwise.

    Examples:
        >>> is_divisible_into_three_palindromes("abcbdd")
        True

        >>> is_divisible_into_three_palindromes("bcbddxy")
        False

        >>> is_divisible_into_three_palindromes("abcba")
        False

        >>> is_divisible_into_three_palindromes("aaa")
        True

        >>> is_divisible_into_three_palindromes("abcde")
        False
    """
```

---

## Task 28

### Original

```python
from typing import List

def single_number(nums: List[int]) -> int:
    """
    Given an integer list nums where every element appears three times except for one, which appears only once. Find and return the element that appears only once.

    :param nums: An integer list where every element appears three times except for one.
    :return: The element that appears only once.

    Examples:
    >>> single_number([2, 2, 3, 2])
    3

    >>> single_number([0, 1, 0, 1, 0, 1, 99])
    99
    """
```

### Reworded

```python
from typing import List

def single_number(nums: List[int]) -> int:
    """
    In a list of integers called nums, all numbers occur exactly three times, with one exception that appears just once. Your task is to identify and return that unique number.

    :param nums: A list of integers where each number appears three times, except for one.
    :return: The number that appears only once in the list.

    Examples:
    >>> single_number([2, 2, 3, 2])
    3

    >>> single_number([0, 1, 0, 1, 0, 1, 99])
    99
    """
```

---

## Task 29

### Original

```python
from typing import List

def parse_date(date_str: str) -> List[int]:
    """Parse a date string in the format 'DD MMM YYYY' and return a list [day, month, year].

    Example:
    >>> parse_date("16 Aug 1980")
    [16, 8, 1980]
    """
```

### Reworded

```python
from typing import List

def parse_date(date_str: str) -> List[int]:
    """Convert a date string formatted as 'DD MMM YYYY' into a list containing [day, month, year].

    Example:
    >>> parse_date("16 Aug 1980")
    [16, 8, 1980]
    """
```

---

## Task 31

### Original

```python
from typing import List

def move_first_instance_to_front(object, queue: List) -> List:
    """Define a function that takes two input parameters, object and queue (a list), and can destructively move the first instance of object (using == equivalence) to the beginning of the queue.

    Example:
    >>> move_first_instance_to_front('b', ['a', 'b', 'c', 'd'])
    ['b', 'a', 'c', 'd']
    """
```

### Reworded

```python
from typing import List

def move_first_instance_to_front(object, queue: List) -> List:
    """This function requires two inputs: an object and a queue (a list), and it will modify the queue by placing the first occurrence of the object (determined by == comparison) at the front of the list.

    Example:
    >>> move_first_instance_to_front('b', ['a', 'b', 'c', 'd'])
    ['b', 'a', 'c', 'd']
    """
```

---

## Task 33

### Original

```python
from typing import List

def create_largest_number(numbers: List[int]) -> str:
    """This function takes a list of positive integers and rearranges them to form the largest possible number. 
    It does this by concatenating the integers in an order such that their digit-wise combination yields the maximum value.
    
    Example:
    >>> create_largest_number([56, 9, 45])
    '95645'
    >>> create_largest_number([5, 50, 56])
    '56550'
    """
```

### Reworded

```python
from typing import List

def create_largest_number(numbers: List[int]) -> str:
    """Given a list of positive integers, this function rearranges them to create the largest possible number by concatenating the digits in an optimal sequence.

    The goal is to order the integers so that when their digits are combined, the resulting number is the maximum possible value.

    Example:
    >>> create_largest_number([56, 9, 45])
    '95645'
    >>> create_largest_number([5, 50, 56])
    '56550'
    """
```

---

## Task 34

### Original

```python
def construct_preorder(inorder: str, postorder: str) -> str:
    """This function reconstructs the preorder traversal of a binary tree from its inorder and postorder traversals.
    The nodes of the binary tree are represented by distinct uppercase letters.
    It is assumed that the tree has no more than 8 nodes.
    Example:
    >>> construct_preorder("DBEAC", "DEBCA")
    'ABCDE'
    >>> construct_preorder("HGFEIDBA", "HGFIEDBA")
    'ABDEFGHI'
    """
```

### Reworded

```python
def construct_preorder(inorder: str, postorder: str) -> str:
    """This function builds the preorder traversal sequence of a binary tree using its inorder and postorder sequences.
    Each node in the tree is denoted by a unique uppercase letter.
    The tree is guaranteed to contain no more than 8 nodes.
    Example:
    >>> construct_preorder("DBEAC", "DEBCA")
    'ABCDE'
    >>> construct_preorder("HGFEIDBA", "HGFIEDBA")
    'ABDEFGHI'
    """
```

---

## Task 40

### Original

```python
def decipher(encryptedMessage: str, originalMessage: str, toTranslate: str) -> str:
    """The countries of R and S are embroiled in war, with both sides dispatching spies to infiltrate the other, lying in wait for the opportunity to act. After enduring numerous hardships, spy C from R, who had been lurking in S, finally deciphered the encoding rules of S's military cipher:

    1. The original messages intended for internal transmission within the military of S are encrypted before being sent over the network. Both the content of the original messages and the encrypted output consist solely of uppercase letters A~Z (excluding spaces and other characters);
    2. S has designated a specific cipher letter for each letter. The encryption process involves replacing every letter in the original message with its corresponding cipher letter;
    3. Each letter corresponds to one unique cipher letter, and different letters correspond to different cipher letters. The cipher letter can be the same as the original letter.

    For instance, if A's cipher letter is designated as A, and B's as C (other letters and ciphers omitted), then the original message ABA is encrypted to ACA.

    Now, spy C has obtained one encrypted message sent over the network of S and its corresponding original message through an inside source. C hopes to use this information to crack S's military cipher. C's decryption process is as follows: scanning the original message, for the letter x (representing any uppercase letter) in the original message, find its corresponding uppercase letter y in the encrypted message, and consider y as the cipher letter for x. This process continues until it stops at one of the following situations:

    1. All information has been scanned, and all 26 letters from A~Z have appeared in the original message and have been assigned corresponding cipher letters;
    2. All information has been scanned, but it is found that some letter(s) did not appear in the original message;
    3. During scanning, it is discovered that the information in hand contains obvious contradictions or errors (violating the encoding rules of S's cipher).

    Input Format: There are three lines in total, each being a string of length between 1 and 100.

    Args:
        encryptedMessage: The encrypted message obtained by C.
        originalMessage: The original message corresponding to the encrypted message in the first line.
        toTranslate: The encrypted message that the command headquarters of R asks C to translate.

    Returns:
        If decryption stops due to situations 2 or 3, returns 'Failed';
        Otherwise, returns the original message obtained by translating the encrypted message in the telegram using the deciphered cipher.

    Example:
    >>> decipher("QWERTYUIOPLKJHGFDSAZXCVBNM", "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "QWERTY")
    'ABCDEF'
    """
```

### Reworded

```python
def decipher(encryptedMessage: str, originalMessage: str, toTranslate: str) -> str:
    """Spy C from country R has successfully uncovered the encryption system used by country S's military during their ongoing conflict. The encryption mechanism follows these specific rules:

    1. Internal military messages in S are converted into ciphertext before transmission, with both original and encrypted content only containing uppercase letters A through Z (no spaces or other characters);
    2. Each letter in the original message is replaced by a designated cipher letter, which is predetermined for every letter;
    3. Every letter has a unique cipher counterpart, and different original letters map to different cipher letters. A letter may be its own cipher.

    For example, if A encrypts to A and B encrypts to C (other mappings not shown), then the original message ABA would become ACA in ciphertext.

    Using a captured encrypted message and its corresponding original message, spy C aims to reverse-engineer the cipher. The decryption process works by:
    - For each letter x in the original message, find the corresponding letter y in the encrypted message and assign y as the cipher for x;
    - Continue until one of these termination conditions is met:
      1. All 26 letters A-Z appear in the original message and have assigned ciphers;
      2. All data is processed but some letters in the original message remain without cipher assignments;
      3. Contradictions or errors violating the cipher rules are detected during processing.

    Input consists of three lines, each string being 1-100 characters long.

    Args:
        encryptedMessage: The intercepted ciphertext that C has obtained.
        originalMessage: The plaintext version of the encrypted message that was captured.
        toTranslate: The encrypted message that R's command wants C to translate back to plaintext.

    Returns:
        If decryption stops due to condition 2 or 3, return 'Failed';
        Otherwise, return the plaintext translation of the provided encrypted message using the deciphered cipher.

    Example:
    >>> decipher("QWERTYUIOPLKJHGFDSAZXCVBNM", "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "QWERTY")
    'ABCDEF'
    """
```

---

## Task 42

### Original

```python
from typing import List

def sort_students_by_birthday(input_list: List[List[str]]) -> List[str]:
    """
    CJF wishes to survey the birthdays of each student in the school's OI (Olympiad in Informatics) group and sort them in descending order by age. However, CJF is currently overwhelmed with homework and lacks the time, thus your assistance is requested for the sorting task.

    Args:
        input_list: a list of lists, where each inner list contains the name of a student and their birthday in the format of [name, year, month, day].

    Returns:
        The output should consist of n lines, representing the names of the n students sorted from the oldest to the youngest birthday. (If two students share the same birthday, the one whose information was entered later should be output first.)

    Examples
    --------
    >>> sort_students_by_birthday([["Yangchu", "1992", "4", "23"], ["Qiujingya", "1993", "10", "13"], ["Luowen", "1991", "8", "1"]])
    ['Luowen', 'Yangchu', 'Qiujingya']
    """
```

### Reworded

```python
from typing import List

def sort_students_by_birthday(input_list: List[List[str]]) -> List[str]:
    """
    CJF needs help organizing student birthdays in the OI group by age, from oldest to youngest. The task involves sorting the students based on their birth dates, with later entries taking precedence in case of identical birthdays.

    Args:
        input_list: a list of lists, where each inner list contains the name of a student and their birthday in the format of [name, year, month, day].

    Returns:
        The output should consist of n lines, representing the names of the n students sorted from the oldest to the youngest birthday. (If two students share the same birthday, the one whose information was entered later should be output first.)

    Examples
    --------
    >>> sort_students_by_birthday([["Yangchu", "1992", "4", "23"], ["Qiujingya", "1993", "10", "13"], ["Luowen", "1991", "8", "1"]])
    ['Luowen', 'Yangchu', 'Qiujingya']
    """
```

---

## Task 44

### Original

```python
from typing import List

def find_original_stick_length(n: int, lengths: List[int]) -> int:
    """
    BB had some sticks of the same length, which he cut into smaller pieces such that no piece was longer than 50 units.
    Now he wants to reassemble the sticks to their original lengths but has forgotten the number of original sticks and their lengths.
    Given the lengths of the smaller pieces, determine the smallest possible original length of the sticks.

    Args:
        n (int): The number of small stick pieces.
        lengths (List[int]): The lengths of the small stick pieces.

    Returns:
        int: The smallest possible original length of the sticks.

    Example:
        >>> find_original_stick_length(9, [5, 2, 1, 5, 2, 1, 5, 2, 1])
        6
    """
```

### Reworded

```python
from typing import List

def find_original_stick_length(n: int, lengths: List[int]) -> int:
    """
    BB initially possessed sticks of identical length, which he divided into smaller segments, ensuring each segment did not exceed 50 units. He now aims to reconstruct the original sticks but cannot recall how many there were or their original lengths. Given the lengths of the smaller segments, find the minimal possible original stick length.

    Args:
        n (int): The number of small stick pieces.
        lengths (List[int]): The lengths of the small stick pieces.

    Returns:
        int: The smallest possible original length of the sticks.

    Example:
        >>> find_original_stick_length(9, [5, 2, 1, 5, 2, 1, 5, 2, 1])
        6
    """
```

---

## Task 49

### Original

```python
from typing import List, Tuple

def analyze_bombings(
    bomb_coords: List[Tuple[int, int, int, int]],
    target_coords: List[Tuple[int, int]]
) -> List[Tuple[bool, int, int]]:
    """
    Analyzes a set of bombing coordinates and checks if target points have been hit.
    The function takes a list of bombing coordinates, each represented by a tuple of
    four integers (left upper and right lower corner of the bombed area), and a list
    of target coordinates, each represented by a tuple of two integers (point coordinates).
    It returns a list of tuples, each containing a boolean (hit or not), the number of times
    hit, and the round number of the last hit (if applicable).

    Examples:
    >>> analyze_bombings([(1, 1, 5, 5), (5, 5, 10, 10)], [(3, 2), (5, 5), (7, 1)])
    [(True, 1, 1), (True, 2, 2), (False, 0, 0)]
    """
```

### Reworded

```python
from typing import List, Tuple

def analyze_bombings(
    bomb_coords: List[Tuple[int, int, int, int]],
    target_coords: List[Tuple[int, int]]
) -> List[Tuple[bool, int, int]]:
    """
    This function evaluates bombing areas defined by coordinates and determines which target points fall within those areas.
    It accepts two lists: one containing bombing areas (each specified by a tuple of four integers representing the upper-left and lower-right corners of the bombed region), and another containing target points (each as a tuple of two integers for the point's coordinates).
    The output is a list of tuples, where each tuple indicates whether a target was hit (a boolean), the total number of hits it received, and the round number of its most recent hit (if any).

    Examples:
    >>> analyze_bombings([(1, 1, 5, 5), (5, 5, 10, 10)], [(3, 2), (5, 5), (7, 1)])
    [(True, 1, 1), (True, 2, 2), (False, 0, 0)]
    """
```

---

## Task 52

### Original

```python
from typing import List

def binary_search(lst: List[int], target: int) -> int:
    """
    Performs a binary search to find the index of a target value in a sorted list.

    Args:
        lst: A sorted list of integers.
        target: An integer value to find in the list.

    Returns:
        The index of the target in the list if found, otherwise returns -1.

    Examples:
    >>> binary_search([1, 2, 3, 4, 5], 3)
    2
    >>> binary_search([1, 3, 5, 7, 9], 8)
    -1
    >>> binary_search([10, 20, 30, 40, 50], 10)
    0
    >>> binary_search([], 1)
    -1
    """
```

### Reworded

```python
from typing import List

def binary_search(lst: List[int], target: int) -> int:
    """
    Searches for a target integer in a sorted list using binary search and returns its position.

    Args:
        lst: A list of integers that is already sorted in ascending order.
        target: The integer value that needs to be located within the list.

    Returns:
        The zero-based index where the target is found, or -1 if the target is not present.

    Examples:
    >>> binary_search([1, 2, 3, 4, 5], 3)
    2
    >>> binary_search([1, 3, 5, 7, 9], 8)
    -1
    >>> binary_search([10, 20, 30, 40, 50], 10)
    0
    >>> binary_search([], 1)
    -1
    """
```

---

## Task 54

### Original

```python
from typing import List

def find_shortest_subarray_with_same_degree(nums: List[int]) -> int:
    """
    Function to find the length of the shortest subarray with the same degree as the original array.

    Args:
        nums: List of non-negative integers.

    Returns:
        The length of the shortest subarray with the same degree.

    Example:
        >>> find_shortest_subarray_with_same_degree([1, 2, 2, 3, 1])
        2
        (The degree is 2, and the shortest subarray with degree 2 is [2, 2])
    """
```

### Reworded

```python
from typing import List

def find_shortest_subarray_with_same_degree(nums: List[int]) -> int:
    """
    This function calculates the length of the shortest contiguous subarray that shares the same degree as the entire input array.

    Args:
        nums: List of non-negative integers.

    Returns:
        The length of the shortest subarray with the same degree.

    Example:
        >>> find_shortest_subarray_with_same_degree([1, 2, 2, 3, 1])
        2
        (The degree is 2, and the shortest subarray with degree 2 is [2, 2])
    """
```

---

## Task 55

### Original

```python
from typing import List

def flood_fill(image: List[List[int]], sr: int, sc: int, new_color: int) -> List[List[int]]:
    """
    Function to perform flood fill on an image.

    Args:
        image: A 2D list of integers representing the image.
        sr: Starting row index.
        sc: Starting column index.
        new_color: The new color to apply.

    Returns:
        The image after performing the flood fill.

    Example:
        >>> flood_fill([[1, 1, 1], [1, 1, 0], [1, 0, 1]], 1, 1, 2)
        [[2, 2, 2], [2, 2, 0], [2, 0, 1]]
    """
```

### Reworded

```python
from typing import List

def flood_fill(image: List[List[int]], sr: int, sc: int, new_color: int) -> List[List[int]]:
    """
    This function executes a flood fill operation on an image.

    Args:
        image: A 2D list of integers that represents the image.
        sr: The starting row index for the flood fill.
        sc: The starting column index for the flood fill.
        new_color: The color value to be applied during the fill.

    Returns:
        The modified image after the flood fill has been applied.

    Example:
        >>> flood_fill([[1, 1, 1], [1, 1, 0], [1, 0, 1]], 1, 1, 2)
        [[2, 2, 2], [2, 2, 0], [2, 0, 1]]
    """
```

---

## Task 56

### Original

```python
from typing import List

def dominant_index(nums: List[int]) -> int:
    """Function to find the index of the dominant element in the list.
    The dominant element is the largest element that is at least twice as large as every other number in the list.

    Args:
        nums: List of integers.

    Returns:
        The index of the dominant element if it exists, -1 otherwise.

    Example:
        >>> dominant_index([3, 6, 1, 0])
        1  # 6 is the largest element and is twice as large as the other elements
    """
```

### Reworded

```python
from typing import List

def dominant_index(nums: List[int]) -> int:
    """Identify the position of the dominant element within the list, where this element is the maximum value and is at least double the size of all other numbers in the list.

    Args:
        nums: List of integers.

    Returns:
        The index of the dominant element if such an element is present, -1 if no dominant element exists.

    Example:
        >>> dominant_index([3, 6, 1, 0])
        1  # 6 is the largest element and is twice as large as the other elements
    """
```

---

## Task 57

### Original

```python
from typing import List

def unique_morse_representations(words: List[str]) -> int:
    """Count the number of unique Morse code translations of words.

    Args:
        words: List of strings representing words.

    Returns:
        The number of unique Morse code translations.

    Example:
        >>> unique_morse_representations(["gin", "zen", "gig", "msg"])
        2
    """
```

### Reworded

```python
from typing import List

def unique_morse_representations(words: List[str]) -> int:
    """Determine how many distinct Morse code representations exist among the given words.

    Args:
        words: List of strings representing words.

    Returns:
        The count of unique Morse code translations.

    Example:
        >>> unique_morse_representations(["gin", "zen", "gig", "msg"])
        2
    """
```

---

## Task 58

### Original

```python
from typing import List, Tuple

def goldbach_conjecture(N: int) -> List[Tuple[int, int, int]]:
    """This function tests Goldbach's conjecture for even numbers from 4 to N.
    Goldbach's conjecture states that every even number greater than 2 can be expressed as the sum of two prime numbers.
    For each even number, the function finds the pair of prime numbers that add up to it, preferring the pair with the smallest first number.

    Example Usage:
    >>> goldbach_conjecture(10)
    [(4, 2, 2), (6, 3, 3), (8, 3, 5), (10, 3, 7)]
    """
```

### Reworded

```python
from typing import List, Tuple

def goldbach_conjecture(N: int) -> List[Tuple[int, int, int]]:
    """This function verifies Goldbach's conjecture by examining even numbers ranging from 4 to N.
    According to Goldbach's conjecture, any even integer greater than 2 is the sum of two prime numbers.
    For each even number in this range, the function identifies the pair of primes that sum to it, selecting the pair where the first prime is the smallest possible.

    Example Usage:
    >>> goldbach_conjecture(10)
    [(4, 2, 2), (6, 3, 3), (8, 3, 5), (10, 3, 7)]
    """
```

---

## Task 59

### Original

```python
import itertools
from typing import List

def mars_finger_permutation(n: int, m: int, current_permutation: List[int]) -> List[int]:
    """
    This function calculates the new arrangement of a Martian's fingers, 
    given the current permutation, the number of fingers, and a small integer to add. 
    Martians use a unique counting method with their fingers, where each permutation 
    of fingers represents a different number. The function finds the permutation that
    represents the number obtained by adding the given small integer to the number 
    represented by the current permutation.

    Example:
    >>> mars_finger_permutation(5, 3, [1, 2, 3, 4, 5])
    [1, 2, 4, 5, 3]
    >>> mars_finger_permutation(3, 2, [1, 2, 3])
    [1, 3, 2]
    """
```

### Reworded

```python
import itertools
from typing import List

def mars_finger_permutation(n: int, m: int, current_permutation: List[int]) -> List[int]:
    """
    Given a current arrangement of a Martian's fingers, this function computes the new permutation
    that corresponds to adding a small integer to the value represented by the current permutation.
    Martians have a distinct counting system where each finger permutation signifies a unique number.
    The task is to determine the permutation that represents the result of adding the given small integer
    to the number indicated by the current permutation.

    Example:
    >>> mars_finger_permutation(5, 3, [1, 2, 3, 4, 5])
    [1, 2, 4, 5, 3]
    >>> mars_finger_permutation(3, 2, [1, 2, 3])
    [1, 3, 2]
    """
```

---

## Task 63

### Original

```python
def remove_duplicates_list(lst: list) -> list:
    """Remove all duplicate elements from a list.
    >>> remove_duplicates_list([1, 2, 3, 2, 4, 5, 1])
    [1, 2, 3, 4, 5]
    >>> remove_duplicates_list(["apple", "banana", "apple", "cherry"])
    ['apple', 'banana', 'cherry']
    """
```

### Reworded

```python
def remove_duplicates_list(lst: list) -> list:
    """Eliminate duplicate values from the input list, preserving the first occurrence of each element.
    >>> remove_duplicates_list([1, 2, 3, 2, 4, 5, 1])
    [1, 2, 3, 4, 5]
    >>> remove_duplicates_list(["apple", "banana", "apple", "cherry"])
    ['apple', 'banana', 'cherry']
    """
```

---

## Task 64

### Original

```python
from typing import List

def find_lucky_numbers(matrix: List[List[int]]) -> List[int]:
    """
    Finds all lucky numbers in an m x n matrix. A lucky number is the smallest in its row and the largest in its column.
    >>> find_lucky_numbers([[3, 7, 8], [9, 11, 13], [15, 16, 17]])
    [15]
    >>> find_lucky_numbers([[1, 10, 4, 2], [9, 3, 8, 7], [15, 16, 17, 12]])
    [12]
    """
```

### Reworded

```python
from typing import List

def find_lucky_numbers(matrix: List[List[int]]) -> List[int]:
    """
    Identifies all numbers in a matrix that are the smallest in their respective rows and the largest in their respective columns.
    >>> find_lucky_numbers([[3, 7, 8], [9, 11, 13], [15, 16, 17]])
    [15]
    >>> find_lucky_numbers([[1, 10, 4, 2], [9, 3, 8, 7], [15, 16, 17, 12]])
    [12]
    """
```

---

## Task 65

### Original

```python
from typing import List

def create_target_array(nums: List[int], index: List[int]) -> List[int]:
    """
    Creates a target list based on lists `nums` and `index`. Elements from `nums` are inserted into the target list at positions specified by `index`.
    >>> create_target_array([0, 1, 2, 3, 4], [0, 1, 2, 2, 1])
    [0, 4, 1, 3, 2]
    >>> create_target_array([1, 2, 3, 4, 0], [0, 1, 2, 3, 0])
    [0, 1, 2, 3, 4]
    """
```

### Reworded

```python
from typing import List

def create_target_array(nums: List[int], index: List[int]) -> List[int]:
    """
    Constructs a target array by placing elements from `nums` into positions defined by `index`. The elements are inserted sequentially according to the indices provided.
    >>> create_target_array([0, 1, 2, 3, 4], [0, 1, 2, 2, 1])
    [0, 4, 1, 3, 2]
    >>> create_target_array([1, 2, 3, 4, 0], [0, 1, 2, 3, 0])
    [0, 1, 2, 3, 4]
    """
```

---

## Task 66

### Original

```python
from typing import List, Tuple

def find_fourth_vertex(coordinates: List[Tuple[int, int]]) -> Tuple[int, int]:
    """
    Given the coordinates of three vertices of a rectangle, this function computes 
    the coordinates of the fourth vertex. The rectangle is assumed to have sides 
    parallel to the coordinate axes.

    Example:
    >>> find_fourth_vertex([(5, 5), (5, 7), (7, 5)])
    (7, 7)

    >>> find_fourth_vertex([(10, 20), (30, 10), (10, 10)])
    (30, 20)
    """
```

### Reworded

```python
from typing import List, Tuple

def find_fourth_vertex(coordinates: List[Tuple[int, int]]) -> Tuple[int, int]:
    """
    This function calculates the coordinates of the missing vertex in a rectangle
    where the three given vertices are provided. The rectangle's sides must be
    aligned with the coordinate axes.

    Example:
    >>> find_fourth_vertex([(5, 5), (5, 7), (7, 5)])
    (7, 7)

    >>> find_fourth_vertex([(10, 20), (30, 10), (10, 10)])
    (30, 20)
    """
```

---

## Task 67

### Original

```python
def validate_isbn(isbn_input: str) -> str:
    """
    Validates the given ISBN number. An ISBN is composed of 9 digits, a check digit, and 3 separators in the format x-xxx-xxxxx-x.
    The check digit is calculated as the sum of the first 9 digits each multiplied by its position index (1 to 9), modulo 11.
    If the check digit is 10, it is replaced by 'X'. This function checks the provided ISBN and returns 'Right' if valid,
    or the correct ISBN if the check digit is wrong.

    Example usage:
    >>> validate_isbn("0-123-45678-9")
    'Right'

    >>> validate_isbn("0-670-82162-0")
    '0-670-82162-4'
    """
```

### Reworded

```python
def validate_isbn(isbn_input: str) -> str:
    """
    This function checks whether the provided ISBN number is valid. The ISBN format consists of 9 digits, a check digit, and 3 separators arranged as x-xxx-xxxxx-x. The check digit is determined by adding the product of each of the first 9 digits multiplied by their respective positions (from 1 to 9), then taking the result modulo 11. When the check digit equals 10, it is represented as 'X'. The function outputs 'Right' if the ISBN is correct, or returns the corrected ISBN if the check digit is incorrect.

    Example usage:
    >>> validate_isbn("0-123-45678-9")
    'Right'

    >>> validate_isbn("0-670-82162-0")
    '0-670-82162-4'
    """
```

---

## Task 68

### Original

```python
def final_position(commands: str, time: int) -> tuple[int, int]:
    """
    Calculates the final position of a robot after executing a given command string for a specified duration.
    The command string consists of characters 'E', 'S', 'W', 'N', representing movements east, south, west, and north, respectively.
    The robot repeats the command string from the beginning if it reaches the end before the time is up.

    Examples:
    >>> final_position("ENWS", 5)
    (1, 0)
    (Moves: E -> N -> W -> S -> E)
    """
```

### Reworded

```python
def final_position(commands: str, time: int) -> tuple[int, int]:
    """
    Determines the robot's ending coordinates after following a sequence of movement instructions for a given number of time units.
    The movement instructions are represented by 'E', 'S', 'W', 'N' for east, south, west, and north directions.
    If the command sequence is exhausted before the time expires, the robot starts repeating the sequence from the start.

    Examples:
    >>> final_position("ENWS", 5)
    (1, 0)
    (Moves: E -> N -> W -> S -> E)
    """
```

---

## Task 69

### Original

```python
from typing import List, Tuple

def max_grouped_knapsack_value(total_weight: int, items: List[Tuple[int, int, int]]) -> int:
    """
    Calculates the maximum total value of items that can be put into a knapsack of a given total weight,
    considering that items are grouped and within each group, items are mutually exclusive.

    Args:
        total_weight: An integer representing the total weight capacity of the knapsack.
        items: A list of tuples, each representing an item. Each tuple contains three integers:
               - The weight of the item.
               - The value of the item.
               - The group number to which the item belongs.

    Returns:
        An integer representing the maximum total value that can be achieved within the given constraints.

    Example:
    >>> max_grouped_knapsack_value(50, [(10, 60, 1), (20, 100, 1), (30, 120, 2)])
    220
    """
```

### Reworded

```python
from typing import List, Tuple

def max_grouped_knapsack_value(total_weight: int, items: List[Tuple[int, int, int]]) -> int:
    """
    Determines the highest possible total value of items that can fit in a knapsack with a specified weight limit,
    where items are organized into groups and only one item from each group can be selected.

    Args:
        total_weight: An integer representing the total weight capacity of the knapsack.
        items: A list of tuples, each representing an item. Each tuple contains three integers:
               - The weight of the item.
               - The value of the item.
               - The group number to which the item belongs.

    Returns:
        An integer representing the maximum total value that can be achieved within the given constraints.

    Example:
    >>> max_grouped_knapsack_value(50, [(10, 60, 1), (20, 100, 1), (30, 120, 2)])
    220
    """
```

---

## Task 70

### Original

```python
from typing import List, Tuple

def max_contests(contests: List[Tuple[int, int]]) -> int:
    """
    This function calculates the maximum number of contests one can participate in, given each contest's start and end times.
    The contests are represented as a list of tuples, where each tuple contains two integers representing the start and end times of a contest.
    The function returns the maximum number of contests that can be attended without overlapping.

    Example:
    >>> max_contests([(1, 4), (2, 5), (6, 8)])
    2

    In this example, the participant can attend the contests (1, 4) and (6, 8), but not (2, 5) as it overlaps with (1, 4).
    """
```

### Reworded

```python
from typing import List, Tuple

def max_contests(contests: List[Tuple[int, int]]) -> int:
    """
    Given a list of contests, each specified by a start and end time, this function determines the highest possible count of contests that can be attended without any overlaps.
    The input is a list of tuples, where each tuple's two integers denote the start and end times of a contest. The output is the maximum number of non-overlapping contests that can be participated in.

    Example:
    >>> max_contests([(1, 4), (2, 5), (6, 8)])
    2

    In this example, the contests (1, 4) and (6, 8) can be attended, but (2, 5) cannot because it overlaps with (1, 4).
    """
```

---

## Task 71

### Original

```python
from typing import List

def maximum_minimum_distance(stalls: List[int], cows: int) -> int:
    """
    Determines the largest minimum distance between any two cows in a given set of stalls.

    Parameters:
    stalls - A list of integers representing the coordinates of the stalls.
    cows - An integer representing the number of cows to be placed in the stalls.

    The function finds the largest minimum distance that can be maintained between any two cows,
    given the constraints of the stall positions.

    Example:
    >>> maximum_minimum_distance([1, 2, 4, 8, 9], 3)
    3
    >>> maximum_minimum_distance([1, 3, 5, 7, 9, 11], 4)
    2
    """
```

### Reworded

```python
from typing import List

def maximum_minimum_distance(stalls: List[int], cows: int) -> int:
    """
    Finds the maximum possible smallest gap between cows when placing a specified number of cows in given stalls.

    Parameters:
    stalls - A list of integers that denote the positions of the stalls.
    cows - An integer that specifies how many cows need to be accommodated in the stalls.

    This function calculates the optimal arrangement where the smallest distance between any two cows is as large as possible, based on the provided stall locations.

    Example:
    >>> maximum_minimum_distance([1, 2, 4, 8, 9], 3)
    3
    >>> maximum_minimum_distance([1, 3, 5, 7, 9, 11], 4)
    2
    """
```

---

## Task 72

### Original

```python
from typing import List

def find_narcissistic_numbers() -> List[int]:
    """
    Finds all Narcissistic (or Armstrong) numbers between 100 and 999.
    A Narcissistic number is a three-digit number where the sum of the cubes of its digits equals the number itself.
    For example, 153 is a Narcissistic number because 153 = 1^3 + 5^3 + 3^3.

    Returns:
        A list of integers containing all the Narcissistic numbers between 100 and 999.

    Example:
        >>> find_narcissistic_numbers()
        [153, 370, 371, 407]
    """
```

### Reworded

```python
from typing import List

def find_narcissistic_numbers() -> List[int]:
    """
    Identifies all Armstrong numbers from 100 to 999.
    An Armstrong number is a three-digit value that matches the sum of its digits each raised to the power of 3.
    153 serves as an example of such a number since 153 = 1³ + 5³ + 3³.

    Returns:
        A list of integers listing all the Armstrong numbers between 100 and 999.

    Example:
        >>> find_narcissistic_numbers()
        [153, 370, 371, 407]
    """
```

---

## Task 73

### Original

```python
def remove_middle_stars(input_str: str) -> str:
    """
    This function removes middle and trailing asterisks (*) from a string while preserving leading asterisks and alphabetic characters.
    Leading asterisks are defined as consecutive asterisks at the beginning of the string.

    Arguments:
    - input_str: A string containing letters and asterisks. The string must have leading asterisks, and asterisks between each letter.

    Returns:
    - output_str: The modified string with middle and trailing asterisks removed.

    Example:
    >>> remove_middle_stars("****a*bc*def*g****")
    '****abcdefg'
    """
```

### Reworded

```python
def remove_middle_stars(input_str: str) -> str:
    """
    Given a string with leading asterisks and asterisks separating letters, this function eliminates all asterisks that are not at the start of the string. The initial sequence of asterisks and all alphabetic characters remain unchanged.

    Arguments:
    - input_str: A string that starts with asterisks and contains asterisks between each letter. The string must meet these conditions.

    Returns:
    - output_str: A new string where only the leading asterisks and letters are kept, with no asterisks in the middle or at the end.

    Example:
    >>> remove_middle_stars("****a*bc*def*g****")
    '****abcdefg'
    """
```

---

## Task 74

### Original

```python
def day_of_year(date_string: str) -> int:
    """
    Determines the day of the year for a given date in the format YYYY/MM/DD.

    Arguments:
    - date_string: A string representing a date in the format YYYY/MM/DD.

    Returns:
    - The day count as an integer, representing the day of the year.

    Examples:
    >>> day_of_year("1985/1/20")
    20
    >>> day_of_year("2006/3/12")
    71
    """
```

### Reworded

```python
def day_of_year(date_string: str) -> int:
    """
    Calculates the ordinal day within the year for a specified date formatted as YYYY/MM/DD.

    Arguments:
    - date_string: A string that contains a date in the YYYY/MM/DD format.

    Returns:
    - An integer value indicating the day's position in the year.

    Examples:
    >>> day_of_year("1985/1/20")
    20
    >>> day_of_year("2006/3/12")
    71
    """
```

---

## Task 75

### Original

```python
def hex_to_oct(hex_string: str) -> str:
    """
    Converts a hexadecimal string (base-16) to an octal string (base-8).
    The input hexadecimal string is composed of characters 0-9 and uppercase A-F.
    The output octal string should not have leading zeros.

    Arguments:
    - hex_string: A character string representing the hexadecimal number. 
      The string consists of characters from 0-9 and A-F, with a maximum length of 100000.

    Returns:
    - oct_string: A character string representing the octal number corresponding to the input hexadecimal number.

    Examples:
    >>> hex_to_oct("39")
    '71'
    >>> hex_to_oct("123ABC")
    '4435274'
    """
```

### Reworded

```python
def hex_to_oct(hex_string: str) -> str:
    """
    This function transforms a hexadecimal string (base-16) into an octal string (base-8).
    The input must be a hexadecimal string using digits 0-9 and uppercase letters A-F.
    The resulting octal string should exclude any leading zeros.

    Parameters:
    - hex_string: A string that represents a hexadecimal number. It contains only 0-9 and A-F characters, with a maximum length of 100000.

    Returns:
    - oct_string: A string that represents the octal number equivalent to the input hexadecimal number.

    Examples:
    >>> hex_to_oct("39")
    '71'
    >>> hex_to_oct("123ABC")
    '4435274'
    """
```

---

## Task 76

### Original

```python
def word_score(word: str) -> int:
    """
    Calculates the score of a given word based on the position of each letter in the alphabet.
    Each letter's score is its position in the alphabet (A/a = 1, B/b = 2, ..., Z/z = 26).
    The function sums these values to compute the total score of the word.

    Arguments:
    - word: A string containing only uppercase and lowercase English letters.

    Returns:
    - The total score of the word as an integer.

    Examples:
    >>> word_score("Knowledge")
    96
    >>> word_score("Workhard")
    98
    >>> word_score("AttiTude")
    100
    """
```

### Reworded

```python
def word_score(word: str) -> int:
    """
    Determines the score of a word by adding the alphabetical positions of its letters.
    For each letter, the score is its rank in the alphabet (A/a starts at 1, B/b at 2, up to Z/z at 26).
    The sum of these individual letter scores gives the word's final score.

    Arguments:
    - word: A string composed exclusively of uppercase and lowercase English letters.

    Returns:
    - The word's total score as an integer.

    Examples:
    >>> word_score("Knowledge")
    96
    >>> word_score("Workhard")
    98
    >>> word_score("AttiTude")
    100
    """
```

---

## Task 77

### Original

```python
def calculate(expression: str) -> str:
    """
    This function performs basic arithmetic operations - addition, subtraction, multiplication, division, and modulo - on two integers.
    It takes a single string argument representing the arithmetic expression, which must be in the format: "operand1 operator operand2".
    Valid operators are '+', '-', '*', '/', and '%'. The operands should be integers.

    Arguments:
    - expression: A string containing the arithmetic expression.

    Returns:
    - The result of the arithmetic operation as a string. If the operator is invalid or division by zero occurs, it returns "Error".

    Examples:
    >>> calculate("3+5")
    '8'
    >>> calculate("10%3")
    '1'
    >>> calculate("10/0")
    'Error'
    >>> calculate("10a3")
    'Error'
    """
```

### Reworded

```python
def calculate(expression: str) -> str:
    """
    Evaluates basic arithmetic operations including addition, subtraction, multiplication, division, and modulo for two integers.
    The input is a string that must follow the structure: "operand1 operator operand2", where the operator can be '+', '-', '*', '/', or '%'.
    Both operands must be integers.

    Arguments:
    - expression: A string that specifies the arithmetic expression to be evaluated.

    Returns:
    - A string representation of the arithmetic result. If the operator is not valid or division by zero is attempted, the function returns "Error".

    Examples:
    >>> calculate("3+5")
    '8'
    >>> calculate("10%3")
    '1'
    >>> calculate("10/0")
    'Error'
    >>> calculate("10a3")
    'Error'
    """
```

---

## Task 79

### Original

```python
from typing import List, Tuple

def find_missing_and_duplicate_ids(ids: List[int]) -> Tuple[int, int]:
    """
    This function finds the missing (discontinuous) and duplicate ID in a sequence of ticket IDs.
    It takes a list of IDs as input, and returns both the missing and duplicate ID.

    Arguments:
    - ids: A list of integers representing the ticket IDs.

    Returns:
    - missing_id: The ID that is missing in the sequence.
    - duplicate_id: The ID that appears more than once in the sequence.

    Example:
    >>> find_missing_and_duplicate_ids([5, 6, 8, 11, 9, 10, 12, 9])
    (7, 9)
    """
```

### Reworded

```python
from typing import List, Tuple

def find_missing_and_duplicate_ids(ids: List[int]) -> Tuple[int, int]:
    """
    Given a list of integers representing ticket IDs, this function identifies the discontinuous (missing) and duplicate ID.
    The function processes the input list and outputs both the missing and duplicate ID.

    Arguments:
    - ids: A list of integers representing the ticket IDs.

    Returns:
    - missing_id: The ID that is missing in the sequence.
    - duplicate_id: The ID that appears more than once in the sequence.

    Example:
    >>> find_missing_and_duplicate_ids([5, 6, 8, 11, 9, 10, 12, 9])
    (7, 9)
    """
```

---

## Task 80

### Original

```python
from typing import List

def count_handshakes(n: int, order: List[int]) -> int:
    """
    Given a sequence of student IDs entering a classroom, where the IDs range from 0 to N-1, calculate the total number of handshakes that occur. Each student will shake hands with every student already in the classroom with a smaller ID number. The sequence represents the order in which students enter the classroom.

    Examples:
        >>> count_handshakes(3, [2, 1, 0])
        0
    """
```

### Reworded

```python
from typing import List

def count_handshakes(n: int, order: List[int]) -> int:
    """
    Calculate the total handshakes when students enter a classroom in a given order, where each student shakes hands with all previously present students who have a smaller ID. The student IDs are from 0 to N-1, and the order list specifies the sequence of arrivals.

    Examples:
        >>> count_handshakes(3, [2, 1, 0])
        0
    """
```

---

## Task 81

### Original

```python
from typing import List

def three_sum(nums: List[int]) -> List[List[int]]:
    """
    Given an integer list, finds all unique triplets [nums[i], nums[j], nums[k]] such that
    i != j, i != k, j != k, and nums[i] + nums[j] + nums[k] == 0.
    Returns a list of lists containing the unique triplets.

    Args:
        nums: List of integers

    Returns:
        List of lists containing unique triplets whose sum is zero

    Examples:
    >>> three_sum([-1, 0, 1, 2, -1, -4])
    [[-1, -1, 2], [-1, 0, 1]]

    >>> three_sum([3, 0, -2, -1, 1, 2])
    [[-2, -1, 3], [-2, 0, 2], [-1, 0, 1]]
    """
```

### Reworded

```python
from typing import List

def three_sum(nums: List[int]) -> List[List[int]]:
    """
    For a given list of integers, this function identifies all distinct triplets [nums[i], nums[j], nums[k]]
    where i, j, and k are distinct indices (i ≠ j, i ≠ k, j ≠ k) and the sum of the elements in the triplet equals zero.
    The result is presented as a list of these unique triplets.

    Args:
        nums: List of integers

    Returns:
        List of lists containing unique triplets whose sum is zero

    Examples:
    >>> three_sum([-1, 0, 1, 2, -1, -4])
    [[-1, -1, 2], [-1, 0, 1]]

    >>> three_sum([3, 0, -2, -1, 1, 2])
    [[-2, -1, 3], [-2, 0, 2], [-1, 0, 1]]
    """
```

---

## Task 82

### Original

```python
from typing import List

def remove_invalid_parentheses(s: str) -> List[str]:
    """
    Remove the minimum number of invalid parentheses in order to make the input string valid.
    A string is considered valid if it has the same number of open and close parentheses.
    >>> remove_invalid_parentheses("()())()")
    ['(())()', '()()()']
    >>> remove_invalid_parentheses("(a)())()")
    ['(a())()', '(a)()()']
    >>> remove_invalid_parentheses(")(")
    ['']
    """
```

### Reworded

```python
from typing import List

def remove_invalid_parentheses(s: str) -> List[str]:
    """
    Eliminate the smallest number of unmatched parentheses from the input string to ensure it becomes valid.
    The string is valid when the count of opening and closing parentheses is equal.
    >>> remove_invalid_parentheses("()())()")
    ['(())()', '()()()']
    >>> remove_invalid_parentheses("(a)())()")
    ['(a())()', '(a)()()']
    >>> remove_invalid_parentheses(")(")
    ['']
    """
```

---

## Task 83

### Original

```python
from typing import List

def spiral_order(matrix: List[List[int]]) -> List[int]:
    """
    Given an m x n matrix, return all elements of the matrix in spiral order.
    >>> spiral_order([[1,2,3],[4,5,6],[7,8,9]])
    [1, 2, 3, 6, 9, 8, 7, 4, 5]
    >>> spiral_order([[1,2,3,4],[5,6,7,8],[9,10,11,12]])
    [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]
    """
```

### Reworded

```python
from typing import List

def spiral_order(matrix: List[List[int]]) -> List[int]:
    """
    Traverse an m x n matrix and collect all elements in spiral order.
    >>> spiral_order([[1,2,3],[4,5,6],[7,8,9]])
    [1, 2, 3, 6, 9, 8, 7, 4, 5]
    >>> spiral_order([[1,2,3,4],[5,6,7,8],[9,10,11,12]])
    [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]
    """
```

---

## Task 84

### Original

```python
from typing import List

def generate_valid_ip_addresses(s: str) -> List[str]:
    """
    Generate all possible valid IP addresses by inserting '.' in the given string.
    Each part of the IP address must be a number between 0 and 255 and cannot have leading zeros.
    >>> generate_valid_ip_addresses("25525511135")
    ['255.255.11.135', '255.255.111.35']
    >>> generate_valid_ip_addresses("0000")
    ['0.0.0.0']
    >>> generate_valid_ip_addresses("101023")
    ['1.0.10.23', '1.0.102.3', '10.1.0.23', '10.10.2.3', '101.0.2.3']
    """
```

### Reworded

```python
from typing import List

def generate_valid_ip_addresses(s: str) -> List[str]:
    """
    Produce all valid IP addresses from the input string by placing dots between segments.
    Every segment in the IP address must be a number ranging from 0 to 255, with no leading zeros unless the number itself is zero.
    >>> generate_valid_ip_addresses("25525511135")
    ['255.255.11.135', '255.255.111.35']
    >>> generate_valid_ip_addresses("0000")
    ['0.0.0.0']
    >>> generate_valid_ip_addresses("101023")
    ['1.0.10.23', '1.0.102.3', '10.1.0.23', '10.10.2.3', '101.0.2.3']
    """
```

---

## Task 85

### Original

```python
from typing import List

def traverse_diagonally(matrix: List[List[int]]) -> List[int]:
    """
    Traverse a given matrix in a diagonal order and return the elements in a list.
    >>> traverse_diagonally([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
    [1, 2, 4, 7, 5, 3, 6, 8, 9]
    >>> traverse_diagonally([[1, 2], [3, 4]])
    [1, 2, 3, 4]
    """
```

### Reworded

```python
from typing import List

def traverse_diagonally(matrix: List[List[int]]) -> List[int]:
    """
    Return a list of elements from a matrix by traversing it diagonally.
    The function processes the matrix in a specific diagonal order as shown in the examples.
    >>> traverse_diagonally([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
    [1, 2, 4, 7, 5, 3, 6, 8, 9]
    >>> traverse_diagonally([[1, 2], [3, 4]])
    [1, 2, 3, 4]
    """
```

---

## Task 86

### Original

```python
from typing import List

def longest_increasing_path(matrix: List[List[int]]) -> int:
    """
    Find the length of the longest increasing path in the given matrix.
    You can move in four directions: up, down, left, right.
    You are not allowed to move diagonally or outside the boundary.
    >>> longest_increasing_path([[9,9,4],[6,6,8],[2,1,1]])
    4
    >>> longest_increasing_path([[3,4,5],[3,2,6],[2,2,1]])
    4
    >>> longest_increasing_path([[1]])
    1
    """
```

### Reworded

```python
from typing import List

def longest_increasing_path(matrix: List[List[int]]) -> int:
    """
    Determine the length of the longest path within the matrix where each subsequent element is strictly increasing.
    Movement is restricted to four possible directions: upward, downward, leftward, and rightward.
    Diagonal moves and steps that go beyond the matrix boundaries are prohibited.
    >>> longest_increasing_path([[9,9,4],[6,6,8],[2,1,1]])
    4
    >>> longest_increasing_path([[3,4,5],[3,2,6],[2,2,1]])
    4
    >>> longest_increasing_path([[1]])
    1
    """
```

---

## Task 87

### Original

```python
from typing import List

def diagonal_sum(matrix: List[List[int]]) -> int:
    """
    Returns the sum of elements on the main diagonal and the secondary diagonal of a square matrix,
    counting the intersecting elements only once.
    Assumes the input is a square matrix.
    >>> diagonal_sum([[1,2,3], [4,5,6], [7,8,9]])
    25
    >>> diagonal_sum([[1,1], [1,1]])
    4
    >>> diagonal_sum([[5]])
    5
    >>> diagonal_sum([[1,2], [3,4]])
    10
    >>> diagonal_sum([[2,0,0], [0,1,0], [0,0,3]])
    6
    """
```

### Reworded

```python
from typing import List

def diagonal_sum(matrix: List[List[int]]) -> int:
    """
    Computes the sum of all elements located on either the primary or secondary diagonal of a square matrix,
    ensuring that any elements shared by both diagonals are counted just once.
    The function operates under the assumption that the provided matrix is square.
    >>> diagonal_sum([[1,2,3], [4,5,6], [7,8,9]])
    25
    >>> diagonal_sum([[1,1], [1,1]])
    4
    >>> diagonal_sum([[5]])
    5
    >>> diagonal_sum([[1,2], [3,4]])
    10
    >>> diagonal_sum([[2,0,0], [0,1,0], [0,0,3]])
    6
    """
```

---

## Task 88

### Original

```python
def count_matches(items: list[list[str]], rule_key: str, rule_value: str) -> int:
    """
    Counts the number of items that match the given search rule.

    >>> count_matches([["phone","blue","pixel"],["computer","silver","lenovo"],["phone","gold","iphone"]], "color", "silver")
    1
    >>> count_matches([["phone","blue","pixel"],["computer","silver","phone"],["phone","gold","iphone"]], "type", "phone")
    2
    >>> count_matches([["phone","blue","pixel"],["computer","silver","lenovo"],["phone","gold","iphone"]], "name", "iphone")
    1
    >>> count_matches([["phone","blue","pixel"],["computer","silver","lenovo"],["phone","gold","iphone"]], "color", "blue")
    1
    >>> count_matches([["phone","blue","pixel"],["computer","silver","lenovo"],["phone","gold","iphone"]], "name", "lenovo")
    1
    """
```

### Reworded

```python
def count_matches(items: list[list[str]], rule_key: str, rule_value: str) -> int:
    """
    Determines how many items in the list conform to the specified search criteria.

    >>> count_matches([["phone","blue","pixel"],["computer","silver","lenovo"],["phone","gold","iphone"]], "color", "silver")
    1
    >>> count_matches([["phone","blue","pixel"],["computer","silver","phone"],["phone","gold","iphone"]], "type", "phone")
    2
    >>> count_matches([["phone","blue","pixel"],["computer","silver","lenovo"],["phone","gold","iphone"]], "name", "iphone")
    1
    >>> count_matches([["phone","blue","pixel"],["computer","silver","lenovo"],["phone","gold","iphone"]], "color", "blue")
    1
    >>> count_matches([["phone","blue","pixel"],["computer","silver","lenovo"],["phone","gold","iphone"]], "name", "lenovo")
    1
    """
```

---

## Task 89

### Original

```python
from typing import Set, Tuple

def count_maze_paths(n: int, m: int, t: int, start: Tuple[int, int], end: Tuple[int, int], obstacles: Set[Tuple[int, int]]) -> int:
    """
    Counts the number of unique paths from a start point to an end point in a maze.

    The maze is represented as an n x m grid with t obstacles. 
    Obstacles are represented as a set of coordinates and are impassable.

    Movement is allowed only up, down, left, or right by one grid cell at a time.
    Each cell can be visited at most once in a path.

    The function takes the dimensions of the maze (n, m), the number of obstacles (t),
    the start coordinates (start), the end coordinates (end),
    and a set of obstacle coordinates.

    Example:
    >>> count_maze_paths(3, 3, 1, (1, 1), (3, 3), {(2, 2)})
    2
    """
```

### Reworded

```python
from typing import Set, Tuple

def count_maze_paths(n: int, m: int, t: int, start: Tuple[int, int], end: Tuple[int, int], obstacles: Set[Tuple[int, int]]) -> int:
    """
    Determines how many distinct paths exist from a starting position to a destination in a grid-based maze.

    The maze consists of an n by m grid containing t obstacles that cannot be traversed.
    Obstacles are specified as a collection of coordinate pairs.

    Paths may only move to adjacent cells (up, down, left, or right) in single steps.
    No cell may be visited more than once during a single path.

    The function requires the maze's dimensions (n, m), the obstacle count (t),
    the starting and ending coordinates (start, end), and the obstacle coordinates.

    Example:
    >>> count_maze_paths(3, 3, 1, (1, 1), (3, 3), {(2, 2)})
    2
    """
```

---

## Task 91

### Original

```python
from typing import List, Tuple

def find_number_triplets(ratio: Tuple[int, int, int]) -> List[Tuple[int, int, int]]:
    """
    Finds all possible sets of three 3-digit numbers which are permutations of 1 to 9 and are in the ratio A:B:C.
    If no such sets exist, returns an empty list.

    For example:
    >>> find_number_triplets((1, 2, 3))
    [(192, 384, 576), (219, 438, 657), (273, 546, 819), (327, 654, 981)]
    >>> find_number_triplets((2, 5, 7))
    []
    """
```

### Reworded

```python
from typing import List, Tuple

def find_number_triplets(ratio: Tuple[int, int, int]) -> List[Tuple[int, int, int]]:
    """
    Identifies all valid triplets of 3-digit numbers that use each digit from 1 to 9 exactly once and maintain the specified ratio A:B:C.
    Returns an empty list when no valid triplets are found.

    For example:
    >>> find_number_triplets((1, 2, 3))
    [(192, 384, 576), (219, 438, 657), (273, 546, 819), (327, 654, 981)]
    >>> find_number_triplets((2, 5, 7))
    []
    """
```

---

## Task 93

### Original

```python
from typing import Tuple

def average_of_divisible_and_non_divisible(n: int, k: int) -> Tuple[float, float]:
    """
    Calculates the average of numbers up to 'n' that are divisible by 'k' (A class)
    and those that are not (B class). Returns a tuple of two floats representing
    the averages of A class and B class numbers, respectively.

    Example:
    >>> average_of_divisible_and_non_divisible(10, 2)
    (6.0, 5.0)
    # 2, 4, 6, 8, 10 are divisible by 2 (A class) and their average is 6.0.
    # 1, 3, 5, 7, 9 are not divisible by 2 (B class) and their average is 5.0.
    """
```

### Reworded

```python
from typing import Tuple

def average_of_divisible_and_non_divisible(n: int, k: int) -> Tuple[float, float]:
    """
    This function computes the average values for two groups of integers up to 'n':
    numbers that can be evenly divided by 'k' (Group A) and those that cannot (Group B).
    It returns a tuple containing the average of Group A followed by the average of Group B.

    Example:
    >>> average_of_divisible_and_non_divisible(10, 2)
    (6.0, 5.0)
    # 2, 4, 6, 8, 10 are divisible by 2 (A class) and their average is 6.0.
    # 1, 3, 5, 7, 9 are not divisible by 2 (B class) and their average is 5.0.
    """
```

---

## Task 94

### Original

```python
from typing import List

def permute(nums: List[int]) -> List[List[int]]:
    """
    Given a list of distinct integers, return all possible permutations of the list.
    >>> permute([1,2,3])
    [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]
    >>> permute([0,1])
    [[0, 1], [1, 0]]
    >>> permute([1])
    [[1]]
    """
```

### Reworded

```python
from typing import List

def permute(nums: List[int]) -> List[List[int]]:
    """
    Generate and return all unique permutations of the given list of distinct integers.
    >>> permute([1,2,3])
    [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]
    >>> permute([0,1])
    [[0, 1], [1, 0]]
    >>> permute([1])
    [[1]]
    """
```

---

## Task 97

### Original

```python
from datetime import datetime

def convert_dates_to_weekdays(date: str) -> str:
    """
    Given a date in the format "MM dd yyyy", return the weekday of the date.

    Example:
    >>> convert_dates_to_weekdays("11 15 1997")
    'November 15, 1997 is a Saturday'
    >>> convert_dates_to_weekdays("01 01 2000")
    'January 1, 2000 is a Saturday'
    >>> convert_dates_to_weekdays("07 04 1998")
    'July 4, 1998 is a Saturday'
    """
```

### Reworded

```python
from datetime import datetime

def convert_dates_to_weekdays(date: str) -> str:
    """
    This function takes a date string formatted as "MM dd yyyy" and returns the corresponding weekday.

    Example:
    >>> convert_dates_to_weekdays("11 15 1997")
    'November 15, 1997 is a Saturday'
    >>> convert_dates_to_weekdays("01 01 2000")
    'January 1, 2000 is a Saturday'
    >>> convert_dates_to_weekdays("07 04 1998")
    'July 4, 1998 is a Saturday'
    """
```

---

## Task 98

### Original

```python
from typing import List

def split_array_same_average(nums: List[int]) -> bool:
    """
    Check if it is possible to split the given integer list into two non-empty lists
    with the same average.

    >>> split_array_same_average([1,2,3,4,5,6,7,8])
    True

    >>> split_array_same_average([3,1])
    False
    """
```

### Reworded

```python
from typing import List

def split_array_same_average(nums: List[int]) -> bool:
    """
    Determine whether the provided list of integers can be divided into two separate,
    non-empty lists that have identical averages.

    >>> split_array_same_average([1,2,3,4,5,6,7,8])
    True

    >>> split_array_same_average([3,1])
    False
    """
```

---

## Task 99

### Original

```python
def min_insertions(s: str) -> int:
    """
    Given a string s composed of '(' and ')', the left and right brackets in s may be unbalanced. Each operation can insert a '(' or ')', and calculate the minimum number of insertion operations required. Make the left and right brackets in s balanced.

    Example 1:
    >>> min_insertions("(()))")
    1
    Explanation:  We need to add one '(' at the first of the string to make it balanced: "((()))".

    Example 2:
    >>> min_insertions("((()))")
    0

    - s consists of '(' and ')' only.
    """
```

### Reworded

```python
def min_insertions(s: str) -> int:
    """
    This function determines the minimum number of insertions needed to balance a string composed solely of parentheses. The string s contains only '(' and ')', and each operation allows for the insertion of either a '(' or a ')'. The goal is to calculate how many such insertions are required to make the parentheses in s perfectly balanced.

    Example 1:
    >>> min_insertions("(()))")
    1
    Explanation:  We need to add one '(' at the first of the string to make it balanced: "((()))".

    Example 2:
    >>> min_insertions("((()))")
    0

    - s consists of '(' and ')' only.
    """
```

---

## Task 100

### Original

```python
from typing import List

def longest_line(mat: List[List[int]]) -> int:
    """
    Given a binary matrix mat of size m x n, return the length of the longest continuous line of 1s in the matrix.
    The line could be horizontal, vertical, diagonal, or anti-diagonal.

    Args:
        mat: The binary matrix.

    Returns:
        The length of the longest continuous line of 1s.

    Example:
    >>> longest_line([[0,1,1,0],[0,1,1,0],[0,0,0,1]])
    3
    """
```

### Reworded

```python
from typing import List

def longest_line(mat: List[List[int]]) -> int:
    """
    For a binary matrix mat with dimensions m x n, determine the maximum length of any unbroken sequence of 1s.
    This sequence can be horizontal, vertical, diagonal, or anti-diagonal in direction.

    Args:
        mat: The binary matrix.

    Returns:
        The length of the longest continuous line of 1s.

    Example:
    >>> longest_line([[0,1,1,0],[0,1,1,0],[0,0,0,1]])
    3
    """
```

---

## Task 101

### Original

```python
import math
from typing import List

def square_permutations(A: List[int]) -> int:
    """
    Given a non-negative integer list A, if the sum of each pair of adjacent elements in the list is a perfect square, then the list is considered a square list.
    Return the number of square permutations of A. Two permutations A1 and A2 are considered different if there exists an index i such that A1[i] != A2[i].

    Args:
        A: The input non-negative integer list.

    Returns:
        The number of square permutations of A.

    Example:
        >>> square_permutations([1, 17, 8])
        2

        >>> square_permutations([2, 2, 2])
        1
    """
```

### Reworded

```python
import math
from typing import List

def square_permutations(A: List[int]) -> int:
    """
    For a list A consisting of non-negative integers, a permutation is called a square permutation if every adjacent pair in the permutation sums to a perfect square. The task is to compute how many distinct square permutations exist for A, where two permutations are distinct if they differ at any position.

    Args:
        A: The input non-negative integer list.

    Returns:
        The number of square permutations of A.

    Example:
        >>> square_perimetations([1, 17, 8])
        2

        >>> square_perimutations([2, 2, 2])
        1
    """
```

---

## Task 102

### Original

```python
def find_smallest_integer(n: int) -> int:
    """
    Find the smallest integer that can be formed by rearranging the digits of the given positive integer n, which is greater than n.

    Args:
        n: The input positive integer.

    Returns:
        The smallest rearranged integer greater than n, or -1 if not possible.

    Example:
        >>> find_smallest_integer(12)
        21
    """
```

### Reworded

```python
def find_smallest_integer(n: int) -> int:
    """
    Determine the smallest integer formed by rearranging the digits of a positive integer n, where the result is strictly greater than n.

    Args:
        n: The input positive integer.

    Returns:
        The smallest rearranged integer greater than n, or -1 if no such integer exists.

    Example:
        >>> find_smallest_integer(12)
        21
    """
```

---

## Task 103

### Original

```python
from typing import List

def is_boomerang(points: List[List[int]]) -> bool:
    """
    Determine if the given points form a boomerang on the X-Y plane.

    Args:
        points: A list of points where points[i] = [xi, yi].

    Returns:
        True if the points form a boomerang, False otherwise.

    Example:
        >>> is_boomerang([[1,1],[2,3],[3,2]])
        True
    """
```

### Reworded

```python
from typing import List

def is_boomerang(points: List[List[int]]) -> bool:
    """
    Check whether the provided points create a boomerang shape on the X-Y plane.

    Args:
        points: A list of points where points[i] = [xi, yi].

    Returns:
        True if the points constitute a boomerang, False if they do not.

    Example:
        >>> is_boomerang([[1,1],[2,3],[3,2]])
        True
    """
```

---

## Task 104

### Original

```python
import math

def find_nth_ugly_number(n: int) -> int:
    """
    Find and return the nth ugly number.

    Args:
        n: The index of the ugly number to find.

    Returns:
        The nth ugly number.

    Example:
        >>> find_nth_ugly_number(10)
        12
    """
```

### Reworded

```python
import math

def find_nth_ugly_number(n: int) -> int:
    """
    Locate and return the ugly number at the nth position.

    Args:
        n: The position of the ugly number you want to find.

    Returns:
        The ugly number that appears at the nth position.

    Example:
        >>> find_nth_ugly_number(10)
        12
    """
```

---

## Task 105

### Original

```python
def calculate_energy(s: str) -> int:
    """
    Calculate the energy of the string, which is defined as the length of the longest non-empty substring containing only one character.

    Args:
        s: The input string.

    Returns:
        The energy of the string.

    Example:
        >>> calculate_energy("aabbccdd")
        2
    """
```

### Reworded

```python
def calculate_energy(s: str) -> int:
    """
    Determine the energy of a string by finding the length of the longest substring that consists solely of a single repeated character and is not empty.

    Args:
        s: The input string.

    Returns:
        The energy of the string.

    Example:
        >>> calculate_energy("aabbccdd")
        2
    """
```

---

## Task 107

### Original

```python
def longest_common_substring_in_rings(ring1: str, ring2: str) -> int:
    """
    Determines the length of the longest continuous common substring in two character rings.
    A character ring is a string where the end connects back to the beginning, forming a loop.
    The function takes two strings representing the rings and returns the length of the longest common substring.

    Examples:
    >>> longest_common_substring_in_rings("ABCDEFABC", "FABCDE")
    6
    >>> longest_common_substring_in_rings("XYZABCDXYZ", "ABCD")
    4
    """
```

### Reworded

```python
def longest_common_substring_in_rings(ring1: str, ring2: str) -> int:
    """
    Finds the length of the longest continuous substring shared by two circular strings.
    Each circular string loops back to its start, allowing substrings to wrap around.
    Given two such strings, the function returns the length of their longest matching substring.

    Examples:
    >>> longest_common_substring_in_rings("ABCDEFABC", "FABCDE")
    6
    >>> longest_common_substring_in_rings("XYZABCDXYZ", "ABCD")
    4
    """
```

---

## Task 109

### Original

```python
from typing import List

def calculate_image_similarity(image1: List[List[int]], image2: List[List[int]]) -> float:
    """
    Calculate the similarity percentage between two binary images represented as arrays of 0s and 1s.
    The similarity is determined by the percentage of matching pixel values at corresponding positions in both images.

    Args:
        image1: A matrix of integers (0 or 1) representing the first binary image.
        image2: A matrix of integers (0 or 1) representing the second binary image.

    Returns:
        A float representing the similarity percentage between the two images.

    Examples:
        >>> calculate_image_similarity(np.array([[1, 0, 1], [0, 1, 0], [1, 0, 1]]), np.array([[1, 1, 0], [0, 1, 0], [1, 0, 1]]))
        77.78
        >>> calculate_image_similarity(np.array([[1, 0], [0, 1]]), np.array([[0, 1], [1, 0]]))
        0.0
    """
```

### Reworded

```python
from typing import List

def calculate_image_similarity(image1: List[List[int]], image2: List[List[int]]) -> float:
    """
    Determine the similarity score between two binary images by comparing their pixels.
    The similarity is calculated as the percentage of matching pixels (0 or 1) at the same locations in both images.

    Args:
        image1: A 2D array of integers (only 0 or 1) representing the first binary image.
        image2: A 2D array of integers (only 0 or 1) representing the second binary image.

    Returns:
        The similarity percentage as a floating-point number.

    Examples:
        >>> calculate_image_similarity(np.array([[1, 0, 1], [0, 1, 0], [1, 0, 1]]), np.array([[1, 1, 0], [0, 1, 0], [1, 0, 1]]))
        77.78
        >>> calculate_image_similarity(np.array([[1, 0], [0, 1]]), np.array([[0, 1], [1, 0]]))
        0.0
    """
```

---

## Task 111

### Original

```python
from typing import List

def calculate_mine_proximity(grid: List[List[str]]) -> List[List[str]]:
    """
    This function takes a grid representing a Minesweeper field and calculates the number
    of adjacent mines for each non-mine cell. The grid is a 2D list of characters, where
    '*' represents a mine and '?' represents an unknown cell. The function returns a new
    grid where each '?' is replaced with the count of adjacent mines (including diagonals).

    Example:
    >>> calculate_mine_proximity([['*', '?', '?'], ['?', '?', '?'], ['?', '*', '?']])
    [['*', '1', '0'], ['2', '2', '1'], ['1', '*', '1']]

    >>> calculate_mine_proximity([['*', '*', '?'], ['?', '?', '?'], ['?', '?', '*']])
    [['*', '*', '1'], ['2', '3', '2'], ['0', '1', '*']]
    """
```

### Reworded

```python
from typing import List

def calculate_mine_proximity(grid: List[List[str]]) -> List[List[str]]:
    """
    Given a 2D grid that maps a Minesweeper game board, this function computes the count of mines
    surrounding each non-mine cell. The grid consists of strings where '*' denotes a mine and '?'
    indicates an unexplored cell. The output is a new grid where every '?' is substituted with the
    number of adjacent mines (including diagonal positions).

    Example:
    >>> calculate_mine_proximity([['*', '?', '?'], ['?', '?', '?'], ['?', '*', '?']])
    [['*', '1', '0'], ['2', '2', '1'], ['1', '*', '1']]

    >>> calculate_mine_proximity([['*', '*', '?'], ['?', '?', '?'], ['?', '?', '*']])
    [['*', '*', '1'], ['2', '3', '2'], ['0', '1', '*']]
    """
```

---

## Task 112

### Original

```python
from typing import List

def bacteria_distribution(initial_count: int, days: int) -> List[List[int]]:
    """
    Compute the distribution of bacteria in a 9x9 petri dish over a specified number of days. Initially, a given number of bacteria are placed in the center of the dish. Suppose a bacterium lives only one day. Each day, each bacterium produces 10 offspring. Two of these remain in the original cell, while the other eight are evenly distributed among the adjacent cells.

    Examples
    --------
    >>> result = bacteria_distribution(2, 1)
    # results in a 9x9 matrix with certain cells having bacteria counts

    >>> result = bacteria_distribution(3, 2)
    # will show the spread of bacteria after 2 days starting from 3 bacteria.

    The function returns a 9x9 matrix representing the bacteria distribution in the dish.
    """
```

### Reworded

```python
from typing import List

def bacteria_distribution(initial_count: int, days: int) -> List[List[int]]:
    """
    Simulate how bacteria spread across a 9x9 grid over a set period, starting with a specified number of bacteria in the middle. Each bacterium survives just one day. During that day, each produces 10 offspring: 2 stay in the same cell, and the remaining 8 are distributed equally to neighboring cells.

    Examples
    --------
    >>> result = bacteria_distribution(2, 1)
    # results in a 9x9 matrix with certain cells having bacteria counts

    >>> result = bacteria_distribution(3, 2)
    # will show the spread of bacteria after 2 days starting from 3 bacteria.

    The function outputs a 9x9 grid displaying the bacteria population across the dish.
    """
```

---

## Task 113

### Original

```python
from typing import List

def count_grass_clusters(field: List[str]) -> int:
    """
    Count the number of grass clusters in a given field.

    Given a field represented as an R x C grid with characters '#' representing grass and '.' representing empty spaces, calculate the number of grass clusters. A grass cluster consists of one or more adjacent grass patches sharing at least one side.

    Parameters:
    - field (list of str): A 2D array of characters representing the field.

    Returns:
    - int: The number of grass clusters in the field.

    Example:
    >>> count_grass_clusters(["#....#", "..#...", "..#..#", "...##.", "#....#"])
    7
    >>> count_grass_clusters([".#....", "..#...", "..#..#", "...##.", ".#...."])
    5
    """
```

### Reworded

```python
from typing import List

def count_grass_clusters(field: List[str]) -> int:
    """
    Determine the number of grass clusters present in a field grid.

    The field is a grid of size R rows by C columns, where '#' denotes grass and '.' denotes empty areas. A grass cluster is defined as one or more grass patches that are adjacent to each other by sharing a side (up, down, left, or right). The task is to count how many such distinct grass clusters exist in the given field.

    Parameters:
    - field (list of str): A 2D array of characters representing the field.

    Returns:
    - int: The number of grass clusters in the field.

    Example:
    >>> count_grass_clusters(["#....#", "..#...", "..#..#", "...##.", "#....#"])
    7
    >>> count_grass_clusters([".#....", "..#...", "..#..#", "...##.", ".#...."])
    5
    """
```

---

## Task 114

### Original

```python
from typing import List

def fill_snake_matrix(n: int) -> List[List[int]]:
    """
    Generate a snake-filled array of size n x n.

    Given a positive integer n, create an n x n matrix and fill it in a snake-like pattern.
    Starting from the top-left corner, populate the array with integers from 1 to n^2 in a zigzag manner.
    - Fill the odd-numbered diagonals (left-bottom to right-top) from left to right.
    - Fill the even-numbered diagonals (right-top to left-bottom) from top to bottom.

    Example:
    >>> fill_snake_matrix(4)
    [[ 1,  2,  6,  7],
     [ 3,  5,  8, 13],
     [ 4,  9, 12, 14],
     [10, 11, 15, 16]]
    """
```

### Reworded

```python
from typing import List

def fill_snake_matrix(n: int) -> List[List[int]]:
    """
    Create an n x n matrix filled in a snake pattern.

    For a given positive integer n, construct an n x n matrix where numbers from 1 to n^2 are placed in a zigzag sequence.
    - For odd-numbered diagonals (from bottom-left to top-right), fill numbers from left to right.
    - For even-numbered diagonals (from top-right to bottom-left), fill numbers from top to bottom.

    Example:
    >>> fill_snake_matrix(4)
    [[ 1,  2,  6,  7],
     [ 3,  5,  8, 13],
     [ 4,  9, 12, 14],
     [10, 11, 15, 16]]
    """
```

---

## Task 115

### Original

```python
from typing import Tuple

def is_lucky_word(word: str) -> Tuple[str, int]:
    """
    Determine if a word is a Lucky Word and calculate maxn - minn.

    A word is considered a Lucky Word if the difference between the maximum and minimum
    frequencies of letters in the word is a prime number.

    Args:
        word (str): The input word containing only lowercase letters.

    Returns:
        Tuple[str, int]: A tuple containing two elements:
            - If the word is a Lucky Word, the first element is "Lucky Word", otherwise "No Answer".
            - The second element is the value of maxn - minn, where maxn is the maximum frequency of
              a letter in the word, and minn is the minimum frequency of a letter in the word.

    Examples:
        >>> is_lucky_word("error")
        ('Lucky Word', 2)

        >>> is_lucky_word("olympic")
        ('No Answer', 0)

        >>> is_lucky_word("programming")
        ('No Answer', 0)
    """
```

### Reworded

```python
from typing import Tuple

def is_lucky_word(word: str) -> Tuple[str, int]:
    """
    Check whether a word qualifies as a Lucky Word and compute the difference between the highest and lowest letter frequencies.

    A word is identified as a Lucky Word when the gap between the most frequent and least frequent letters in the word forms a prime number.

    Args:
        word (str): The input word, which only contains lowercase letters.

    Returns:
        Tuple[str, int]: A tuple with two components:
            - The first component is "Lucky Word" if the word meets the Lucky Word criteria, otherwise "No Answer".
            - The second component is the result of maxn - minn, where maxn represents the highest frequency of any letter in the word, and minn represents the lowest frequency of any letter in the word.

    Examples:
        >>> is_lucky_word("error")
        ('Lucky Word', 2)

        >>> is_lucky_word("olympic")
        ('No Answer', 0)

        >>> is_lucky_word("programming")
        ('No Answer', 0)
    """
```

---

## Task 117

### Original

```python
def calculate_max_vaccinations(initial_amount: int, monthly_savings: int) -> int:
    """
    Time passed quickly, and Wang Wang had reached the age of months for vaccination. Wang Wang came to the hospital and wanted to give himself a shot of rabies vaccine, but he couldn't resist the doctor's temptation. He needs a total of 4 injections. He first received three shots of Miao Sanduo, and then the rabies vaccine. A shot of Miao Sanduo costs 120 yuan, and a shot of rabies vaccine costs 100 yuan. However, Wang Wang only has a yuan of money and cannot take all the shots at once. At this time, the doctor said: "How can we complete the injection at one time? There needs to be a month's interval between every two injections..." So Wang Wang decided to save money while giving himself injections (because Wang Wang is a meow who loves injections), Wang Wang If I can save B yuan every month, how many vaccinations can Wangwang get on time?
    
    Example:
    >>> calculate_max_vaccinations(10, 200)
    0
    >>> calculate_max_vaccinations(150, 100)
    2
    >>> calculate_max_vaccinations(500, 100)
    4
    """
```

### Reworded

```python
def calculate_max_vaccinations(initial_amount: int, monthly_savings: int) -> int:
    """
    Wang Wang needs 4 vaccinations: 3 doses of Miao Sanduo (each costing 120 yuan) followed by 1 rabies vaccine (costing 100 yuan). Initially, he has A yuan and saves B yuan each month. Injections must be spaced one month apart. Determine how many injections Wang Wang can receive by accumulating savings over time.

    Example:
    >>> calculate_max_vaccinations(10, 200)
    0
    >>> calculate_max_vaccinations(150, 100)
    2
    >>> calculate_max_vaccinations(500, 100)
    4
    """
```

---

## Task 119

### Original

```python
from typing import List

def process_image(image: List[List[int]], operations: str) -> List[List[int]]:
    """
    Processes a given 2D array representing an image, applying a series of operations.
    Each operation is represented by a character:
    'A' - Rotate the image 90 degrees clockwise.
    'B' - Rotate the image 90 degrees counterclockwise.
    'C' - Flip the image horizontally.
    'D' - Flip the image vertically.

    Args:
        image: A 2D array (list of lists) of integers representing the image's pixel grayscale values.
        operations: A string of characters representing the operations to be applied in sequence.

    Returns:
        A 2D array (list of lists) of integers representing the processed image.

    Example:
    >>> process_image([[10, 0, 10], [100, 100, 10]], "AC")
    [[10, 100], [0, 100], [10, 10]]
    """
```

### Reworded

```python
from typing import List

def process_image(image: List[List[int]], operations: str) -> List[List[int]]:
    """
    Applies a sequence of transformations to a 2D array that represents an image.
    Each transformation is specified by a single character:
    'A' - Rotates the image 90 degrees in a clockwise direction.
    'B' - Rotates the image 90 degrees in a counterclockwise direction.
    'C' - Mirrors the image along the horizontal axis.
    'D' - Mirrors the image along the vertical axis.

    Args:
        image: A 2D array (list of lists) of integers representing grayscale pixel values of an image.
        operations: A string containing characters that define the sequence of operations to perform.

    Returns:
        A 2D array (list of lists) of integers representing the image after all operations have been applied.

    Example:
    >>> process_image([[10, 0, 10], [100, 100, 10]], "AC")
    [[10, 100], [0, 100], [10, 10]]
    """
```

---

## Task 120

### Original

```python
import math
from typing import List

def sum_and_simplify_fractions(fractions: List[str]) -> str:
    """
    Sum the given list of fractions and simplify the resulting fraction.
    The simplification process involves finding the greatest common divisor (GCD)
    of the numerator and the denominator and dividing both by this GCD. 
    If the denominator after simplification is 1, only the numerator is returned.

    Example:
    >>> sum_and_simplify_fractions(["1/2", "1/3"])
    '5/6'
    >>> sum_and_simplify_fractions(["1/6", "1/4", "1/3"])
    '3/4'
    """
```

### Reworded

```python
import math
from typing import List

def sum_and_simplify_fractions(fractions: List[str]) -> str:
    """
    This function takes a list of fractions in string format, adds them together, and returns the result as a simplified fraction.
    The simplification is done by calculating the greatest common divisor (GCD) of the numerator and denominator of the summed fraction, then dividing both by this GCD.
    When the simplified denominator equals 1, the result is presented as just the numerator.

    Example:
    >>> sum_and_simplify_fractions(["1/2", "1/3"])
    '5/6'
    >>> sum_and_simplify_fractions(["1/6", "1/4", "1/3"])
    '3/4'
    """
```

---

## Task 123

### Original

```python
from typing import List, Tuple

def find_most_published_author(books: List[Tuple[int, str]]) -> Tuple[str, List[int]]:
    """
    Find the author who has published the most books and return the author's initial along with the IDs of books they've contributed to.
    The input is a list of tuples, where each tuple consists of a book ID (int) and a string of unique uppercase letters representing authors.
    The function returns a tuple with the most published author's initial (str) and a list of book IDs (List[int]) they've contributed to.

    Example:

    >>> find_most_published_author([(410, "GPKCV"), (567, "SPIM"), (822, "YSHDLPM")])
    ('P', [410, 567, 822])
    """
```

### Reworded

```python
from typing import List, Tuple

def find_most_published_author(books: List[Tuple[int, str]]) -> Tuple[str, List[int]]:
    """
    Given a list of book entries, each containing an ID and a string of uppercase author initials, identify the author who appears most frequently.
    The function should output a tuple containing the most frequent author's initial and a list of all book IDs where that author appears.
    Each author initial in the string is unique, and the input list may contain multiple books per author.

    Example:

    >>> find_most_published_author([(410, "GPKCV"), (567, "SPIM"), (822, "YSHDLPM")])
    ('P', [410, 567, 822])
    """
```

---

## Task 125

### Original

```python
from typing import List

def make_equal_again(n: int, a: List[int]) -> int:
    """
    You are given a list a of n integers. You can perform at most one operation where you select three integers i, j, x (1 <= i <= j <= n) and replace all elements from a[i] to a[j] with x, at a cost of (j - i + 1).
    Find the minimum cost to make all elements in the list equal.

    >>> make_equal_again(3, [1, 2, 1])
    1
    >>> make_equal_again(5, [5, 5, 1, 5, 5])
    1
    """
```

### Reworded

```python
from typing import List

def make_equal_again(n: int, a: List[int]) -> int:
    """
    Given a list of n integers, you have the option to perform a single operation. In this operation, you choose three integers i, j, and x (where 1 <= i <= j <= n) and replace every element from a[i] to a[j] with x. The cost of this operation is (j - i + 1). Your goal is to determine the minimum cost required to make all elements in the list identical.

    >>> make_equal_again(3, [1, 2, 1])
    1
    >>> make_equal_again(5, [5, 5, 1, 5, 5])
    1
    """
```

---

## Task 126

### Original

```python
def compare_cards(trump_suit: str, card1: str, card2: str) -> int:
    """
    Compares two playing cards to determine which one is higher based on a given trump suit.
    In this game, each card is represented by its suit and rank (e.g., '8D', 'QS').
    The trump suit is one of the four suits: Spades (S), Hearts (H), Diamonds (D), or Clubs (C).
    The rules for comparison are as follows:
    - If neither card is of the trump suit, the card with the higher rank wins.
    - If both cards are of the trump suit, the card with the higher rank wins.
    - If one card is of the trump suit and the other is not, the trump suit card wins regardless of rank.
    - If both cards have the same rank, the result is a draw.
    
    Args:
        trump_suit: The trump suit
        card1: Card string
        card2: Card string
        
    Returns:
        1 if the first card wins, -1 if the second card wins, and 0 for a draw.
    """
```

### Reworded

```python
def compare_cards(trump_suit: str, card1: str, card2: str) -> int:
    """
    This function evaluates two playing cards to decide which one is stronger according to a specified trump suit.
    Cards are denoted by their suit and rank (e.g., '8D', 'QS').
    The trump suit can be one of the four suits: Spades (S), Hearts (H), Diamonds (D), or Clubs (C).
    The comparison follows these rules:
    - When neither card belongs to the trump suit, the card with the higher rank is the winner.
    - When both cards are of the trump suit, the card with the higher rank is the winner.
    - If one card is of the trump suit and the other is not, the trump suit card is the winner, regardless of rank.
    - If both cards share the same rank, the result is a tie.

    Args:
        trump_suit: The trump suit
        card1: Card string
        card2: Card string

    Returns:
        1 if the first card is higher, -1 if the second card is higher, and 0 if they are equal.
    """
```

---

## Task 132

### Original

```python
def count_distribution_methods(M: int, N: int) -> int:
    """
    Question:
    You have M identical apples that need to be placed into N identical plates. You are allowed
    to have some plates empty. How many different ways are there to distribute the apples into the plates?
    5,1,1 and 1,5,1 are the same division method.

    Example:
    >>> count_distribution_methods(7, 3)
    8
    """
```

### Reworded

```python
def count_distribution_methods(M: int, N: int) -> int:
    """
    Question:
    Given M identical apples and N identical plates, determine the number of distinct ways to distribute the apples
    among the plates, where some plates may remain empty. The order of the plates does not matter, so distributions
    like 5,1,1 and 1,5,1 are considered the same.

    Example:
    >>> count_distribution_methods(7, 3)
    8
    """
```

---

## Task 135

### Original

```python
import math

def calculate_function_value(x: int) -> str:
    """
    Calculates the value of the function for a given input.

    Args:
        x (int): Input value for the function.

    Returns:
        A string with either the calculated function value rounded to 5 decimal places,
        or a notice that the input is not in the defined domain ("Not define").

    Function Definitions:
      - For 0 <= x < 10: y = math.cos(x + 3.0)
      - For 10 <= x < 20: y = (math.cos(x + 7.5)) ** 2
      - For 20 <= x < 30: y = (math.cos(x + 4.0)) ** 4

    >>> calculate_function_value(40)
    'Not define'
    """
```

### Reworded

```python
import math

def calculate_function_value(x: int) -> str:
    """
    Determines the function's output for a specified integer input.

    Args:
        x (int): The integer input to evaluate the function with.

    Returns:
        A string containing either the function's value rounded to 5 decimal places,
        or a message indicating the input is outside the function's domain ("Not define").

    Function Definitions:
      - When 0 <= x < 10: y = math.cos(x + 3.0)
      - When 10 <= x < 20: y = (math.cos(x + 7.5)) ** 2
      - When 20 <= x < 30: y = (math.cos(x + 4.0)) ** 4

    >>> calculate_function_value(40)
    'Not define'
    """
```

---

## Task 136

### Original

```python
def min_rounds_to_same_char(s: str) -> int:
    """
    Given a string consisting of lowercase English letters, this function
    calculates the minimum number of rounds needed to modify the string so
    that all of its characters are the same. In each round, you can change
    one character to another character.

    Examples:
        >>> min_rounds_to_same_char('aab')
        1
    """
```

### Reworded

```python
def min_rounds_to_same_char(s: str) -> int:
    """
    This function determines the smallest number of operations required to transform a given string
    of lowercase English letters into a string where every character is identical. Each operation
    allows you to replace a single character with any other lowercase English letter.

    Examples:
        >>> min_rounds_to_same_char('aab')
        1
    """
```

---

## Task 137

### Original

```python
from typing import List

def projection_area(grid: List[List[int]]) -> int:
    """
    Calculate the total area of projections on the xy, yz, and zx planes of a stack of cubes.
    Each value v = grid[i][j] represents a stack of v cubes at cell (i, j).
    The function returns the total area of all three projections.
    >>> projection_area([[1,2],[3,4]])
    17
    >>> projection_area([[2]])
    5
    """
```

### Reworded

```python
from typing import List

def projection_area(grid: List[List[int]]) -> int:
    """
    Given a 2D grid where each cell (i, j) contains a stack of grid[i][j] cubes, compute the combined area
    of the projections onto the xy, yz, and zx planes. The result is the sum of these three projection areas.
    >>> projection_area([[1,2],[3,4]])
    17
    >>> projection_area([[2]])
    5
    """
```

---

## Task 138

### Original

```python
from typing import List

def total_surface_area(grid: List[List[int]]) -> int:
    """
    Calculate the total surface area of irregular three-dimensional shapes formed by 1 x 1 x 1 cubes.
    The value v = grid[i][j] represents v cubes stacked at cell (i, j).
    The function returns the total surface area of these shapes, including the bottom area.
    >>> total_surface_area([[2]])
    10
    >>> total_surface_area([[1,2],[3,4]])
    34
    """
```

### Reworded

```python
from typing import List

def total_surface_area(grid: List[List[int]]) -> int:
    """
    Compute the total surface area of 3D structures made from 1x1x1 blocks, where each cell (i, j) in grid contains v stacked blocks.
    The result should include the entire surface area of these structures, accounting for the base area as well.
    >>> total_surface_area([[2]])
    10
    >>> total_surface_area([[1,2],[3,4]])
    34
    """
```

---

## Task 139

### Original

```python
from typing import List

def remaining_trees(road_length: int, regions: List[List[int]]) -> int:
    """
    Given the length of a road and a list of regions where trees need to be removed, 
    this function calculates the number of trees remaining on the road after the removal.
    Each region is represented by a pair of integers indicating the start and end points.
    The road is represented as a number line with trees at every integer point.
    The function returns the number of trees remaining after the removal.
    >>> remaining_trees(1000, [[200, 300], [400, 500], [600, 700]])
    698
    >>> remaining_trees(500, [[100, 200], [300, 400]])
    299
    """
```

### Reworded

```python
from typing import List

def remaining_trees(road_length: int, regions: List[List[int]]) -> int:
    """
    This function computes the trees left on a road after certain sections have been cleared.
    The road is a straight path of given length with trees planted at each integer position.
    The input consists of multiple intervals, where each interval specifies a segment of the road
    that must be cleared of trees. Each interval is defined by its starting and ending points.
    The task is to determine how many trees remain after all specified intervals have been processed.
    >>> remaining_trees(1000, [[200, 300], [400, 500], [600, 700]])
    698
    >>> remaining_trees(500, [[100, 200], [300, 400]])
    299
    """
```

---

## Task 141

### Original

```python
def base_addition(base: int, num1: str, num2: str) -> str:
    """
    Adds two numbers in a specified base (ranging from 2 to 36). 
    The numbers are provided as strings and the function returns their sum as a string in the same base.

    Args:
        base: An integer specifying the base (between 2 and 36).
        num1: A string representing the first number in the specified base.
        num2: A string representing the second number in the specified base.

    Returns:
        A string representing the sum of num1 and num2 in the specified base.

    Examples:
        >>> base_addition(2, '1010', '1101')
        '10111'
        >>> base_addition(16, '1A3', 'F2')
        '295'
        >>> base_addition(10, '123', '456')
        '579'
    """
```

### Reworded

```python
def base_addition(base: int, num1: str, num2: str) -> str:
    """
    This function performs addition of two numbers given as strings in a specified base (from 2 to 36) and returns the result as a string in the same base.

    Args:
        base: An integer representing the base (must be between 2 and 36 inclusive).
        num1: A string containing the first number, formatted in the specified base.
        num2: A string containing the second number, formatted in the specified base.

    Returns:
        A string that is the sum of num1 and num2, represented in the original base.

    Examples:
        >>> base_addition(2, '1010', '1101')
        '10111'
        >>> base_addition(16, '1A3', 'F2')
        '295'
        >>> base_addition(10, '123', '456')
        '579'
    """
```

---

## Task 143

### Original

```python
def my_atoi(s: str) -> int:
    """
    Converts a string to a 32-bit signed integer.

    The function first discards as many whitespace characters as necessary until the first non-whitespace character is found.
    Then, starting from this character, takes an optional initial plus or minus sign followed by as many numerical digits as possible,
    and interprets them as a numerical value.

    Examples
    --------
    >>> my_atoi("42")
    42

    >>> my_atoi(" -42")
    -42

    >>> my_atoi("4193 with words")
    4193
    """
```

### Reworded

```python
def my_atoi(s: str) -> int:
    """
    Implements a string to 32-bit signed integer conversion.

    The function skips any leading whitespace in the string until encountering the first non-whitespace character.
    It then processes an optional sign (either '+' or '-') and all subsequent digits, converting them into an integer value.

    Examples
    --------
    >>> my_atoi("42")
    42

    >>> my_atoi(" -42")
    -42

    >>> my_atoi("4193 with words")
    4193
    """
```

---

## Task 144

### Original

```python
from typing import List

def find_concatenated_substrings(s: str, words: List[str]) -> List[int]:
    """
    Finds starting indices of all substrings in a given string that are concatenations
    of all strings in a list, where all strings in the list have the same length.

    Given a string s and a list of strings words, where all strings in words have the same length,
    this function returns all starting indices of substrings in s that are concatenations of all strings
    in words in any order.

    Examples
    --------
    >>> find_concatenated_substrings("barfoothefoobarman", ["foo","bar"])
    [0, 9]

    >>> find_concatenated_substrings("wordgoodgoodgoodbestword", ["word","good","best","word"])
    []
    """
```

### Reworded

```python
from typing import List

def find_concatenated_substrings(s: str, words: List[str]) -> List[int]:
    """
    Identifies the positions where substrings in a string match concatenated versions of all words in a list,
    assuming every word in the list shares the same length.

    For a string s and a list of words where each word has identical length, this function locates
    and returns the starting positions of all substrings in s that can be formed by joining all words
    from the list in any sequence.

    Examples
    --------
    >>> find_concatenated_substrings("barfoothefoobarman", ["foo","bar"])
    [0, 9]

    >>> find_concatenated_substrings("wordgoodgoodgoodbestword", ["word","good","best","word"])
    []
    """
```

---

## Task 145

### Original

```python
from typing import List

def get_minesweeper_grid(n: int, m: int, grid: List[str]) -> List[str]:
    """
    Generates a Minesweeper grid based on given mine locations. In the input grid, '*' represents a mine and '?' represents a safe cell. 
    The output grid replaces '?' with the number of mines adjacent to that cell (including diagonals).

    Example:
    >>> get_minesweeper_grid(3, 3, ["*??", "???", "?*?"])
    ['*10', '221', '1*1']

    >>> get_minesweeper_grid(2, 3, ["?*?", "*??"])
    ['2*1', '*21']
    """
```

### Reworded

```python
from typing import List

def get_minesweeper_grid(n: int, m: int, grid: List[str]) -> List[str]:
    """
    Creates a Minesweeper board from a given input where '*' denotes a mine and '?' denotes a safe space. For each '?' in the input,
    the output grid will show the count of adjacent mines (including diagonally adjacent ones) as a number. The input grid dimensions
    are specified by n (rows) and m (columns).

    Example:
    >>> get_minesweeper_grid(3, 3, ["*??", "???", "?*?"])
    ['*10', '221', '1*1']

    >>> get_minesweeper_grid(2, 3, ["?*?", "*??"])
    ['2*1', '*21']
    """
```

---

## Task 147

### Original

```python
from typing import List

def calculate_model_surface_area(n: int, m: int, grid: List[List[int]]) -> int:
    """
    Calculate the total surface area of a city model based on a grid of buildings.
    Each building in the grid is represented by its height (number of 1x1x1 cubes).

    Parameters:
    n (int): The number of rows in the grid.
    m (int): The number of columns in the grid.
    grid (List[List[int]]): A 2D list representing the grid of buildings, where each value is the height of the building.

    Returns:
    int: The total surface area of the city model.

    Examples:
    >>> calculate_model_surface_area(3, 3, [[1,1,1], [2,1,2], [1,1,1]])
    38

    >>> calculate_model_surface_area(2, 2, [[1,0], [0,1]])
    12
    """
```

### Reworded

```python
from typing import List

def calculate_model_surface_area(n: int, m: int, grid: List[List[int]]) -> int:
    """
    Compute the surface area of a city model constructed from a grid of buildings.
    The grid contains buildings, each defined by its height in units of 1x1x1 cubes.

    Parameters:
    n (int): The number of rows in the grid.
    m (int): The number of columns in the grid.
    grid (List[List[int]]): A 2D list where each element indicates the height of a building at that position.

    Returns:
    int: The total surface area of the entire city model.

    Examples:
    >>> calculate_model_surface_area(3, 3, [[1,1,1], [2,1,2], [1,1,1]])
    38

    >>> calculate_model_surface_area(2, 2, [[1,0], [0,1]])
    12
    """
```

---

## Task 148

### Original

```python
from typing import List

def calculate_water_collection_time(n: int, m: int, water_amounts: List[int]) -> int:
    """
    Calculates the total time taken for all students to collect water from a set number of taps.

    Parameters:
    n (int): The number of students.
    m (int): The number of taps.
    water_amounts (List[int]): A list representing the amount of water each student needs to collect.

    Returns:
    int: The total time taken for all students to collect their water.

    Example:
    >>> calculate_water_collection_time(4, 2, [3, 3, 4, 4])
    7
    (Explanation: In the first 2 seconds, two students start collecting water. After 3 seconds, the first two students finish and the next two start. Total time = 3 + 4 = 7 seconds)

    >>> calculate_water_collection_time(3, 1, [2, 3, 4])
    9
    (Explanation: Only one tap is available, so students collect water one after another. Total time = 2 + 3 + 4 = 9 seconds)
    """
```

### Reworded

```python
from typing import List

def calculate_water_collection_time(n: int, m: int, water_amounts: List[int]) -> int:
    """
    Determines the total duration required for all students to gather water using a specific number of taps.

    Parameters:
    n (int): The count of students needing water.
    m (int): The count of available taps for water collection.
    water_amounts (List[int]): A list where each element indicates the water quantity a student must collect.

    Returns:
    int: The overall time needed for every student to finish collecting their required water.

    Example:
    >>> calculate_water_collection_time(4, 2, [3, 3, 4, 4])
    7
    (Explanation: In the first 2 seconds, two students start collecting water. After 3 seconds, the first two students finish and the next two start. Total time = 3 + 4 = 7 seconds)

    >>> calculate_water_collection_time(3, 1, [2, 3, 4])
    9
    (Explanation: Only one tap is available, so students collect water one after another. Total time = 2 + 3 + 4 = 9 seconds)
    """
```

---

## Task 149

### Original

```python
from typing import List

def get_special_primes(length: int) -> List[int]:
    """
    This function finds all special prime numbers of a given length. A special prime is defined as a number where each right-truncated version is also a prime. For example, 2339 is a special prime of length 4 because 2339, 233, 23, and 2 are all primes.

    Parameters:
    - length (int): The length of the special prime numbers to find.

    Returns:
    List[int]: A list of special prime numbers of the specified length.

    Example:
    >>> get_special_primes(2)
    [23, 29, 31, 37, 53, 59, 71, 73, 79]
    # Returns all 2-digit special prime numbers.
    """
```

### Reworded

```python
from typing import List

def get_special_primes(length: int) -> List[int]:
    """
    This function identifies all prime numbers of a specified length that maintain their primality when progressively truncated from the right. Such primes, called special primes, require that every truncated version of the number (starting from the original and removing digits one by one from the right) must also be a prime. For instance, 2339 is a 4-digit special prime because 2339, 233, 23, and 2 are all primes.

    Parameters:
    - length (int): The length of the special prime numbers to find.

    Returns:
    List[int]: A list of special prime numbers of the specified length.

    Example:
    >>> get_special_primes(2)
    [23, 29, 31, 37, 53, 59, 71, 73, 79]
    # Returns all 2-digit special prime numbers.
    """
```

---

## Task 150

### Original

```python
def optimize_seating(M: int, N: int, K: int, L: int, D: int, chatting_pairs: list) -> tuple[str, str]:
    """
    Optimize the placement of aisles in a classroom to minimize the amount of chatting between students.

    Args:
        M (int): The number of rows in the classroom.
        N (int): The number of columns in the classroom.
        K (int): The number of horizontal aisles to add.
        L (int): The number of vertical aisles to add.
        D (int): The number of chatting pairs in the classroom.
        chatting_pairs (list of tuples): A list of tuples, each containing the positions (Xi, Yi) and (Pi, Qi) of a chatting pair.

    Returns:
        tuple[str, str]: Two space-separated strings representing the optimal row and column indices for the aisles.

    The function works by counting the number of chatting pairs that can be separated by adding an aisle in each possible position.
    It then selects the most effective positions for aisles, aiming to separate as many chatting pairs as possible.

    Examples:
        >>> optimize_seating(4, 5, 1, 2, 3, [(4, 2, 4, 3), (2, 3, 3, 3), (2, 5, 2, 4)])
        ('2', '2 4')
        >>> optimize_seating(3, 3, 1, 1, 2, [(1, 2, 1, 3), (2, 1, 3, 1)])
        ('2', '2')
    """
```

### Reworded

```python
def optimize_seating(M: int, N: int, K: int, L: int, D: int, chatting_pairs: list) -> tuple[str, str]:
    """
    This function determines the best locations to place aisles in a classroom to reduce student chatting.

    Args:
        M (int): The number of rows in the classroom.
        N (int): The number of columns in the classroom.
        K (int): The number of horizontal aisles to add.
        L (int): The number of vertical aisles to add.
        D (int): The number of chatting pairs in the classroom.
        chatting_pairs (list of tuples): A list of tuples, each containing the positions (Xi, Yi) and (Pi, Qi) of a chatting pair.

    Returns:
        tuple[str, str]: Two space-separated strings representing the optimal row and column indices for the aisles.

    The function operates by calculating how many chatting pairs would be separated by placing an aisle at each possible location.
    It then chooses the most beneficial positions for aisles to disrupt as many chatting pairs as possible.

    Examples:
        >>> optimize_seating(4, 5, 1, 2, 3, [(4, 2, 4, 3), (2, 3, 3, 3), (2, 5, 2, 4)])
        ('2', '2 4')
        >>> optimize_seating(3, 3, 1, 1, 2, [(1, 2, 1, 3), (2, 1, 3, 1)])
        ('2', '2')
    """
```

---

## Task 151

### Original

```python
from typing import List

def polynomial_to_string(n: int, coeffs: List[int]) -> str:
    """
    Converts a list of polynomial coefficients into a formatted string representation.

    The function takes in the highest degree `n` of the polynomial and a list of coefficients `coeffs`,
    which are ordered from the highest degree term to the constant term. It returns a string that
    represents the polynomial with the following rules:
    - Terms with a coefficient of zero are omitted.
    - The sign of each term is determined (+ for positive, - for negative), with no leading '+' for the first term.
    - The absolute value of the coefficient is shown unless it's 1 and the term includes the variable `x`.
    - The variable part is formatted based on its degree; `x^degree` for degree > 1, `x` for degree 1, and
      nothing for degree 0 (constant term).
    - Terms are joined without additional spaces, starting with the highest degree term.

    Args:
        n (int): The highest degree of the polynomial.
        coeffs (List[int]): A list of coefficients, starting with the coefficient of the highest degree term.

    Returns:
        str: The string representation of the polynomial.

    Examples:
        >>> polynomial_to_string(5, [100, -1, 1, -3, 0, 10])
        '100x^5-x^4+x^3-3x^2+10'

        >>> polynomial_to_string(3, [-50, 0, 0, 1])
        '-50x^3+1'
    """
```

### Reworded

```python
from typing import List

def polynomial_to_string(n: int, coeffs: List[int]) -> str:
    """
    This function transforms a polynomial's coefficients into a properly formatted string.

    It accepts the polynomial's maximum degree `n` and a list of coefficients `coeffs`, ordered from the highest degree to the constant term. The output string follows these guidelines:
    - Any term with a zero coefficient is excluded.
    - Each term's sign is indicated (+ for positive, - for negative), with no leading '+' for the first term.
    - The coefficient's absolute value is displayed unless it's 1 and the term includes the variable `x`.
    - The variable part is formatted based on its degree: `x^degree` for degrees greater than 1, `x` for degree 1, and nothing for degree 0 (constant term).
    - Terms are concatenated without spaces, starting from the highest degree term.

    Args:
        n (int): The highest degree of the polynomial.
        coeffs (List[int]): A list of coefficients, starting with the coefficient of the highest degree term.

    Returns:
        str: The string representation of the polynomial.

    Examples:
        >>> polynomial_to_string(5, [100, -1, 1, -3, 0, 10])
        '100x^5-x^4+x^3-3x^2+10'

        >>> polynomial_to_string(3, [-50, 0, 0, 1])
        '-50x^3+1'
    """
```

---

## Task 153

### Original

```python
from collections import deque
from typing import List, Tuple, Union

def string_transformation(A: str, B: str, rules: List[Tuple[str, str]]) -> Union[int, str]:
    """
    Perform string transformation from A to B using a set of transformation rules.

    This function takes an initial string A and a target string B, along with a list
    of transformation rules, and attempts to transform A into B using the rules.
    A Breadth-First Search (BFS) algorithm is used to explore the possible transformations
    up to a maximum of 10 steps. If A can be transformed into B within 10 steps, the function
    returns the minimum number of steps required. If it's not possible, the function returns
    "NO ANSWER!".

    Parameters:
    A (str): The initial string to be transformed.
    B (str): The target string to be achieved.
    rules (list of tuples): A list of transformation rules, where each rule is a tuple
                            containing the source substring (to be replaced) and the
                            target substring (to replace with).

    Returns:
    Union[int, str]: The minimum number of transformation steps if possible, otherwise "NO ANSWER!".

    Examples:
    >>> string_transformation("abcd", "xyz", [("abc", "xu"), ("ud", "y"), ("y", "yz")])
    3
    >>> string_transformation("aaa", "bbbb", [("a", "b"), ("aa", "bb"), ("aaa", "bbb")])
    'NO ANSWER!'
    """
```

### Reworded

```python
from collections import deque
from typing import List, Tuple, Union

def string_transformation(A: str, B: str, rules: List[Tuple[str, str]]) -> Union[int, str]:
    """
    Transform string A into string B by applying a series of rules with BFS.

    Given strings A and B along with transformation rules, this function uses BFS to find
    the shortest path from A to B by applying rules up to 10 times. If a path exists within
    these steps, the function returns the count of steps. Otherwise, it outputs "NO ANSWER!".

    Parameters:
    A (str): The starting string for transformation.
    B (str): The desired string to reach.
    rules (list of tuples): Each tuple in the list specifies a replacement operation, where
                            the first element is the substring to find and the second is the
                            substring to use as a replacement.

    Returns:
    Union[int, str]: The least number of steps to transform A to B if achievable, or "NO ANSWER!"
                    if not possible within the limits.

    Examples:
    >>> string_transformation("abcd", "xyz", [("abc", "xu"), ("ud", "y"), ("y", "yz")])
    3
    >>> string_transformation("aaa", "bbbb", [("a", "b"), ("aa", "bb"), ("aaa", "bbb")])
    'NO ANSWER!'
    """
```

---

## Task 154

### Original

```python
from collections import deque
from typing import List, Tuple

def generate_numbers(n: int, rules: List[Tuple[int, int]]) -> int:
    """
    Generate all unique numbers from the given number by applying transformation rules.

    Each rule allows a single digit to be transformed into another. A breadth-first search
    (BFS) is used to explore all possible transformations. The function returns the count
    of unique numbers that can be generated from the original number, including the number itself.

    Args:
    - n (int): The original integer number to transform.
    - rules (list of tuples): A list of transformation rules, where each rule is represented
                              as a tuple (x, y) indicating that digit x can be transformed into y.

    Returns:
    - int: The total count of unique numbers that can be generated.

    Examples:
    >>> generate_numbers(234, [(2, 5), (3, 6)])
    4
    >>> generate_numbers(100, [(1, 9)])
    2
    """
```

### Reworded

```python
from collections import deque
from typing import List, Tuple

def generate_numbers(n: int, rules: List[Tuple[int, int]]) -> int:
    """
    This function creates all distinct numbers by modifying the input number through specified digit transformations.

    The transformations follow given rules where each rule (x, y) allows replacing digit x with digit y. The process uses
    breadth-first search (BFS) to explore all possible transformations. The result is the count of all unique numbers
    generated, which includes the original number itself.

    Args:
    - n (int): The starting integer that will be transformed.
    - rules (list of tuples): A collection of transformation rules, with each rule as a pair (x, y) showing that digit x
                              can be changed to digit y.

    Returns:
    - int: The total number of unique numbers produced from the transformations.

    Examples:
    >>> generate_numbers(234, [(2, 5), (3, 6)])
    4
    >>> generate_numbers(100, [(1, 9)])
    2
    """
```

---

## Task 156

### Original

```python
def vigenere_decrypt(key: str, ciphertext: str) -> str:
    """
    Decrypts a ciphertext encrypted with the Vigenère cipher using the provided key.

    The Vigenère cipher is a method of encrypting alphabetic text by using a series of
    Caesar ciphers based on the letters of a keyword. This function reverses the process
    to recover the original plaintext from the ciphertext.

    Args:
        key (str): The encryption key used to encrypt the original plaintext.
                   This key should consist only of alphabetic characters.
        ciphertext (str): The encrypted text that needs to be decrypted.
                          The ciphertext should consist only of alphabetic characters.

    Returns:
        str: The decrypted plaintext corresponding to the input ciphertext.

    Examples:
        >>> vigenere_decrypt("CompleteVictory", "Yvqgpxaimmklongnzfwpvxmniytm")
        'Wherethereisawillthereisaway'

        >>> vigenere_decrypt("ABC", "DEF")
        'DDD'
    """
```

### Reworded

```python
def vigenere_decrypt(key: str, ciphertext: str) -> str:
    """
    This function decodes a message that was encrypted using the Vigenère cipher, utilizing the given key.

    The Vigenère cipher operates by applying a sequence of Caesar cipher shifts based on each letter of a keyword. This function performs the reverse operation to obtain the original message from the encrypted text.

    Args:
        key (str): The encryption key that was used to encode the original message.
                   Only alphabetic characters should be present in this key.
        ciphertext (str): The encrypted message to be decoded.
                          This text should contain only alphabetic characters.

    Returns:
        str: The original message that was decrypted from the ciphertext.

    Examples:
        >>> vigenere_decrypt("CompleteVictory", "Yvqgpxaimmklongnzfwpvxmniytm")
        'Wherethereisawillthereisaway'

        >>> vigenere_decrypt("ABC", "DEF")
        'DDD'
    """
```

---

## Task 159

### Original

```python
from typing import List

def maximize_shortest_hop(L: int, N: int, M: int, distances: List[int]) -> int:
    """
    This function `maximize_shortest_hop` is designed to determine the maximum possible minimum distance for a series of hops across a river, given a set of stones and the option to remove some of them. The river has stones placed at various distances from the start, and the goal is to ensure that the smallest hop distance between any two stones (including start and end) is as large as possible after removing up to M stones.

    Args:
        L: The total length of the river (an integer).
        N: The number of stones in the river (an integer).
        M: The maximum number of stones that can be removed (an integer).
        distances: A list of integers representing the distances of each stone from the start.

    Returns:
        An integer representing the longest possible minimum distance between any two stones after removing up to M stones.

    Examples:
        >>> maximize_shortest_hop(25, 5, 2, [2, 11, 14, 17, 21])
        4
    """
```

### Reworded

```python
from typing import List

def maximize_shortest_hop(L: int, N: int, M: int, distances: List[int]) -> int:
    """
    The `maximize_shortest_hop` function calculates the greatest possible smallest distance between consecutive stones in a river after optionally removing up to M stones. The river's length is L, and stones are positioned at specific distances from the starting point. The task involves selecting a subset of stones (by removing at most M stones) to maximize the minimum gap between any two adjacent stones in the remaining sequence, which includes the start and end points.

    Args:
        L: The total length of the river (an integer).
        N: The number of stones in the river (an integer).
        M: The maximum number of stones that can be removed (an integer).
        distances: A list of integers representing the distances of each stone from the start.

    Returns:
        An integer representing the longest possible minimum distance between any two stones after removing up to M stones.

    Examples:
        >>> maximize_shortest_hop(25, 5, 2, [2, 11, 14, 17, 21])
        4
    """
```

---

## Task 160

### Original

```python
from typing import List

def count_chess_placements(n: int, k: int, board: List[List[str]]) -> int:
    """
    Calculates the total number of ways to place 'k' chess pieces on a given 'n x n' board in such a way that no two pieces are in the same row or column. The board is represented as a list of lists of characters, where '#' indicates a part of the chessboard and '.' indicates an empty space. The function returns the total number of placement configurations.

    Examples:
    >>> count_chess_placements(2, 1, [['#', '.',], ['.', '#']])
    2
    """
```

### Reworded

```python
from typing import List

def count_chess_placements(n: int, k: int, board: List[List[str]]) -> int:
    """
    Given an 'n x n' chessboard represented as a list of lists with '#' for occupied spaces and '.' for empty spaces, this function determines how many ways 'k' chess pieces can be placed without any two pieces sharing the same row or column.

    The solution counts all valid configurations where each piece occupies a distinct row and column, and only '.' positions are considered for placement. The output is the total number of such valid arrangements.

    Examples:
    >>> count_chess_placements(2, 1, [['#', '.',], ['.', '#']])
    2
    """
```

---

## Task 161

### Original

```python
def knight_tour_paths(n: int, m: int, sta_x: int, sta_y: int) -> int:
    """
    This function calculates the number of ways a knight (马) in Chinese chess can traverse a given n x m chessboard, starting from position (x, y), without revisiting any point. The knight moves in an "L" shape, similar to the knight in international chess.

    The function takes four arguments: n (number of rows), m (number of columns), and the starting coordinates x and y (1-indexed). The function returns the total number of unique paths the knight can take to cover every point on the board exactly once.

    Examples:
    >>> knight_tour_paths(5, 4, 1, 1)
    32
    >>> knight_tour_paths(3, 3, 1, 1)
    0
    """
```

### Reworded

```python
def knight_tour_paths(n: int, m: int, sta_x: int, sta_y: int) -> int:
    """
    Counts the distinct paths a Chinese chess knight can follow on an n x m grid, beginning at (x, y) without revisiting any cell. The knight's movement follows an "L" pattern, akin to the international chess knight.

    The function accepts four parameters: n (rows), m (columns), and the starting coordinates x and y (1-based). It outputs the total number of unique closed tours where the knight visits every square exactly once.

    Examples:
    >>> knight_tour_paths(5, 4, 1, 1)
    32
    >>> knight_tour_paths(3, 3, 1, 1)
    0
    """
```

---

## Task 162

### Original

```python
from typing import List

def max_scenic_views(n: int, altitudes: List[int]) -> int:
    """
    Determines the maximum number of scenic spots that can be visited under certain conditions.

    Given n as the number of scenic spots and a list altitudes representing the altitude of each spot, 
    the function returns the maximum number of spots that can be visited. The rules are:

    - The spots must be visited in increasing order of their indices (i.e., visit a spot with a higher index than the previous).
    - Consecutive spots with the same altitude cannot be visited.
    - Once the descent starts (visiting a spot at a lower altitude), it's not allowed to go back up.

    Examples:
    >>> max_scenic_views(8, [186, 186, 150, 200, 160, 130, 197, 220])
    4
    """
```

### Reworded

```python
from typing import List

def max_scenic_views(n: int, altitudes: List[int]) -> int:
    """
    Computes the highest count of scenic locations that can be traversed following specific guidelines.

    With n scenic locations and a list altitudes showing each location's elevation, the function outputs the maximum number of locations that can be accessed. The conditions are:

    - Locations must be visited in ascending order of their indices (each subsequent location must have a higher index than the previous).
    - Adjacent locations with identical altitudes cannot be included in the visit.
    - After starting a descent (moving to a location with a lower altitude), ascending to a higher altitude is prohibited.

    Examples:
    >>> max_scenic_views(8, [186, 186, 150, 200, 160, 130, 197, 220])
    4
    """
```

---

## Task 163

### Original

```python
from typing import List

def minimum_cost_path(grid: List[List[int]]) -> int:
    """
    Calculates the minimum cost needed for a merchant to traverse from the top-left corner to the bottom-right corner of an N×N square grid within (2N-1) time units, where each cell of the grid has a specific cost associated with passing through it. The merchant can only move left, right, up, or down, but cannot move diagonally or leave the grid.

    The function accepts a 2D list 'grid' where each element represents the cost of traversing that cell.

    Examples:
    >>> minimum_cost_path([[1, 2, 6, 10, 20], [4, 5, 8, 11, 23], [6, 7, 9, 12, 25], [8, 15, 18, 19, 29], [10, 17, 20, 21, 33]])
    109
    """
```

### Reworded

```python
from typing import List

def minimum_cost_path(grid: List[List[int]]) -> int:
    """
    This function determines the least expensive route for a merchant moving from the grid's top-left corner to its bottom-right corner in an N×N grid, constrained to (2N-1) time units. Each cell in the grid has a traversal cost, and the merchant can only move in four directions: left, right, up, or down, without diagonal movement or exiting the grid.

    The input is a 2D list 'grid' where each value indicates the cost of passing through that specific cell.

    Examples:
    >>> minimum_cost_path([[1, 2, 6, 10, 20], [4, 5, 8, 11, 23], [6, 7, 9, 12, 25], [8, 15, 18, 19, 29], [10, 17, 20, 21, 33]])
    109
    """
```

---

## Task 165

### Original

```python
from typing import List

def maximum_profit(price_sequence: List[int]) -> int:
    """
    This function, maximum_profit, calculates the maximum profit that can be obtained by buying and selling a stock at most twice. The input is a list representing the stock prices over a number of days.
    The function returns the maximum profit that can be achieved under the constraint that the second buy can only happen after the first sell.
    The stock can be bought and sold on the same day.

    Examples:
    >>> maximum_profit([5, 14, -2, 4, 9, 3, 17])
    28
    >>> maximum_profit([6, 8, 7, 4, 1, -2])
    2
    >>> maximum_profit([18, 9, 5, 2])
    0
    """
```

### Reworded

```python
from typing import List

def maximum_profit(price_sequence: List[int]) -> int:
    """
    Given a sequence of daily stock prices, this function determines the highest possible profit from conducting at most two trades. Each trade involves buying and then selling the stock, with the second purchase allowed only after the first sale has been completed. Transactions can be executed on the same day.

    Examples:
    >>> maximum_profit([5, 14, -2, 4, 9, 3, 17])
    28
    >>> maximum_profit([6, 8, 7, 4, 1, -2])
    2
    >>> maximum_profit([18, 9, 5, 2])
    0
    """
```

---

## Task 166

### Original

```python
from typing import List

def last_stone_weight(stones: List[int]) -> int:
    """Given a list of stone weights (each weight is a positive integer), this function simulates a process
    where in each round, the two heaviest stones are smashed together. The possible outcomes are:
    - If x == y (both stones have the same weight), both stones are completely smashed;
    - If x != y (stones have different weights), the stone with weight x is completely smashed, and
      the stone with weight y has a new weight of y-x.
    The process is repeated until at most one stone remains. The function returns the weight of this remaining
    stone, or 0 if no stones are left.

    Examples:
    >>> last_stone_weight([2, 7, 4, 1, 8, 1])
    1
    >>> last_stone_weight([10])
    10
    """
```

### Reworded

```python
from typing import List

def last_stone_weight(stones: List[int]) -> int:
    """This function processes a list of positive integer stone weights by repeatedly selecting the two heaviest stones in each iteration. The following rules apply during each smashing:
    - When the two stones have equal weights (x == y), both are destroyed;
    - When the weights differ (x != y), the heavier stone (y) is reduced by the lighter stone's weight (x), while the lighter stone is destroyed.
    The process continues until either one stone remains or all stones are eliminated. The function returns the weight of the last remaining stone, or 0 if no stones are left after processing.

    Examples:
    >>> last_stone_weight([2, 7, 4, 1, 8, 1])
    1
    >>> last_stone_weight([10])
    10
    """
```

---

## Task 167

### Original

```python
from typing import List

def sum_of_words_you_know(words: List[str], chars: str) -> int:
    """
    Given a list of words 'words' and a string 'chars', representing a character set,
    this function calculates the sum of the lengths of the words in 'words' that can be
    formed using the letters in 'chars'. Each letter in 'chars' can only be used once
    per word.

    Examples:
    >>> sum_of_words_you_know(["cat", "bt", "hat", "tree"], "atach")
    6
    >>> sum_of_words_you_know(["hello", "world", "leetcode"], "welldonehoneyr")
    10
    """
```

### Reworded

```python
from typing import List

def sum_of_words_you_know(words: List[str], chars: str) -> int:
    """
    This function takes a list of words and a string of characters, then returns the
    total length of all words from the list that can be constructed using the
    characters provided, with each character usable only once per word.

    Examples:
    >>> sum_of_words_you_know(["cat", "bt", "hat", "tree"], "atach")
    6
    >>> sum_of_words_you_know(["hello", "world", "leetcode"], "welldonehoneyr")
    10
    """
```

---

## Task 168

### Original

```python
from typing import List

def shortest_distance_in_bus_route(distance: List[int], start: int, destination: int) -> int:
    """
    Given a circular bus route with 'n' stations numbered from 0 to n - 1, and a list 'distance' where
    distance[i] represents the distance between station i and station (i + 1) % n, this function
    returns the shortest distance between a start station and a destination station on the route.
    The bus can travel in both clockwise and counterclockwise directions.

    Examples:
    >>> shortest_distance_in_bus_route([1, 2, 3, 4], 0, 3)
    4
    >>> shortest_distance_in_bus_route([1, 2, 3, 4], 0, 2)
    3
    """
```

### Reworded

```python
from typing import List

def shortest_distance_in_bus_route(distance: List[int], start: int, destination: int) -> int:
    """
    This function calculates the minimal distance between two stations on a circular bus route consisting of 'n' stations labeled from 0 to n - 1. The 'distance' list contains values where each distance[i] indicates the distance from station i to station (i + 1) % n. The bus can move in either the clockwise or counterclockwise direction to find the shortest path between the given start and destination stations.

    Examples:
    >>> shortest_distance_in_bus_route([1, 2, 3, 4], 0, 3)
    4
    >>> shortest_distance_in_bus_route([1, 2, 3, 4], 0, 2)
    3
    """
```

---

## Task 170

### Original

```python
def count_hehe(matrix: list[list[str]]) -> int:
    """Counts the number of occurrences of the string "hehe" in a given 2D matrix of characters.
    The string "hehe" can appear horizontally, vertically, or diagonally in any direction.

    Args:
        matrix (list of lists): A 2D matrix represented as a list of lists, each sublist representing a row of characters.

    Returns:
        int: The number of times "hehe" appears in the matrix.

    Examples:
    >>> count_hehe([["h", "e", "h", "e", "h"], ["e", "h", "e", "h", "e"], ["h", "e", "h", "e", "h"], ["e", "h", "e", "h", "e"], ["h", "e", "h", "e", "h"]])
    10
    >>> count_hehe([["h", "e", "l", "l", "o"], ["e", "h", "e", "h", "e"], ["h", "e", "l", "l", "o"]])
    1
    """
```

### Reworded

```python
def count_hehe(matrix: list[list[str]]) -> int:
    """Determines how many times the sequence "hehe" is found within a 2D matrix of strings, considering all possible directions: horizontal, vertical, and diagonal (in any direction).

    Args:
        matrix (list of lists): A 2D matrix represented as a list of lists, each sublist representing a row of characters.

    Returns:
        int: The total count of "hehe" sequences present in the matrix.

    Examples:
    >>> count_hehe([["h", "e", "h", "e", "h"], ["e", "h", "e", "h", "e"], ["h", "e", "h", "e", "h"], ["e", "h", "e", "h", "e"], ["h", "e", "h", "e", "h"]])
    10
    >>> count_hehe([["h", "e", "l", "l", "o"], ["e", "h", "e", "h", "e"], ["h", "e", "l", "l", "o"]])
    1
    """
```

---

## Task 172

### Original

```python
import re
from typing import List, Union

def find_word_and_count(word: str, text: str) -> Union[List[int], int]:
    """This function searches for a given word in a text, counting its occurrences and finding the position of its first appearance.
    The search is case-insensitive and looks for complete word matches only.
    If the word is not found, the function returns -1. Otherwise, it returns a list containing the count of occurrences and the position of the first occurrence.

    Examples:
    >>> find_word_and_count("To", "to be or not to be is a question")
    [2, 0]
    >>> find_word_and_count("to", "Did the Ottoman Empire lose its power at that time")
    -1
    """
```

### Reworded

```python
import re
from typing import List, Union

def find_word_and_count(word: str, text: str) -> Union[List[int], int]:
    """This function locates a specified word within a text, tracking how many times it appears and noting where it first appears.
    The search ignores letter case and only matches whole words. When the word isn't present, the function returns -1.
    If found, it provides a list with the occurrence count and the index of the first match.

    Examples:
    >>> find_word_and_count("To", "to be or not to be is a question")
    [2, 0]
    >>> find_word_and_count("to", "Did the Ottoman Empire lose its power at that time")
    -1
    """
```

---

## Task 173

### Original

```python
def count_card_distributions(n: int, m: int, card_distribution: list[int]) -> int:
    """This function calculates the number of ways to distribute 'n' distinct cards among 'm' people,
    where each person gets a specific number of cards as per the 'card_distribution' list.
    The result is given modulo 10007.

    Examples:
    >>> count_card_distributions(5, 2, [3, 1])
    20
    >>> count_card_distributions(20, 19, [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
    8707
    """
```

### Reworded

```python
def count_card_distributions(n: int, m: int, card_distribution: list[int]) -> int:
    """This function determines how many distinct ways there are to assign 'n' unique cards to 'm' individuals,
    following the card counts specified in the 'card_distribution' list. The total count is returned modulo 10007.

    Examples:
    >>> count_card_distributions(5, 2, [3, 1])
    20
    >>> count_card_distributions(20, 19, [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
    8707
    """
```

---

## Task 174

### Original

```python
from typing import List, Tuple

def max_herb_value(T: int, M: int, herb_data: List[Tuple[int, int]]) -> int:
    """Calculate the maximum total value of herbs that can be collected within a given time constraint.
    Each herb has a time requirement and a value.

    Args:
        T: Total time available for collecting herbs.
        M: Number of herbs available.
        herb_data: List of tuples, each containing time to collect a herb and its value.

    Returns:
        Maximum total value of herbs that can be collected within the time constraint.

    Examples:
        >>> max_herb_value(10, 2, [(5, 10), (4, 7)])
        17
        >>> max_herb_value(10, 3, [(3, 6), (4, 7), (2, 4)])
        17
    """
```

### Reworded

```python
from typing import List, Tuple

def max_herb_value(T: int, M: int, herb_data: List[Tuple[int, int]]) -> int:
    """Determine the highest possible total value of herbs that can be gathered without exceeding the specified time limit.
    Each herb is associated with a time needed to collect it and a corresponding value.

    Args:
        T: The total amount of time permitted for herb collection.
        M: The count of available herbs.
        herb_data: A list of tuples where each tuple specifies the time required to collect a herb and its associated value.

    Returns:
        The maximum total value achievable by collecting herbs within the given time limit.

    Examples:
        >>> max_herb_value(10, 2, [(5, 10), (4, 7)])
        17
        >>> max_herb_value(10, 3, [(3, 6), (4, 7), (2, 4)])
        17
    """
```

---

## Task 178

### Original

```python
import heapq
from typing import List

def final_min_weight_fish(m: int, weights: List[int]) -> int:
    """
    Calculates the final minimum weight of fish in a simulated feeding game.
    In this game, there are 'n' fish, each with an initial weight given in the 'weights' list.
    The game proceeds for 'm' rounds. In each round, the lightest fish eats the second lightest,
    and its weight becomes the sum of both. The function returns the weight of the lightest fish
    after 'm' rounds.

    Arguments:
    m (int): The number of rounds the game will be played.
    weights (List[int]): A list representing the weights of each fish.

    Example:
    >>> final_min_weight_fish(1, [1, 2, 3])
    3
    >>> final_min_weight_fish(2, [4, 3, 2, 1])
    4
    """
```

### Reworded

```python
import heapq
from typing import List

def final_min_weight_fish(m: int, weights: List[int]) -> int:
    """
    Determines the lightest fish's weight after 'm' rounds of a feeding simulation.
    The simulation starts with 'n' fish, each having an initial weight specified in the 'weights' list.
    During each round, the two lightest fish are selected: the lightest one consumes the second lightest,
    and its weight increases by the second lightest's weight. The process repeats for 'm' rounds,
    and the function returns the weight of the lightest remaining fish.

    Arguments:
    m (int): The number of rounds the game will be played.
    weights (List[int]): A list representing the weights of each fish.

    Example:
    >>> final_min_weight_fish(1, [1, 2, 3])
    3
    >>> final_min_weight_fish(2, [4, 3, 2, 1])
    4
    """
```

---

## Task 179

### Original

```python
def count_prime_pairs(even_number: int) -> int:
    """
    Calculates the number of different prime pairs whose sum equals a given even number.

    The function accepts a single argument, even_number, which is an even number greater than 6 and less than 32767.
    It returns the count of distinct prime pairs whose sum equals the given even number.
    A prime pair is considered distinct if the primes in the pair are different, regardless of their order.

    Example:
    >>> count_prime_pairs(10)
    2 # (since 10 can be expressed as 3+7 and 5+5)
    >>> count_prime_pairs(14)
    2 # (since 14 can be expressed as 3+11 and 7+7)
    """
```

### Reworded

```python
def count_prime_pairs(even_number: int) -> int:
    """
    Determines how many unique prime pairs add up to a specified even number.

    This function takes an even_number parameter, which must be greater than 6 and less than 32767.
    It returns the number of distinct prime pairs (where order doesn't matter) that sum to this even_number.
    Prime pairs are considered distinct if they contain different prime numbers, even if the order is swapped.

    Example:
    >>> count_prime_pairs(10)
    2 # (since 10 can be expressed as 3+7 and 5+5)
    >>> count_prime_pairs(14)
    2 # (since 14 can be expressed as 3+11 and 7+7)
    """
```

---

## Task 180

### Original

```python
def find_longest_palindrome(s: str) -> int:
    """Finds the longest palindrome within a given string.

    The function takes a single argument, s, which is a string that may include letters, numbers, and symbols.
    It returns the length of the longest palindrome that can be found within the string.
    Palindromes are sequences that read the same backward as forward.
    Note: The function is case-sensitive and considers each character.

    Example:
    >>> find_longest_palindrome("ABBA")
    4
    >>> find_longest_palindrome("12ABBA")
    4
    >>> find_longest_palindrome("A")
    1
    >>> find_longest_palindrome("ABAKK")
    3
    >>> find_longest_palindrome("51233214")
    6
    >>> find_longest_palindrome("abaaab")
    5
    """
```

### Reworded

```python
def find_longest_palindrome(s: str) -> int:
    """Determines the length of the longest palindromic substring in a given string.

    This function accepts a string s containing various characters like letters, digits, and symbols.
    It identifies the longest sequence within this string that is a palindrome (reads the same forwards and backwards).
    The comparison is case-sensitive, treating uppercase and lowercase characters as distinct.
    The function then returns the length of this longest palindromic sequence.

    Example:
    >>> find_longest_palindrome("ABBA")
    4
    >>> find_longest_palindrome("12ABBA")
    4
    >>> find_longest_palindrome("A")
    1
    >>> find_longest_palindrome("ABAKK")
    3
    >>> find_longest_palindrome("51233214")
    6
    >>> find_longest_palindrome("abaaab")
    5
    """
```

---

## Task 181

### Original

```python
def sum_of_unique_chars_scores(s: str) -> int:
    """
    Calculates the sum of scores for all non-empty substrings of a given string, where the score of a substring is defined as the count of characters that appear exactly once in it.

    Arguments:
    - s: A string consisting of lowercase English letters.

    Returns:
    - An integer representing the total sum of scores for all non-empty substrings.

    Example:
    >>> sum_of_unique_chars_scores("abc")
    10 # (Scores: a=1, b=1, c=1, ab=2, bc=2, abc=3)
    >>> sum_of_unique_chars_scores("aab")
    6 # a=1, a=1, b=1, aa=0, ab=2, aab=1
    """
```

### Reworded

```python
def sum_of_unique_chars_scores(s: str) -> int:
    """
    Computes the total score by evaluating every possible non-empty substring of the input string, with each substring's score being the number of characters that occur only once within it.

    Arguments:
    - s: A string composed of lowercase English letters.

    Returns:
    - An integer that sums up the scores of all non-empty substrings.

    Example:
    >>> sum_of_unique_chars_scores("abc")
    10 # (Scores: a=1, b=1, c=1, ab=2, bc=2, abc=3)
    >>> sum_of_unique_chars_scores("aab")
    6 # a=1, a=1, b=1, aa=0, ab=2, aab=1
    """
```

---

## Task 182

### Original

```python
def max_lexicographic_string(encoded_sequence: str) -> str:
    """
    Converts a given sequence of numbers into the lexicographically largest possible string of uppercase English letters, where each letter corresponds to its position in the alphabet (A=1, B=2, ..., Z=26).

    The function interprets the sequence of numbers as either a single-digit or double-digit number (representing a letter) to maximize the lexicographic order of the resulting string.

    Arguments:
    - encoded_sequence: A string consisting of digits representing the encoded letter positions.

    Returns:
    - A string of uppercase English letters that represents the lexicographically largest possible interpretation of the encoded sequence.

    Examples:
    >>> max_lexicographic_string("123242526")
    'LCXYZ'
    >>> max_lexicographic_string("231819")
    'WRS'
    >>> max_lexicographic_string("102")
    'JB'
    """
```

### Reworded

```python
def max_lexicographic_string(encoded_sequence: str) -> str:
    """
    This function takes a string of digits and converts it into the lexicographically largest possible string of uppercase letters, where each letter's position in the alphabet (A=1, B=2, ..., Z=26) is determined by interpreting the digits as either single-digit or double-digit numbers to achieve the maximum lexicographic order.

    The input string consists of digits that are decoded into letters by treating them as either single-digit or double-digit numbers, ensuring the resulting string is as large as possible in lexicographic terms.

    Arguments:
    - encoded_sequence: A string made up of digits that encode letter positions.

    Returns:
    - The lexicographically largest string of uppercase letters derived from the encoded sequence.

    Examples:
    >>> max_lexicographic_string("123242526")
    'LCXYZ'
    >>> max_lexicographic_string("231819")
    'WRS'
    >>> max_lexicographic_string("102")
    'JB'
    """
```

---

## Task 186

### Original

```python
def is_jolly_jumper(sequence: list[int]) -> bool:
    """
    Determines if a sequence is a "Jolly Jumper". A sequence is considered a "Jolly Jumper" if the absolute differences between successive elements, when sorted, form a sequence of consecutive numbers starting from 1. For example, a sequence of [3, 1, 4, 2] is a Jolly Jumper because the absolute differences are 2, 3, 2, forming a consecutive sequence 1, 2, 3. A sequence with a single element is always a Jolly Jumper.

    Args:
        sequence: A list of integers, representing the sequence.

    Returns:
        A boolean value indicating whether the sequence is a Jolly Jumper.

    Examples:
        >>> is_jolly_jumper([1, 4, 2, 3])
        True
        >>> is_jolly_jumper([1, 3])
        False
        >>> is_jolly_jumper([5])
        True
    """
```

### Reworded

```python
def is_jolly_jumper(sequence: list[int]) -> bool:
    """
    Checks whether a given sequence qualifies as a "Jolly Jumper". This occurs when the sorted absolute differences between adjacent elements create a consecutive sequence of integers beginning at 1. For instance, the sequence [3, 1, 4, 2] qualifies because its absolute differences (2, 3, 2) form the consecutive sequence 1, 2, 3. Sequences with only one element are automatically considered Jolly Jumpers.

    Args:
        sequence: A list of integers, representing the sequence.

    Returns:
        A boolean value indicating whether the sequence is a Jolly Jumper.

    Examples:
        >>> is_jolly_jumper([1, 4, 2, 3])
        True
        >>> is_jolly_jumper([1, 3])
        False
        >>> is_jolly_jumper([5])
        True
    """
```

---

## Task 187

### Original

```python
def transform_password(input: str) -> str:
    """
    Transforms a given password according to a specific algorithm.

    The algorithm works as follows:
    - Lowercase letters are transformed to numbers based on the telephone keypad mapping (e.g., abc -> 2, def -> 3, ...).
    - Uppercase letters are first converted to lowercase and then shifted to the next letter in the alphabet (e.g., A -> b, Z -> a).
    - Numbers and other symbols remain unchanged.

    Arguments:
    - input: A string representing the password to be transformed. The password length does not exceed 100 characters.

    Returns:
    - A new string representing the transformed password.

    Examples:
    >>> transform_password("YUANzi1987")
    'zvbo941987'
    """
```

### Reworded

```python
def transform_password(input: str) -> str:
    """
    Converts a password string using a defined set of rules.

    The transformation follows these steps:
    - For lowercase letters, replace them with corresponding digits from a phone keypad (a, b, c -> 2, d, e, f -> 3, etc.).
    - For uppercase letters, change them to lowercase and then move to the subsequent letter in the alphabet (A becomes b, B becomes c, ..., Z becomes a).
    - Digits and special characters should stay as they are in the output.

    Parameters:
    - input: The password string to process, with a maximum length of 100 characters.

    Returns:
    - The transformed password as a new string.

    Examples:
    >>> transform_password("YUANzi1987")
    'zvbo941987'
    """
```

---

## Task 188

### Original

```python
def count_paths(n: int, m: int, horse_x: int, horse_y: int) -> int:
    """
    Calculates the number of paths a pawn can take to move from the origin (0, 0) to a given point (n, m) on a chessboard,
    avoiding the control points of a stationary horse located at (horse_x, horse_y).

    The pawn can only move either one step to the right or one step down at a time. The horse's control points include its 
    current position and all the points it can reach in one move. The pawn must avoid these control points.

    Arguments:
    - n: x-coordinate of the destination point, an integer not exceeding 15.
    - m: y-coordinate of the destination point, an integer not exceeding 15.
    - horse_x: x-coordinate of the horse's position, an integer.
    - horse_y: y-coordinate of the horse's position, an integer.

    Returns:
    - The total number of valid paths from (0, 0) to (n, m) avoiding the horse's control points.

    Examples:
    >>> count_paths(6, 6, 3, 3)
    6
    >>> count_paths(5, 5, 1, 1)
    10
    >>> count_paths(7, 7, 2, 2)
    0
    """
```

### Reworded

```python
def count_paths(n: int, m: int, horse_x: int, horse_y: int) -> int:
    """
    Determines how many distinct routes a pawn can follow from the starting position (0, 0) to a target location (n, m) on a chessboard,
    while steering clear of all positions that a horse can attack from its stationary position at (horse_x, horse_y).

    The pawn is restricted to moving either right or down by exactly one square in each step. The horse's attacking positions encompass its own position and every square it can reach in a single move. The pawn must navigate around these forbidden squares.

    Parameters:
    - n: The horizontal coordinate of the destination, limited to a maximum of 15.
    - m: The vertical coordinate of the destination, also not exceeding 15.
    - horse_x: The horizontal coordinate where the horse is placed.
    - horse_y: The vertical coordinate where the horse is placed.

    Returns:
    - The count of all permissible paths from (0, 0) to (n, m) that do not pass through any of the horse's attacking squares.

    Examples:
    >>> count_paths(6, 6, 3, 3)
    6
    >>> count_paths(5, 5, 1, 1)
    10
    >>> count_paths(7, 7, 2, 2)
    0
    """
```

---

## Task 189

### Original

```python
from typing import List

def max_prime_factor_in_list(numbers: List[int]) -> int:
    """
    Finds the number with the largest prime factor in a given list of numbers.

    The function iterates through each number in the list and calculates its largest prime factor. 
    It then compares these factors to find the number with the largest prime factor.

    Arguments:
    - numbers: A list of integers.

    Returns:
    - The number from the list that has the largest prime factor.

    Examples:
    >>> max_prime_factor_in_list([36, 38, 40, 42])
    38
    >>> max_prime_factor_in_list([10, 15, 21, 22])
    22
    >>> max_prime_factor_in_list([7, 11, 13, 19])
    19
    """
```

### Reworded

```python
from typing import List

def max_prime_factor_in_list(numbers: List[int]) -> int:
    """
    Determines which number in a provided list contains the highest prime factor.

    For every number in the list, the function identifies its largest prime factor, then selects the number whose factor is the greatest among all.

    Arguments:
    - numbers: A list of integers.

    Returns:
    - The number from the input list that possesses the largest prime factor.

    Examples:
    >>> max_prime_factor_in_list([36, 38, 40, 42])
    38
    >>> max_prime_factor_in_list([10, 15, 21, 22])
    22
    >>> max_prime_factor_in_list([7, 11, 13, 19])
    19
    """
```

---

## Task 190

### Original

```python
from typing import List

def generate_palindromes(s: str) -> List[str]:
    """
    Generate all possible palindrome strings by rearranging the characters in the input string.

    Args:
        s: The input string.

    Returns:
        A list of all possible palindrome strings, without duplicates.

    Example:
        >>> generate_palindromes("aabb")
        ['abba', 'baab']
    """
```

### Reworded

```python
from typing import List

def generate_palindromes(s: str) -> List[str]:
    """
    Create all distinct palindromic strings achievable through rearranging the characters of the given input string.

    Args:
        s: The input string.

    Returns:
        A list containing all unique palindrome strings formed from the input.

    Example:
        >>> generate_palindromes("aabb")
        ['abba', 'baab']
    """
```

---

## Task 191

### Original

```python
def is_k_palindrome(s: str, k: int) -> bool:
    """
    Check if a string is a k-palindrome.

    A k-palindrome is a string that can be converted into a palindrome by removing at most k characters.

    Args:
        s: The input string.
        k: The maximum number of characters that can be removed.

    Returns:
        True if the string is a k-palindrome, otherwise False.

    Examples:
        >>> is_k_palindrome("abcdeca", 2)
        True

        >>> is_k_palindrome("abbababa", 1)
        True
    """
```

### Reworded

```python
def is_k_palindrome(s: str, k: int) -> bool:
    """
    Determine whether a string meets the criteria of a k-palindrome.

    This function checks if a string can become a palindrome by deleting no more than k characters from it.

    Args:
        s: The input string.
        k: The maximum number of characters that can be removed.

    Returns:
        True if the string is a k-palindrome, otherwise False.

    Examples:
        >>> is_k_palindrome("abcdeca", 2)
        True

        >>> is_k_palindrome("abbababa", 1)
        True
    """
```

---

## Task 192

### Original

```python
def number_to_words(num: int) -> str:
    """
    Convert a non-negative integer to its English representation.

    Args:
        num: The number to be converted.

    Returns:
        The English representation of the number.

    Examples:
        >>> number_to_words(123)
        'One Hundred Twenty Three'

        >>> number_to_words(12345)
        'Twelve Thousand Three Hundred Forty Five'

        >>> number_to_words(1234567)
        'One Million Two Hundred Thirty Four Thousand Five Hundred Sixty Seven'
    """
```

### Reworded

```python
def number_to_words(num: int) -> str:
    """
    Translate a non-negative integer into its corresponding English words.

    Args:
        num: The number that needs to be converted.

    Returns:
        A string that is the English word representation of the number.

    Examples:
        >>> number_to_words(123)
        'One Hundred Twenty Three'

        >>> number_to_words(12345)
        'Twelve Thousand Three Hundred Forty Five'

        >>> number_to_words(1234567)
        'One Million Two Hundred Thirty Four Thousand Five Hundred Sixty Seven'
    """
```

---

## Task 193

### Original

```python
def roman_to_int(roman: str) -> int:
    """
    Converts a Roman numeral to an integer.

    Examples:
    >>> roman_to_int("III")
    3
    >>> roman_to_int("IV")
    4
    >>> roman_to_int("IX")
    9
    >>> roman_to_int("LVIII")
    58
    >>> roman_to_int("MCMXCIV")
    1994
    """
```

### Reworded

```python
def roman_to_int(roman: str) -> int:
    """
    Transforms a Roman numeral string into its corresponding integer value.

    Examples:
    >>> roman_to_int("III")
    3
    >>> roman_to_int("IV")
    4
    >>> roman_to_int("IX")
    9
    >>> roman_to_int("LVIII")
    58
    >>> roman_to_int("MCMXCIV")
    1994
    """
```

---

## Task 194

### Original

```python
def length_of_last_word(s: str) -> int:
    """
    Returns the length of the last word in a string 's'.
    A word is defined as a maximum substring consisting only of letters and not containing any space characters.
    Examples:
    >>> length_of_last_word("Hello World")
    5
    >>> length_of_last_word(" fly me to the moon ")
    4
    >>> length_of_last_word("luffy is still joyboy")
    6
    """
```

### Reworded

```python
def length_of_last_word(s: str) -> int:
    """
    Given a string 's', this function computes the length of its final word.
    The last word is the longest substring at the end of the string that contains only alphabetic characters and no spaces.
    Examples:
    >>> length_of_last_word("Hello World")
    5
    >>> length_of_last_word(" fly me to the moon ")
    4
    >>> length_of_last_word("luffy is still joyboy")
    6
    """
```

---

## Task 195

### Original

```python
from typing import List, Tuple

def minimum_nuts_to_defeat_zombies(zombie_info: List[Tuple[int, int]]) -> int:
    """
    This function calculates the minimum number of nuts required to defeat all zombies in a game scenario.
    The game field is a 6x60 grid, with zombies appearing at the rightmost column (column 60) and moving left each second.
    A nut can be placed at the leftmost column (column 1) of any row, instantly defeating all zombies in that row.

    'zombie_info' is a list of tuples, each tuple containing a row number and the time of appearance for a zombie.
    The function returns the minimum number of nuts needed to defeat all zombies.

    Examples:
    >>> minimum_nuts_to_defeat_zombies([(1, 1), (2, 2), (3, 3)])
    3
    >>> minimum_nuts_to_defeat_zombies([(1, 1), (1, 2), (1, 3)])
    1
    >>> minimum_nuts_to_defeat_zombies([(1, 1), (2, 2), (1, 61)])
    2
    """
```

### Reworded

```python
from typing import List, Tuple

def minimum_nuts_to_defeat_zombies(zombie_info: List[Tuple[int, int]]) -> int:
    """
    Determine the smallest quantity of nuts necessary to eliminate every zombie in a 6x60 grid game.
    Zombies emerge from the rightmost column (column 60) and progress leftward each second.
    Placing a nut in the leftmost column (column 1) of any row will immediately destroy all zombies in that row.

    The input 'zombie_info' is a list of tuples, where each tuple specifies a row and the time at which a zombie appears.
    The function should output the minimal number of nuts required to defeat all zombies.

    Examples:
    >>> minimum_nuts_to_defeat_zombies([(1, 1), (2, 2), (3, 3)])
    3
    >>> minimum_nuts_to_defeat_zombies([(1, 1), (1, 2), (1, 3)])
    1
    >>> minimum_nuts_to_defeat_zombies([(1, 1), (2, 2), (1, 61)])
    2
    """
```

---

## Task 197

### Original

```python
from typing import List, Tuple

def max_apples_collected(apple_data: List[Tuple[int, int]], chair_height: int, tao_max_reach: int, init_energy: int) -> int:
    """
    Calculates the maximum number of apples Tao Tao can collect without his energy going below zero.

    - apple_data: a list of tuples, each containing the apple's height and the energy required to pick it.
    - chair_height: the height of the chair Tao Tao can stand on.
    - tao_max_reach: the maximum height Tao Tao can reach with his arm extended.
    - init_energy: Tao Tao's initial energy level.

    Returns the maximum number of apples Tao Tao can pick.

    Examples:
    >>> max_apples_collected([(100, 4), (150, 3), (120, 5)], 20, 130, 10)
    2
    """
```

### Reworded

```python
from typing import List, Tuple

def max_apples_collected(apple_data: List[Tuple[int, int]], chair_height: int, tao_max_reach: int, init_energy: int) -> int:
    """
    Determines how many apples Tao Tao can gather while ensuring his energy never drops to zero or below.

    - apple_data: a list where each tuple holds an apple's height and the energy needed to collect it.
    - chair_height: the height of the chair that allows Tao Tao to reach higher apples.
    - tao_max_reach: the farthest height Tao Tao can stretch to grab an apple.
    - init_energy: the starting amount of energy Tao Tao has.

    The function outputs the highest possible count of apples Tao Tao can pick under the given conditions.

    Examples:
    >>> max_apples_collected([(100, 4), (150, 3), (120, 5)], 20, 130, 10)
    2
    """
```

---

## Task 198

### Original

```python
from typing import List

def max_calorie_value(max_volume: int, max_weight: int, food_items: List[List[int]]) -> int:
    """
    Calculates the maximum total calories that can be carried within the given volume and weight constraints.
    Each food item is represented as a list of three values: volume, weight, and calorie content.
    The function selects a combination of these items to maximize the total calorie content without exceeding the volume and weight limits.
    Each food item can only be used once.

    Examples:
    >>> max_calorie_value(300, 300, [[100, 50, 200], [200, 100, 300], [150, 150, 400]])
    600
    """
```

### Reworded

```python
from typing import List

def max_calorie_value(max_volume: int, max_weight: int, food_items: List[List[int]]) -> int:
    """
    Determines the highest possible calorie total achievable while staying under specified volume and weight restrictions.
    Food items are defined by three values in a list: their volume, weight, and calorie value.
    The solution involves picking a subset of these items to reach the maximum calories without going over the volume and weight limits.
    No food item may be selected more than once.

    Examples:
    >>> max_calorie_value(300, 300, [[100, 50, 200], [200, 100, 300], [150, 150, 400]])
    600
    """
```

---

## Task 199

### Original

```python
from typing import List, Tuple

def find_test_answers(exam_data: List[Tuple[str, str]], student_answers: List[List[str]]) -> List[str]:
    """
    This function helps a student, Xiao D, to find the correct answers in a mock exam.
    The exam consists of multiple-choice questions with four options each.
    'exam_data' is a list of tuples, each tuple containing a question and its correct answer.
    'student_answers' is a list of lists, where each list represents a question in the mock exam,
    consisting of the question followed by four options.
    The function returns a list of characters ('A', 'B', 'C', or 'D'), representing the correct option for each question.

    Examples:
    >>> find_test_answers([("q1", "ans1"), ("q2", "ans2")], [["q1", "ans3", "ans1", "ans4", "ans5"], ["q2", "ans2", "ans6", "ans7", "ans8"]])
    ['B', 'A']
    >>> find_test_answers([("q1", "ans1")], [["q1", "ans2", "ans3", "ans1", "ans4"]])
    ['C']
    """
```

### Reworded

```python
from typing import List, Tuple

def find_test_answers(exam_data: List[Tuple[str, str]], student_answers: List[List[str]]) -> List[str]:
    """
    This function assists a student named Xiao D in identifying the correct responses for a practice exam.
    The exam features multiple-choice questions, each offering four possible choices.
    The 'exam_data' parameter is a list of tuples, where each tuple pairs a question with its correct answer.
    The 'student_answers' parameter is a list of lists, with each sublist containing a question followed by four options.
    The function outputs a list of characters ('A', 'B', 'C', or 'D') that indicate the correct choice for each question.

    Examples:
    >>> find_test_answers([("q1", "ans1"), ("q2", "ans2")], [["q1", "ans3", "ans1", "ans4", "ans5"], ["q2", "ans2", "ans6", "ans7", "ans8"]])
    ['B', 'A']
    >>> find_test_answers([("q1", "ans1")], [["q1", "ans2", "ans3", "ans1", "ans4"]])
    ['C']
    """
```

---

## Task 200

### Original

```python
def check_integer_preferences(x: int) -> list[int]:
    """
    Determines the preferences of four individuals (A, B, C, D) for a given integer 'x'.
    Each individual has different criteria for liking an integer:
    - A likes integers that are both even and in the range 5 to 12 (inclusive).
    - B likes integers that are either even or in the range 5 to 12 (inclusive).
    - C likes integers that satisfy exactly one of the above two properties.
    - D likes integers that satisfy neither property.
    The function returns a list of four elements, each either 0 or 1, representing whether each individual likes the integer 'x'.

    Examples:
    >>> check_integer_preferences(10)
    [1, 1, 0, 0]
    >>> check_integer_preferences(3)
    [0, 0, 0, 1]
    >>> check_integer_preferences(13)
    [0, 0, 0, 1]
    """
```

### Reworded

```python
def check_integer_preferences(x: int) -> list[int]:
    """
    For a given integer 'x', this function evaluates the preferences of four people (A, B, C, D) based on specific conditions:
    - Person A prefers integers that are even and fall within the range 5 to 12 (inclusive).
    - Person B's preference is for integers that are either even or within the range 5 to 12 (inclusive).
    - Person C likes integers that meet exactly one of the two conditions mentioned above.
    - Person D's preference is for integers that meet neither of the two conditions.
    The function outputs a list of four binary values (0 or 1), indicating whether each individual likes 'x'.

    Examples:
    >>> check_integer_preferences(10)
    [1, 1, 0, 0]
    >>> check_integer_preferences(3)
    [0, 0, 0, 1]
    >>> check_integer_preferences(13)
    [0, 0, 0, 1]
    """
```

---

## Task 201

### Original

```python
def evaluate_hand(ranks: str, suits: str) -> str:
    """
    Evaluate poker hands based on given ranks and suits.
    The function takes two strings: one for ranks and one for suits, each value separated by spaces.
    Returns the best hand type: "Flush", "Three of a Kind", "Pair", or "High Card".
    >>> evaluate_hand("2 3 4 5 6", "H H H H H")
    'Flush'
    >>> evaluate_hand("4 4 4 7 8", "H D S C H")
    'Three of a Kind'
    """
```

### Reworded

```python
def evaluate_hand(ranks: str, suits: str) -> str:
    """
    This function assesses poker hands by analyzing provided rank and suit strings.
    Each string contains space-separated values representing the ranks and suits of cards.
    The output indicates the highest-ranking hand type from: "Flush", "Three of a Kind", "Pair", or "High Card".
    >>> evaluate_hand("2 3 4 5 6", "H H H H H")
    'Flush'
    >>> evaluate_hand("4 4 4 7 8", "H D S C H")
    'Three of a Kind'
    """
```

---

## Task 202

### Original

```python
def min_operations_to_zero(nums: str) -> int:
    """
    Calculate the minimum number of operations to reduce all elements of a list to zero.
    Each operation consists of subtracting a positive integer x (less than or equal to the smallest non-zero element) from each positive element in the list.
    The function takes a string representing the array, with elements separated by spaces.
    Returns the minimum number of operations required.
    >>> min_operations_to_zero("3 3 2 2 1")
    3
    >>> min_operations_to_zero("4 0 0 4")
    1
    """
```

### Reworded

```python
def min_operations_to_zero(nums: str) -> int:
    """
    Determine the least operations needed to turn every element in a list into zero.
    In each operation, you subtract a positive integer x (where x is at most the smallest positive number in the list) from all positive elements.
    The input is a string where array elements are space-separated.
    The function should return the minimum operations count.
    >>> min_operations_to_zero("3 3 2 2 1")
    3
    >>> min_operations_to_zero("4 0 0 4")
    1
    """
```

---

## Task 203

### Original

```python
from typing import List

def next_permutation(nums: List[int]) -> List[int]:
    """Find the next permutation of the list in lexicographic order.
    If the list is in descending order, rearrange it to the first permutation (ascending order).
    The function takes a list of integers.
    Returns the next permutation of the list.
    >>> next_permutation([1, 2, 3])
    [1, 3, 2]
    >>> next_permutation([3, 2, 1])
    [1, 2, 3]
    """
```

### Reworded

```python
from typing import List

def next_permutation(nums: List[int]) -> List[int]:
    """Generate the subsequent lexicographic permutation of the given list.
    When the list is in strictly descending order, reset it to the initial permutation (sorted in ascending order).
    The function accepts a list of integers as input.
    Returns the next permutation in the sequence.
    >>> next_permutation([1, 2, 3])
    [1, 3, 2]
    >>> next_permutation([3, 2, 1])
    [1, 2, 3]
    """
```

---

## Task 204

### Original

```python
from typing import List

def find_target_positions(nums: str, target: int) -> List[int]:
    """Find the start and end positions of the target value in a non-decreasing list.
    The function takes a string representing the list and an integer target.
    Returns the start and end positions of the target, or [-1, -1] if not found.
    >>> find_target_positions("5 7 7 8 8 10", 8)
    [3, 4]
    >>> find_target_positions("5 7 7 8 8 10", 6)
    [-1, -1]
    """
```

### Reworded

```python
from typing import List

def find_target_positions(nums: str, target: int) -> List[int]:
    """Locate the first and last indices where the target appears in a sorted list.
    The function accepts a string that contains the list elements and a target number.
    It returns the starting and ending indices of the target, or [-1, -1] if the target is absent.
    >>> find_target_positions("5 7 7 8 8 10", 8)
    [3, 4]
    >>> find_target_positions("5 7 7 8 8 10", 6)
    [-1, -1]
    """
```

---

## Task 206

### Original

```python
def calculate_sine(a: int, b: int, c: int) -> str:
    """
    This function calculates the sine of the smaller acute angle in a Pythagorean triplet (a, b, c).
    It outputs the sine value in reduced fraction format.
    The Pythagorean triplet is provided as three positive integers, which represent the sides of a right-angled triangle.
    The function assumes that the input numbers form a valid Pythagorean triplet.
    
    Example Usage:
    >>> calculate_sine(3, 5, 4)
    '3/5'
    >>> calculate_sine(5, 12, 13)
    '5/13'
    >>> calculate_sine(8, 15, 17)
    '8/17'
    """
```

### Reworded

```python
def calculate_sine(a: int, b: int, c: int) -> str:
    """
    Given three positive integers representing a Pythagorean triplet (a, b, c), this function computes the sine of the smallest acute angle in the right-angled triangle formed by these sides. The result is returned as a reduced fraction in string format. The function operates under the assumption that the provided numbers constitute a valid Pythagorean triplet.

    Example Usage:
    >>> calculate_sine(3, 5, 4)
    '3/5'
    >>> calculate_sine(5, 12, 13)
    '5/13'
    >>> calculate_sine(8, 15, 17)
    '8/17'
    """
```

---

## Task 208

### Original

```python
from typing import List, Union

def previous_permutation(n: int, permutation: str) -> Union[List[int], str]:
    """Find the previous lexicographical permutation of a given sequence.
    If the current permutation is the first one in lexicographical order, it returns 'ERROR'.
    The function takes the number of elements and the current permutation as arguments.

    Example usage:
    >>> previous_permutation(3, "1 2 3")
    'ERROR' # as '1 2 3' is the first permutation.

    >>> previous_permutation(4, "1 3 4 2")
    [1, 3, 2, 4] # as it's the previous permutation in lexicographical order.
    """
```

### Reworded

```python
from typing import List, Union

def previous_permutation(n: int, permutation: str) -> Union[List[int], str]:
    """This function identifies the lexicographically smaller permutation that comes immediately before the given one.
    If the provided permutation is already the smallest possible, the function returns 'ERROR'.
    It requires the count of elements and the current permutation as inputs.

    Example usage:
    >>> previous_permutation(3, "1 2 3")
    'ERROR' # as '1 2 3' is the first permutation.

    >>> previous_permutation(4, "1 3 4 2")
    [1, 3, 2, 4] # as it's the previous permutation in lexicographical order.
    """
```

---

## Task 209

### Original

```python
from typing import List

def most_frequent_target_after_key(nums: List[int], key: int) -> int:
    """
    Finds the integer 'target' that most frequently appears immediately after the specified 'key' in the list 'nums'.

    >>> most_frequent_target_after_key([1, 2, 1, 2, 3, 1, 2, 3], 1)
    2 # The number 2 appears twice after 1, more frequently than any other number.
    >>> most_frequent_target_after_key([1, 1, 1, 2, 2, 2, 1, 3, 3], 1)
    1 # The number 1 appears once after 1, which is the most frequent.
    """
```

### Reworded

```python
from typing import List

def most_frequent_target_after_key(nums: List[int], key: int) -> int:
    """
    Determines which integer occurs most often right after the given 'key' in the list 'nums'.

    >>> most_frequent_target_after_key([1, 2, 1, 2, 3, 1, 2, 3], 1)
    2 # The number 2 appears twice after 1, more frequently than any other number.
    >>> most_frequent_target_after_key([1, 1, 1, 2, 2, 2, 1, 3, 3], 1)
    1 # The number 1 appears once after 1, which is the most frequent.
    """
```

---

## Task 210

### Original

```python
from typing import List

def find_smallest_word_in_matrix(matrix: List[List[str]]) -> str:
    """
    Finds the lexicographically smallest word in a given matrix of characters.
    The matrix consists of lowercase letters and '#'. A word is defined as a sequence
    of letters either horizontally from left to right or vertically from top to bottom,
    without crossing '#'. The word must be at least 2 characters long and be bounded by '#'
    or the edge of the matrix on both ends.

    Example:
    >>> find_smallest_word_in_matrix([["a", "b", "c"], ["#", "d", "#"], ["e", "f", "g"]])
    'abc'
    """
```

### Reworded

```python
from typing import List

def find_smallest_word_in_matrix(matrix: List[List[str]]) -> str:
    """
    Identifies the lexicographically smallest word present in a matrix composed of lowercase letters and '#' characters.
    A word is formed by a sequence of letters arranged either horizontally (left to right) or vertically (top to bottom),
    with no '#' characters interrupting the sequence. The word must be at least 2 characters in length and must be
    enclosed by '#' or the matrix boundary on both sides.

    Example:
    >>> find_smallest_word_in_matrix([["a", "b", "c"], ["#", "d", "#"], ["e", "f", "g"]])
    'abc'
    """
```

---

## Task 211

### Original

```python
from typing import List

def find_missing_number(numbers: List[int]) -> int:
    """
    Finds the missing number in a sequence that was originally an arithmetic progression.

    The input is a list of three integers, representing the remaining numbers of the sequence after one number is lost. The function returns the missing number. The original sequence of four numbers was in arithmetic progression.

    Examples:
    >>> find_missing_number([3, 7, 5])
    1 # the function returns 1 or 9, since the sequence could have been [1, 3, 5, 7] or [3, 5, 7, 9].
    >>> find_missing_number([20, 14, 8])
    26 # the function returns 26 or 2, since the sequence could have been [2, 8, 14, 20] or [8, 14, 20, 26].
    """
```

### Reworded

```python
from typing import List

def find_missing_number(numbers: List[int]) -> int:
    """
    Identifies the missing integer in a sequence that was part of an arithmetic progression.

    Given a list of three integers that are part of a four-number arithmetic sequence (with one number missing), this function determines the missing value. The original sequence had four numbers in arithmetic progression.

    Examples:
    >>> find_missing_number([3, 7, 5])
    1 # the function returns 1 or 9, since the sequence could have been [1, 3, 5, 7] or [3, 5, 7, 9].
    >>> find_missing_number([20, 14, 8])
    26 # the function returns 26 or 2, since the sequence could have been [2, 8, 14, 20] or [8, 14, 20, 26].
    """
```

---

## Task 212

### Original

```python
from typing import List, Tuple

def find_shortest_distance_among_points(points: List[Tuple[float, float]]) -> float:
    """
    Finds the shortest distance between any two points in a given set of points in a 2D plane.

    Parameters:
    points: A list of tuples, where each tuple represents the x and y coordinates of a point.

    Returns:
    The shortest distance between any two points, rounded to four decimal places.

    Example Usage:
    >>> find_shortest_distance_among_points([(1.0, 1.0), (1.0, 2.0), (2.0, 2.0)])
    1.0000
    >>> find_shortest_distance_among_points([(0.0, 0.0), (3.0, 4.0), (1.0, 1.0)])
    1.4142
    """
```

### Reworded

```python
from typing import List, Tuple

def find_shortest_distance_among_points(points: List[Tuple[float, float]]) -> float:
    """
    Calculate the minimum distance separating any two points in a 2D plane from a provided collection.

    Parameters:
    points: A list containing tuples, with each tuple holding the x and y coordinates of a point.

    Returns:
    The smallest distance between any pair of points, formatted to four decimal places.

    Example Usage:
    >>> find_shortest_distance_among_points([(1.0, 1.0), (1.0, 2.0), (2.0, 2.0)])
    1.0000
    >>> find_shortest_distance_among_points([(0.0, 0.0), (3.0, 4.0), (1.0, 1.0)])
    1.4142
    """
```

---

## Task 213

### Original

```python
from datetime import datetime, timedelta

def latest_departure_time(distance: int, speed: int) -> str:
    """
    Calculates the latest time yyy can leave for school without being late.
    The school is 'distance' meters away, and yyy walks at a speed of 'speed' meters per minute.
    Additionally, yyy spends an extra 10 minutes for garbage sorting on the way.

    The school requires arrival by 08:00 AM. This function returns the latest departure time in HH:MM format.

    Examples:
    >>> latest_departure_time(100, 10)
    '07:40'
    """
```

### Reworded

```python
from datetime import datetime, timedelta

def latest_departure_time(distance: int, speed: int) -> str:
    """
    Determines the most recent time yyy can start walking to school to arrive by 08:00 AM.
    The journey covers 'distance' meters, with yyy walking at 'speed' meters per minute.
    The trip includes an additional 10 minutes for garbage sorting.

    The function outputs the latest possible departure time in HH:MM format.

    Examples:
    >>> latest_departure_time(100, 10)
    '07:40'
    """
```

---

## Task 214

### Original

```python
from typing import List, Tuple

def minimum_taste_difference(ingredients: List[Tuple[int, int]]) -> int:
    """
    Calculates the minimum absolute difference between the total sourness and total bitterness of a combination of ingredients. The total sourness is the product of the sourness of each ingredient used, and the total bitterness is the sum of the bitterness of each ingredient used. At least one ingredient must be used.

    Parameters:
    ingredients: A list of tuples, where each tuple contains the sourness and bitterness of an ingredient.

    Returns:
    The minimum absolute difference between total sourness and total bitterness.

    Example:
    >>> minimum_taste_difference([(3, 10)])
    7

    >>> minimum_taste_difference([(3, 8), (5, 8)])
    1
    """
```

### Reworded

```python
from typing import List, Tuple

def minimum_taste_difference(ingredients: List[Tuple[int, int]]) -> int:
    """
    Determines the smallest possible absolute difference between the combined sourness and combined bitterness of any subset of ingredients. The combined sourness is calculated by multiplying the sourness values of all selected ingredients, while the combined bitterness is found by summing the bitterness values of all chosen ingredients. The subset must include at least one ingredient.

    Parameters:
    ingredients: A list of tuples, where each tuple contains the sourness and bitterness of an ingredient.

    Returns:
    The minimum absolute difference between combined sourness and combined bitterness.

    Example:
    >>> minimum_taste_difference([(3, 10)])
    7

    >>> minimum_taste_difference([(3, 8), (5, 8)])
    1
    """
```

---

## Task 215

### Original

```python
from typing import List

def construct_common_elements_array(nums1: List[int], nums2: List[int], nums3: List[int]) -> List[int]:
    """
    Construct a list of unique elements that appear in at least two out of three lists.
    The elements are in ascending order.
    >>> construct_common_elements_array([1, 2, 3], [4, 3, 2], [5, 6, 2])
    [2, 3]
    >>> construct_common_elements_array([3, 1], [2, 3], [1])
    [1, 3]
    """
```

### Reworded

```python
from typing import List

def construct_common_elements_array(nums1: List[int], nums2: List[int], nums3: List[int]) -> List[int]:
    """
    Return a sorted list of distinct integers found in any two or three of the provided lists.
    The resulting list should contain no duplicates and be in ascending order.
    >>> construct_common_elements_array([1, 2, 3], [4, 3, 2], [5, 6, 2])
    [2, 3]
    >>> construct_common_elements_array([3, 1], [2, 3], [1])
    [1, 3]
    """
```

---

## Task 216

### Original

```python
from typing import List

def find_max_population_year(logs: List[List[int]]) -> int:
    """
    This function finds the earliest year with the highest population.
    Each element in 'logs' is a two-element list [birth, death] representing
    the birth and death years of a person.
    A person is counted in the population for each year from their birth year
    up to the year before their death.
    >>> find_max_population_year([[1900, 1950], [1940, 2000], [1950, 2000]])
    1940
    >>> find_max_population_year([[2000, 2010], [1975, 2005], [1975, 2003]])
    2000
    """
```

### Reworded

```python
from typing import List

def find_max_population_year(logs: List[List[int]]) -> int:
    """
    Given a list of life spans, this function determines the first year that has the maximum population.
    Each entry in 'logs' is a pair [birth, death] indicating when a person was born and when they died.
    The population for a year includes all individuals alive during that year, which means from their birth year until the year before their death.
    >>> find_max_population_year([[1900, 1950], [1940, 2000], [1950, 2000]])
    1940
    >>> find_max_population_year([[2000, 2010], [1975, 2005], [1975, 2003]])
    2000
    """
```

---

## Task 217

### Original

```python
from typing import List

def can_be_equal_by_rotation(mat: List[List[int]], target: List[List[int]]) -> bool:
    """
    Check if rotating 'mat' 90 degrees clockwise any number of times
    can make it identical to 'target'.

    >>> can_be_equal_by_rotation([[0, 1], [1, 0]], [[1, 0], [0, 1]])
    True
    >>> can_be_equal_by_rotation([[0, 1], [1, 1]], [[1, 0], [0, 1]])
    False
    """
```

### Reworded

```python
from typing import List

def can_be_equal_by_rotation(mat: List[List[int]], target: List[List[int]]) -> bool:
    """
    Determine whether rotating the matrix 'mat' by 90 degrees clockwise one or more times
    will result in it being exactly the same as the 'target' matrix.

    >>> can_be_equal_by_rotation([[0, 1], [1, 0]], [[1, 0], [0, 1]])
    True
    >>> can_be_equal_by_rotation([[0, 1], [1, 1]], [[1, 0], [0, 1]])
    False
    """
```

---

## Task 218

### Original

```python
def calculate_consistent_pairs(k: int, rankings: list[list[int]]) -> int:
    """
    Calculates the number of consistent pairs of cows based on their performance rankings over multiple training sessions.
    A pair of cows is considered consistent if one cow always ranks higher than the other in every session.

    Args:
        k: The number of training sessions (integer).
        rankings: A list of lists, where each inner list represents the rankings of cows in a training session.

    Returns:
        The number of consistent pairs of cows.

    Example usage:
    >>> calculate_consistent_pairs(2, [[1, 2, 3], [2, 1, 3]])
    2
    """
```

### Reworded

```python
def calculate_consistent_pairs(k: int, rankings: list[list[int]]) -> int:
    """
    Determines how many cow pairs maintain a consistent dominance across all training sessions.
    For a pair to be consistent, one cow must outrank the other in every single session without exception.

    Args:
        k: The number of training sessions (integer).
        rankings: A list of lists, where each inner list represents the rankings of cows in a training session.

    Returns:
        The number of consistent pairs of cows.

    Example usage:
    >>> calculate_consistent_pairs(2, [[1, 2, 3], [2, 1, 3]])
    2
    """
```

---

## Task 219

### Original

```python
def max_submatrix_sum(matrix: list[list[int]]) -> int:
    """
    Calculates the maximum sum of a submatrix within a given matrix.
    The matrix is represented as a list of lists, where each inner list is a row in the matrix.
    The elements of the matrix are integers in the range [-127, 127].
    The function returns the maximum sum of any submatrix within the input matrix.

    Example usage:
    >>> max_submatrix_sum([[0, -2, -7, 0], [9, 2, -6, 2], [-4, 1, -4, 1], [-1, 8, 0, -2]])
    15
    >>> max_submatrix_sum([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]])
    9
    """
```

### Reworded

```python
def max_submatrix_sum(matrix: list[list[int]]) -> int:
    """
    Finds the highest possible sum of any submatrix in a provided matrix.
    The matrix is given as a list of lists, with each sublist representing a row.
    Each integer in the matrix falls within the range from -127 to 127.
    The function outputs the maximum sum achievable by any submatrix of the input matrix.

    Example usage:
    >>> max_submatrix_sum([[0, -2, -7, 0], [9, 2, -6, 2], [-4, 1, -4, 1], [-1, 8, 0, -2]])
    15
    >>> max_submatrix_sum([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]])
    9
    """
```

---

## Task 220

### Original

```python
def maximize_value(n: int, m: int, item_list: list[list[int]]) -> int:
    """
    This function calculates the maximum value achievable within a given budget when purchasing a set of items,
    each with its own price and importance. The value of an item is its price multiplied by its importance.
    The function uses dynamic programming to solve this variation of the 0/1 knapsack problem.

    Args:
        n (int): The total money available.
        m (int): The number of items available for purchase.
        item_list (list of lists): A list where each element is a list of two integers [price, importance] of an item.

    Returns:
        int: The maximum total value of the items that can be purchased without exceeding the budget.

    Example usage:
    >>> maximize_value(1000, 5, [[800, 2], [400, 5], [300, 5], [400, 3], [200, 2]])
    3900
    """
```

### Reworded

```python
def maximize_value(n: int, m: int, item_list: list[list[int]]) -> int:
    """
    Given a budget and a collection of items, this function determines the highest possible value that can be obtained
    by selecting items to buy, where each item's value is defined as the product of its price and importance.
    The solution employs dynamic programming to address this specific version of the 0/1 knapsack problem.

    Args:
        n (int): The total money available.
        m (int): The number of items available for purchase.
        item_list (list of lists): A list where each element is a list of two integers [price, importance] of an item.

    Returns:
        int: The maximum total value of the items that can be purchased without exceeding the budget.

    Example usage:
    >>> maximize_value(1000, 5, [[800, 2], [400, 5], [300, 5], [400, 3], [200, 2]])
    3900
    """
```

---

## Task 221

### Original

```python
def shift_characters(text: str) -> str:
    """
    Shifts all characters by 5 positions in alphabetical order. Only letters
    are replaced, and all letters are in uppercase.

    Args:
        text: The input text to be processed.

    Returns:
        The transformed text with characters shifted by 5 positions.

    Example:
    >>> shift_characters("NS BFW, JAJSYX TK NRUTWYFSHJ FWJ YMJ WJXZQY TK YWNANFQ HFZXJX")
    'IN WAR, EVENTS OF IMPORTANCE ARE THE RESULT OF TRIVIAL CAUSES'
    """
```

### Reworded

```python
def shift_characters(text: str) -> str:
    """
    For each character in the input, moves it 5 places forward in the alphabet.
    This transformation only affects letters, which are then converted to uppercase.
    Non-letter characters remain unchanged.

    Args:
        text: The input text to be processed.

    Returns:
        The transformed text with characters shifted by 5 positions.

    Example:
    >>> shift_characters("NS BFW, JAJSYX TK NRUTWYFSHJ FWJ YMJ WJXZQY TK YWNANFQ HFZXJX")
    'IN WAR, EVENTS OF IMPORTANCE ARE THE RESULT OF TRIVIAL CAUSES'
    """
```

---

## Task 222

### Original

```python
def sum_of_xor_subarrays(A: list[int], n: int) -> int:
    """
    Given a list A of integers, the task is to calculate the sum of the XOR
    of all subarrays. A subarray is defined by a pair of indices (L, R) such
    that 1 <= L <= R <= n, where n is the size of the list. The XOR sum of
    a subarray is the result of XORing all elements from L to R. The final
    result is the sum of the XOR sums for all possible subarrays.

    Example cases:
        >>> sum_of_xor_subarrays([1, 2, 3, 4, 5], 5)
        39
    """
```

### Reworded

```python
def sum_of_xor_subarrays(A: list[int], n: int) -> int:
    """
    Compute the total sum obtained by XORing all elements in every possible subarray
    of the given list A. A subarray is any contiguous sequence of elements from index L
    to index R (inclusive), where 1 <= L <= R <= n, and n represents the length of A.
    For each subarray, perform a bitwise XOR operation on all its elements, then add
    this result to the total sum. The function should return this accumulated sum.

    Example cases:
        >>> sum_of_xor_subarrays([1, 2, 3, 4, 5], 5)
        39
    """
```

---

## Task 223

### Original

```python
from typing import List

def next_greater_element(nums1: List[int], nums2: List[int]) -> List[int]:
    """This function finds the next greater element for each element in nums1 from nums2.
    For each element x in nums1, the next greater element is the first element greater than x
    to the right of x in nums2. If no such element exists, the answer is -1.

    Examples:
    >>> next_greater_element([4,1,2], [1,3,4,2])
    [-1, 3, -1]
    >>> next_greater_element([2,4], [1,2,3,4])
    [3, -1]
    """
```

### Reworded

```python
from typing import List

def next_greater_element(nums1: List[int], nums2: List[int]) -> List[int]:
    """For every element in nums1, this function identifies the next greater element in nums2.
    The next greater element is defined as the first value in nums2 that is larger than the current
    element of nums1 and appears after it. If there is no such element, the result for that position
    should be -1.

    Examples:
    >>> next_greater_element([4,1,2], [1,3,4,2])
    [-1, 3, -1]
    >>> next_greater_element([2,4], [1,2,3,4])
    [3, -1]
    """
```

---

## Task 224

### Original

```python
from typing import List

def find_words_same_row(words: List[str]) -> List[str]:
    """
    This function returns words that can be typed using letters from the same row of an American keyboard.
    The keyboard has three rows of characters:
    1st row: "qwertyuiop"
    2nd row: "asdfghjkl"
    3rd row: "zxcvbnm"

    Examples:
    >>> find_words_same_row(["Hello", "Alaska", "Dad", "Peace"])
    ['Alaska', 'Dad']
    >>> find_words_same_row(["omk"])
    []
    >>> find_words_same_row(["adsdf", "sfd"])
    ['adsdf', 'sfd']
    """
```

### Reworded

```python
from typing import List

def find_words_same_row(words: List[str]) -> List[str]:
    """
    Given a list of words, this function identifies and returns those that can be typed using only letters that lie on a single row of the American QWERTY keyboard.
    The keyboard's rows are defined as follows:
    - Top row: "qwertyuiop"
    - Home row: "asdfghjkl"
    - Bottom row: "zxcvbnm"

    Examples:
    >>> find_words_same_row(["Hello", "Alaska", "Dad", "Peace"])
    ['Alaska', 'Dad']
    >>> find_words_same_row(["omk"])
    []
    >>> find_words_same_row(["adsdf", "sfd"])
    ['adsdf', 'sfd']
    """
```

---

## Task 225

### Original

```python
from typing import List

def find_intervals(nums: List[int]) -> List[str]:
    """This function takes a sorted list of integers as input and returns a list of strings representing consecutive intervals.
    For each consecutive sequence of numbers, the interval is formatted as "start->end". 
    If the sequence consists of a single number, the interval is represented by that number alone.
    The input list is assumed to be sorted and does not contain duplicates.

    Examples:
    >>> find_intervals([1, 2, 3])
    ['1->3']
    """
```

### Reworded

```python
from typing import List

def find_intervals(nums: List[int]) -> List[str]:
    """Given a sorted list of integers without duplicates, this function generates a list of strings that describe consecutive intervals.
    Each interval is formatted as "start->end" when the sequence contains multiple numbers, or as a single number when the sequence has only one element.
    The input list is guaranteed to be sorted and contains no duplicate values.

    Examples:
    >>> find_intervals([1, 2, 3])
    ['1->3']
    """
```

---

End of tasks (160 in total). Now reply with the CSV block as described at the top.
