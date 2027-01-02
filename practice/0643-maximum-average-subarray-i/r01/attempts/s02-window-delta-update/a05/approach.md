第一次尝试，brute force解法，loop所有的可能性，O(n) 时间复杂。然后算移动sum，更新取最大，最后那最大的sum算最大的average，5min

提交一个错误答案，用时5min，本意是减少每回重复计算每个移动slice的sum，较少时间复杂度ok，但是基于错误假设，以为新的数只要比移除的数大就行，其实这个不一定是连续更新的。有可能移出很多数。

提交这版，主要就是fix前面的问题，另外handle只有一个且是负数的情况（set sum_max to None in stead of 0). 用时10min。时间复杂度降为on，空间复杂度o1

提交。2min，fix sum max not set correcly when there window size = num lengh

沿用窗口差量更新，先用 sum 初始化首窗，并从 k 开始滑动以移除循环中的分支。本次新增用时 2 分钟。LeetCode 128/128 通过，56 ms。
