"""Blank Python interfaces. No solution logic is supplied."""

METHODS = {
    1: "twoSum(self, nums: list[int], target: int) -> list[int]",
    217: "containsDuplicate(self, nums: list[int]) -> bool",
    49: "groupAnagrams(self, strs: list[str]) -> list[list[str]]",
    238: "productExceptSelf(self, nums: list[int]) -> list[int]",
    560: "subarraySum(self, nums: list[int], k: int) -> int",
    128: "longestConsecutive(self, nums: list[int]) -> int",
    125: "isPalindrome(self, s: str) -> bool",
    167: "twoSum(self, numbers: list[int], target: int) -> list[int]",
    15: "threeSum(self, nums: list[int]) -> list[list[int]]",
    11: "maxArea(self, height: list[int]) -> int",
    42: "trap(self, height: list[int]) -> int",
    643: "findMaxAverage(self, nums: list[int], k: int) -> float",
    3: "lengthOfLongestSubstring(self, s: str) -> int",
    209: "minSubArrayLen(self, target: int, nums: list[int]) -> int",
    424: "characterReplacement(self, s: str, k: int) -> int",
    76: "minWindow(self, s: str, t: str) -> str",
    704: "search(self, nums: list[int], target: int) -> int",
    35: "searchInsert(self, nums: list[int], target: int) -> int",
    33: "search(self, nums: list[int], target: int) -> int",
    875: "minEatingSpeed(self, piles: list[int], h: int) -> int",
    275: "hIndex(self, citations: list[int]) -> int",
    4: "findMedianSortedArrays(self, nums1: list[int], nums2: list[int]) -> float",
    20: "isValid(self, s: str) -> bool",
    739: "dailyTemperatures(self, temperatures: list[int]) -> list[int]",
    150: "evalRPN(self, tokens: list[str]) -> int",
    239: "maxSlidingWindow(self, nums: list[int], k: int) -> list[int]",
    206: "reverseList(self, head: ListNode | None) -> ListNode | None",
    21: "mergeTwoLists(self, list1: ListNode | None, list2: ListNode | None) -> ListNode | None",
    2: "addTwoNumbers(self, l1: ListNode | None, l2: ListNode | None) -> ListNode | None",
    19: "removeNthFromEnd(self, head: ListNode | None, n: int) -> ListNode | None",
    104: "maxDepth(self, root: TreeNode | None) -> int",
    226: "invertTree(self, root: TreeNode | None) -> TreeNode | None",
    102: "levelOrder(self, root: TreeNode | None) -> list[list[int]]",
    98: "isValidBST(self, root: TreeNode | None) -> bool",
    105: "buildTree(self, preorder: list[int], inorder: list[int]) -> TreeNode | None",
    124: "maxPathSum(self, root: TreeNode | None) -> int",
    733: "floodFill(self, image: list[list[int]], sr: int, sc: int, color: int) -> list[list[int]]",
    200: "numIslands(self, grid: list[list[str]]) -> int",
    994: "orangesRotting(self, grid: list[list[int]]) -> int",
    207: "canFinish(self, numCourses: int, prerequisites: list[list[int]]) -> bool",
    127: "ladderLength(self, beginWord: str, endWord: str, wordList: list[str]) -> int",
    1046: "lastStoneWeight(self, stones: list[int]) -> int",
    215: "findKthLargest(self, nums: list[int], k: int) -> int",
    347: "topKFrequent(self, nums: list[int], k: int) -> list[int]",
    973: "kClosest(self, points: list[list[int]], k: int) -> list[list[int]]",
    23: "mergeKLists(self, lists: list[ListNode | None]) -> ListNode | None",
    78: "subsets(self, nums: list[int]) -> list[list[int]]",
    46: "permute(self, nums: list[int]) -> list[list[int]]",
    39: "combinationSum(self, candidates: list[int], target: int) -> list[list[int]]",
    79: "exist(self, board: list[list[str]], word: str) -> bool",
    51: "solveNQueens(self, n: int) -> list[list[str]]",
    70: "climbStairs(self, n: int) -> int",
    198: "rob(self, nums: list[int]) -> int",
    322: "coinChange(self, coins: list[int], amount: int) -> int",
    300: "lengthOfLIS(self, nums: list[int]) -> int",
    1143: "longestCommonSubsequence(self, text1: str, text2: str) -> int",
    72: "minDistance(self, word1: str, word2: str) -> int",
}
DESIGN = {
    155: ("MinStack", (
        "__init__(self) -> None", "push(self, val: int) -> None", "pop(self) -> None",
        "top(self) -> int", "getMin(self) -> int",
    )),
    146: ("LRUCache", (
        "__init__(self, capacity: int) -> None", "get(self, key: int) -> int",
        "put(self, key: int, value: int) -> None",
    )),
}


def scaffold(pid):
    if pid in DESIGN:
        name, methods = DESIGN[pid]
    elif pid in METHODS:
        name, methods = "Solution", [METHODS[pid]]
    else:
        return ""
    prefix = "from __future__ import annotations\n\n\n" if "Node" in methods[0] else ""
    definitions = "\n\n".join(f"    def {signature}:\n        pass" for signature in methods)
    return f"{prefix}class {name}:\n{definitions}\n"
