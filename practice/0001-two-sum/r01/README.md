# LeetCode #1 · Two Sum

- 官方题目：[打开 LeetCode #1](https://leetcode.com/problems/two-sum/description/)
- 难度：Easy
- 方向：数组与哈希
- 约束：2–10⁴ 个整数，可含负数与重复值；恰有一对不同下标满足目标。
- 作答：[work.py](work.py) · 思路：[approach.md](approach.md)

<!-- coach:results:start -->
## 提交与评审

### a01 · 提交日期未记录 · 5 分钟

**状态：失败记录**

[查看 HTML 成绩单](a01/report.html) · [代码快照](a01/solution.py) · [当时的思路](a01/approach.md)

- 测试文件：[test_solution.py](a01/test_solution.py) · [完整运行记录](a01/test-results.json)

#### 测试第 1 次 · 2026-12-13 · 失败记录

**4 通过 · 1 失败 · 0 错误 · 0 跳过**
- 运行命令：`python -m coach test 1 v01`

|用例|结果|耗时（秒）|
|---|---|---:|
|test_two_sum_returns_two_distinct_valid_indices[nums0-9]|通过|0.000|
|test_two_sum_returns_two_distinct_valid_indices[nums1-3]|通过|0.000|
|test_two_sum_returns_two_distinct_valid_indices[nums2-0]|通过|0.000|
|test_two_sum_returns_two_distinct_valid_indices[nums3-6]|失败|0.000|
|test_two_sum_returns_two_distinct_valid_indices[nums4-19997]|通过|2.683|

失败详情：
- `test_two_sum_returns_two_distinct_valid_indices[nums3-6]`：assert 0 != 0



- 评分：**35/100**（作品质量 35/100） · 尚未通过
- 五项：正确性 1/4 · 效率 2/4 · Python 3/4 · 沟通 1/4 · 测试 0/4
- 时间复杂度：两层循环，最坏时间复杂度 O(n^2)。
- 空间复杂度：除返回两个下标所需的 O(1) 输出空间外，额外空间 O(1)。
- **测试证据：**针对归档快照运行 `uvx --from &#x27;pytest&gt;=8,&lt;10&#x27; pytest -q practice/0001-two-sum/2026-12-09/v01/test_solution.py`：5 项中 4 项通过，1 项失败。失败输入 nums=[3,3], target=6，实际返回 [0,0]，下标相同，不符合题目要求。示例、长度为 2 的输入、负数输入和长度 10000 的输入通过。10k 用例随整套测试在 2.71 秒内完成。首次尝试 `python -m pytest` 因当前 Python 未安装 pytest 失败；改用 uvx 隔离运行，未修改全局 Python 环境。
- **做得好的地方：**用嵌套循环直接枚举候选组合，写法直观；常规示例、负数和小规模用例都能找到有效答案。
- **主要问题：**循环允许 i 和 j 相同。反例 nums=[3,3], target=6 时先返回 [0,0]，重复使用同一个元素，导致答案错误。
- **可改进项：**保留这份首稿；请自行修改候选组合的检查方式，保证两个下标不同，再运行五项测试，尤其确认重复值用例通过，并解释该方法是否满足 10^4 约束下的效率要求。
- **Python 笔记：**类型标注 `List[int]` 只描述预期类型，不会在运行时验证返回值满足题意；下标范围、下标不同和元素和等约束仍需通过测试显式检查。
- **参考与取舍：**Doocs Two Sum 题解可访问，给出哈希表查找已见补数的方法，平均时间 O(n)、额外空间 O(n)，并特别说明先查后插以避免复用同一下标。灵茶精选链接只返回页面栏目标题，未能读取正文。参考资料是在提交快照后由评审者读取，未在独立提交前提供给学习者，因此不计学习者查阅扣分。

### a02 · 2026-12-14 · 5 分钟

**状态：失败记录**

[查看 HTML 成绩单](a02/report.html) · [代码快照](a02/solution.py) · [当时的思路](a02/approach.md)

- 测试文件：[test_solution.py](a02/test_solution.py) · [完整运行记录](a02/test-results.json)

#### 测试第 1 次 · 2026-12-14 · 失败记录

**6 通过 · 1 失败 · 0 错误 · 0 跳过**
- 运行命令：`python -m coach test 1 v02`

|用例|结果|耗时（秒）|
|---|---|---:|
|test_two_sum_returns_distinct_indices_with_target_sum[standard-example]|通过|0.000|
|test_two_sum_returns_distinct_indices_with_target_sum[learner-example-pair-after-first-index]|通过|0.000|
|test_two_sum_returns_distinct_indices_with_target_sum[two-equal-values]|通过|0.000|
|test_two_sum_returns_distinct_indices_with_target_sum[equal-values-after-first-index]|失败|0.000|
|test_two_sum_returns_distinct_indices_with_target_sum[negative-and-positive]|通过|0.000|
|test_two_sum_returns_distinct_indices_with_target_sum[two-zeroes]|通过|0.000|
|test_two_sum_returns_distinct_indices_with_target_sum[maximum-length-early-match]|通过|0.000|

失败详情：
- `test_two_sum_returns_distinct_indices_with_target_sum[equal-values-after-first-index]`：assert 1 != 1



- 评分：**41/100**（作品质量 41/100） · 尚未通过
- 五项：正确性 2/4 · 效率 1/4 · Python 2/4 · 沟通 1/4 · 测试 2/4
- 时间复杂度：最坏 O(n²)。外层最多执行 n 次，内层最多执行 n−1 次，每次做一次求和比较，调试输出也随迭代次数增长。
- 空间复杂度：算法额外空间 O(1)，除固定大小的返回列表外，仅使用循环变量；以 Python 程序本身的工作内存计，不含外部捕获的标准输出。
- **测试证据：**运行 `.venv/bin/python -m coach test 1 v02 --session r01`，7 个用例中 6 个通过、1 个失败。最小失败例 nums=[0,3,3], target=6，应返回 [1,2] 或 [2,1]，实测返回 [1,1]。长度 10000 的用例只验证了能快速命中的情况。你在草稿里放了一个正常样例，未展示对重复值和下标边界的检查。你此前说明了两层循环遍历，未解释候选下标如何保持不同，也未给出复杂度推导。
- **做得好的地方：**草稿有类型标注，也放了 [3,2,4]、目标 6 的样例。上一版失败的 [3,3]、目标 6 在这一版通过。
- **主要问题：**内层从固定下标 1 开始。外层到达 i=1 时，内层也可以从 j=1 开始，于是可能对同一个元素求和两次。
- **可改进项：**自己修正候选下标的检查，再提交下一版。验证 [0,3,3]、目标 6 能返回两个不同下标，并解释为什么你的循环始终满足这个条件。
- **Python 笔记：**range(start, stop) 会包含 start。如果 start 是固定值，循环进入下一次外层迭代时，内层起点仍是同一个值。
- **参考与取舍：**CLI 提供了 Doocs 和灵茶精选链接，两处均因环境无法解析域名而未能读取。本次复杂度判断来自已保存代码和实测用例。
<!-- coach:results:end -->
