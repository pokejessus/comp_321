"""
Inefficient solution: Brute force

For each guest, there are two choices, either to include or exclude them from the picture.
It recursively explores every possible subset of guests and keeps track of the largest valid one.

This solution gets a RTE, because Python limits the recursion depth to approx. 1000. For large test cases 
with large n (n > 1000), a RecursionError is raised.
"""

def backtrack(u, n, a, selected):
    # base case: all guests decided
    if u == n:
        # check if person guest is giving gift to is picked, if yes not an independent set
        for guest in selected:
            receiver = a[guest]

            if receiver in selected:
                return 0
        
        return len(selected)

    best = backtrack(u + 1, n, a, selected) # choice 1: skip guest u

    selected.append(u) # choice 2: pick guest u
    best = max(best, backtrack(u + 1, n, a, selected))

    selected.pop()

    return best

def main():
    n = int(input())
    a = [x - 1 for x in map(int, input().split())]
    selected = []

    answer = backtrack(0, n, a, selected)

    print(answer)


if __name__ == "__main__":
    main()