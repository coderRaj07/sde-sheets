"""
Q23. Priority-queue problem with "data doesn't fit in memory" follow-up
     —  Heap, Hashing  (LeetCode 692 "Top K Frequent Words" / 347)
Reported: Smartsheet onsite, coding round 2 (LeetCode Discuss post 634272, May 2020): a problem
"related to priority queue and follow up on how to handle scale where all data may not fit in
memory". The exact problem wasn't named. Top K Frequent Words and Top K Frequent Elements are the
most frequent Smartsheet questions in LeetCode's company tags, so this is the likely shape.

Question
    words = ["i","love","leetcode","i","love","coding"], k = 2 -> ["i", "love"]
    Ties break alphabetically: ["the","day","is","sunny","the","the","the","sunny","is","is"], k=4
    -> ["the", "is", "sunny", "day"]

Approach
    Count with a hash map, then keep a min-heap of size k. Python's heap is a min-heap, so push
    (count, reversed-alphabetical key) and pop when the heap grows past k; reverse at the end.
    Simpler O(n log n): sort by (-count, word).

Follow-up: the data doesn't fit in memory
    * Counts don't fit: hash-partition words into P files on disk (same word -> same file), count
      each file in memory, keep a top-k heap per file, then merge the P heaps (each candidate
      word lives in exactly one partition, so the merged top k is exact).
    * Stream with limited memory, approximate is fine: Count-Min Sketch + a heap of size k
      (or the Space-Saving / Misra-Gries algorithm).
    * Distributed: map-reduce word counts, then a top-k per reducer and a final merge.

Complexity: O(n log k) time with the heap, O(n) space for the counts.
"""
import heapq
from collections import Counter


class _Rev:
    """Wraps a word so the heap treats alphabetically LATER words as smaller (popped first)."""
    __slots__ = ("w",)

    def __init__(self, w: str):
        self.w = w

    def __lt__(self, other: "_Rev") -> bool:
        return self.w > other.w


def top_k_frequent(words: list[str], k: int) -> list[str]:
    heap: list[tuple[int, _Rev]] = []
    for word, count in Counter(words).items():
        heapq.heappush(heap, (count, _Rev(word)))
        if len(heap) > k:
            heapq.heappop(heap)  # drops the lowest count, or the alphabetically last on ties
    return [r.w for _, r in sorted(heap, key=lambda t: (-t[0], t[1].w))]


def top_k_partitioned(words: list[str], k: int, partitions: int = 4) -> list[str]:
    """In-memory model of the on-disk approach: hash-partition, count each part, merge heaps."""
    parts: list[list[str]] = [[] for _ in range(partitions)]
    for w in words:
        parts[hash(w) % partitions].append(w)
    candidates: list[tuple[int, str]] = []
    for part in parts:
        counts = Counter(part)
        candidates += heapq.nsmallest(k, ((-c, w) for w, c in counts.items()))
    return [w for _, w in sorted(candidates)[:k]]


if __name__ == "__main__":
    assert top_k_frequent(["i", "love", "leetcode", "i", "love", "coding"], 2) == ["i", "love"]
    sample = ["the", "day", "is", "sunny", "the", "the", "the", "sunny", "is", "is"]
    assert top_k_frequent(sample, 4) == ["the", "is", "sunny", "day"]
    assert top_k_frequent(["b", "a", "c"], 2) == ["a", "b"]
    import random
    rng = random.Random(1)
    for _ in range(100):
        ws = [rng.choice("abcdefg") for _ in range(rng.randint(1, 40))]
        k = rng.randint(1, 4)
        expected = [w for w, _ in sorted(Counter(ws).items(), key=lambda t: (-t[1], t[0]))][:k]
        assert top_k_frequent(ws, k) == expected
        assert top_k_partitioned(ws, k) == expected
    print("q23 ok")
