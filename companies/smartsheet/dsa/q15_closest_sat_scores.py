"""
Q15. Closest SAT Scores  —  Sorting, Arrays (also asked in SQL)
Reported: Smartsheet Software Engineer guide on Interview Query (interviewquery.com/interview-guides/smartsheet-software-engineer): "Given a table of students and their SAT test scores, write a query to return
the two students with the closest test scores with the score difference." Output columns:
one_student, other_student, score_diff. It is a SQL question; the Python version is a bonus.

Question
    Given students and their SAT scores, find the two students whose scores are
    closest to each other. If several pairs tie, return the pair whose names come
    first alphabetically. Return (name_1, name_2, score_diff) with name_1 < name_2.
    [("Jack",1100),("Lisa",1200),("Mia",1210),("Sam",1105)] -> ("Jack","Sam",5)

Approach
    The closest pair in a sorted list is always adjacent, so sort by score and compare
    neighbours: O(n log n) instead of O(n^2) for all pairs. Ties need care: with equal
    scores, adjacent order is arbitrary, so build each pair as (min name, max name)
    and choose by (diff, name_1, name_2).
    Edge: three students with the same score — every adjacent pair has diff 0; the
    alphabetical tie-break among adjacent pairs is not enough, so among equal-score
    runs compare all names (a run's best pair is its two smallest names).

Complexity: O(n log n) time, O(n) space.
"""


def closest_sat_scores(students: list[tuple[str, int]]) -> tuple[str, str, int]:
    if len(students) < 2:
        raise ValueError("need at least two students")
    ordered = sorted(students, key=lambda s: (s[1], s[0]))  # equal scores: names ascending
    best = None
    for (n1, s1), (n2, s2) in zip(ordered, ordered[1:]):
        a, b = sorted((n1, n2))
        cand = (s2 - s1, a, b)
        if best is None or cand < best:
            best = cand
    # Equal-score runs: sorting by (score, name) makes the run's two smallest names
    # adjacent, so the loop above already finds the best diff-0 pair.
    diff, a, b = best
    return a, b, diff


def closest_sat_scores_bruteforce(students):
    best = None
    for i in range(len(students)):
        for j in range(i + 1, len(students)):
            (n1, s1), (n2, s2) = students[i], students[j]
            a, b = sorted((n1, n2))
            cand = (abs(s1 - s2), a, b)
            best = cand if best is None or cand < best else best
    return best[1], best[2], best[0]


if __name__ == "__main__":
    import random

    data = [("Jack", 1100), ("Lisa", 1200), ("Mia", 1210), ("Sam", 1105)]
    assert closest_sat_scores(data) == ("Jack", "Sam", 5)
    assert closest_sat_scores([("Zoe", 1000), ("Amy", 1000), ("Bob", 1000)]) == ("Amy", "Bob", 0)
    rng = random.Random(7)
    for _ in range(500):
        names = rng.sample([chr(65 + i) * 2 for i in range(26)], rng.randint(2, 10))
        studs = [(n, rng.randint(400, 420)) for n in names]
        assert closest_sat_scores(studs) == closest_sat_scores_bruteforce(studs), studs
    print("q15 ok")
