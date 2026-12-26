# Binary search: find a number in a few looks

*TP01 · Part 1 · 20 min*

You write a function that finds a number in a sorted list, and you count how many times it looks.

- Halve the list
- Count the looks
- Break it on purpose

## The idea {.concept}

The list is sorted. Look at the middle. If your number is larger, forget the left half.

## The cost {.concept .tool}

A list of 16 numbers needs 4 or 5 looks. A list of a million needs about 20.

## Write the search {.step}

Type this in `search.py`, then run `python search.py`.

```python
def search(numbers, wanted):
    low, high, looks = 0, len(numbers) - 1, 0
    while low <= high:
        middle, looks = (low + high) // 2, looks + 1
        if numbers[middle] == wanted:
            return middle, looks
        if numbers[middle] < wanted:
            low = middle + 1
        else:
            high = middle - 1
    return None, looks

print(search(list(range(0, 32, 2)), 22))
```

**You should see:** `(11, 2)`

> **Guess first:** what does it print when the number is 23?
>
> **Reveal:** `(None, 4)`. It looks four times and finds nothing.

## Checkpoint {.check}

Say why the list must be sorted before the first look.
