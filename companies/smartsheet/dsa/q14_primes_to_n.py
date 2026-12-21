"""
Q14. Prime to N  —  Mathematics  (Sieve of Eratosthenes; LeetCode 204 counts them)
Reported: Smartsheet Software Engineer guide on Interview Query (interviewquery.com/interview-guides/smartsheet-software-engineer): "Given an integer N, write a function that returns a list of all of the prime
numbers up to N."

Question
    Return all prime numbers <= n.
    N=3 -> [2,3];  N=20 -> [2,3,5,7,11,13,17,19]

Approach
    Sieve: assume all numbers >= 2 are prime; for every p with p*p <= n that is still
    marked prime, cross out p*p, p*p+p, ... (smaller multiples were already crossed
    out by smaller primes). Mention trial division (O(n sqrt n)) as the naive answer.

Complexity: O(n log log n) time, O(n) space.
Follow-ups: is_prime(x) for one number (trial division up to sqrt(x), skip evens);
primes in a huge range [L, R] -> segmented sieve.
"""
import math


def primes_up_to(n: int) -> list[int]:
    if n < 2:
        return []
    is_prime = bytearray([1]) * (n + 1)
    is_prime[0] = is_prime[1] = 0
    for p in range(2, math.isqrt(n) + 1):
        if is_prime[p]:
            is_prime[p * p:: p] = bytes(len(range(p * p, n + 1, p)))
    return [i for i, flag in enumerate(is_prime) if flag]


def is_prime(x: int) -> bool:
    if x < 2:
        return False
    if x % 2 == 0:
        return x == 2
    return all(x % d for d in range(3, math.isqrt(x) + 1, 2))


if __name__ == "__main__":
    assert primes_up_to(20) == [2, 3, 5, 7, 11, 13, 17, 19]
    assert primes_up_to(1) == [] and primes_up_to(2) == [2]
    assert len(primes_up_to(100_000)) == 9592
    assert [x for x in range(100) if is_prime(x)] == primes_up_to(99)
    print("q14 ok")
