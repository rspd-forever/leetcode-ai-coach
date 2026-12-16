# LeetCode #1 · Two Sum · Easy · Round 1

[返回本轮总览](../README.md#round-1) · [a02](#a02) · [a01](#a01)

## a02

2026-12-14 23:06:05-05:00 · 累计 5 分钟 · 0 次提示

[代码快照](attempts/a02/solution.py) · [提交时的思路](attempts/a02/approach.md) · [test_solution.py](attempts/a02/test_solution.py) · [测试原始记录](attempts/a02/test-results.json)

### 第 2 次测试 · 2026-12-15 · 6/7 通过 · 1 失败

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|Basic|nums = [2, 7, 11, 15], target = 9|[0, 1] 或 [1, 0]|[0, 1]|0.000 s|✅ 通过|
|Last two|nums = [3, 2, 4], target = 6|[1, 2] 或 [2, 1]|[1, 2]|0.000 s|✅ 通过|
|Equal pair|nums = [3, 3], target = 6|[0, 1] 或 [1, 0]|[0, 1]|0.000 s|✅ 通过|
|Equal last two|nums = [0, 3, 3], target = 6|[1, 2] 或 [2, 1]|[1, 1]|0.000 s|❌ 失败|
|Opposites|nums = [-3, 4, 3, 90], target = 0|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|
|Two zeros|nums = [0, 1, 0], target = 0|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|
|10K early match|nums = [1, 2, *range(100, 10098)], target = 3|[0, 1] 或 [1, 0]|[0, 1]|0.000 s|✅ 通过|

#### 异常与失败详情

- **❌ 失败**　Equal last two — Failed: 下标 1 被使用了两次，题目要求两个不同的下标。

运行命令　<code>python -m coach test 1 a02</code>

<details><summary>第 1 次测试 · 2026-12-14 · 6/7 通过 · 1 失败</summary>

|用例|耗时|结果|
|---|---|---|
|Basic|0.000 s|✅ 通过|
|Last two|0.000 s|✅ 通过|
|Equal pair|0.000 s|✅ 通过|
|Equal last two|0.000 s|❌ 失败|
|Opposites|0.000 s|✅ 通过|
|Two zeros|0.000 s|✅ 通过|
|10K early match|0.000 s|✅ 通过|

#### 异常与失败详情

- **❌ 失败**　Equal last two — assert 1 != 1

运行命令　<code>python -m coach test 1 v02</code>

</details>

### 教练评审 · 2026-12-14 · 41/100

|正确性|效率|Python|沟通|测试|
|---|---|---|---|---|
|2/4|1/4|2/4|1/4|2/4|

**时间复杂度**　最坏 O(n²)。外层最多执行 n 次，内层最多执行 n−1 次，每次做一次求和比较，调试输出也随迭代次数增长。

**空间复杂度**　算法额外空间 O(1)，除固定大小的返回列表外，仅使用循环变量；以 Python 程序本身的工作内存计，不含外部捕获的标准输出。

**做得好的地方**　草稿有类型标注，也放了 [3,2,4]、目标 6 的样例。上一版失败的 [3,3]、目标 6 在这一版通过。

**问题与反例**　内层从固定下标 1 开始。外层到达 i=1 时，内层也可以从 j=1 开始，于是可能对同一个元素求和两次。

**下一步**　自己修正候选下标的检查，再提交下一版。验证 [0,3,3]、目标 6 能返回两个不同下标，并解释为什么你的循环始终满足这个条件。

**Python 笔记**　range(start, stop) 会包含 start。如果 start 是固定值，循环进入下一次外层迭代时，内层起点仍是同一个值。

**参考与取舍**　CLI 提供了 Doocs 和灵茶精选链接，两处均因环境无法解析域名而未能读取。本次复杂度判断来自已保存代码和实测用例。

**评审时的测试与评分依据**　运行 `.venv/bin/python -m coach test 1 v02 --session r01`，7 个用例中 6 个通过、1 个失败。最小失败例 nums=[0,3,3], target=6，应返回 [1,2] 或 [2,1]，实测返回 [1,1]。长度 10000 的用例只验证了能快速命中的情况。你在草稿里放了一个正常样例，未展示对重复值和下标边界的检查。你此前说明了两层循环遍历，未解释候选下标如何保持不同，也未给出复杂度推导。

## a01

2026-12-13 · 累计 5 分钟 · 0 次提示

[代码快照](attempts/a01/solution.py) · [提交时的思路](attempts/a01/approach.md) · [test_solution.py](attempts/a01/test_solution.py) · [测试原始记录](attempts/a01/test-results.json)

### 第 3 次测试 · 2026-12-15 · 10/15 通过 · 5 失败

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|Basic|nums = [2, 7, 11, 15], target = 9|[0, 1] 或 [1, 0]|[0, 1]|0.000 s|✅ 通过|
|Min length|nums = [1, 2], target = 3|[0, 1] 或 [1, 0]|[1, 0]|0.000 s|✅ 通过|
|Opposites|nums = [-3, 4, 3, 90], target = 0|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|
|Equal pair|nums = [3, 3], target = 6|[0, 1] 或 [1, 0]|[0, 0]|0.000 s|❌ 失败|
|10K late match|nums = list(range(10000)), target = 19997|[9998, 9999] 或 [9999, 9998]|[9999, 9998]|2.623 s|✅ 通过|
|Two zeros|nums = [0, 0], target = 0|[0, 1] 或 [1, 0]|[0, 0]|0.000 s|❌ 失败|
|Equal negatives|nums = [-4, 8, -4], target = -8|[0, 2] 或 [2, 0]|[0, 0]|0.000 s|❌ 失败|
|Half target first|nums = [3, 2, 4], target = 6|[1, 2] 或 [2, 1]|[0, 0]|0.000 s|❌ 失败|
|Zero first|nums = [0, -5, 5], target = 0|[1, 2] 或 [2, 1]|[0, 0]|0.000 s|❌ 失败|
|Negative target|nums = [-8, -2, -6, -1], target = -9|[0, 3] 或 [3, 0]|[3, 0]|0.000 s|✅ 通过|
|Decoy duplicates|nums = [8, 8, 1, 4], target = 5|[2, 3] 或 [3, 2]|[3, 2]|0.000 s|✅ 通过|
|First and last|nums = [0, 8, 1, 7], target = 7|[0, 3] 或 [3, 0]|[3, 0]|0.000 s|✅ 通过|
|Value limits|nums = [1000000000, 1, -1000000000], target = 0|[0, 2] 或 [2, 0]|[2, 0]|0.000 s|✅ 通过|
|Max target|nums = [999999999, 4, 1], target = 1000000000|[0, 2] 或 [2, 0]|[2, 0]|0.000 s|✅ 通过|
|Min target|nums = [-1, 3, -999999999], target = -1000000000|[0, 2] 或 [2, 0]|[2, 0]|0.000 s|✅ 通过|

#### 异常与失败详情

- **❌ 失败**　Equal pair — Failed: 下标 0 被使用了两次，题目要求两个不同的下标。
- **❌ 失败**　Two zeros — Failed: 下标 0 被使用了两次，题目要求两个不同的下标。
- **❌ 失败**　Equal negatives — Failed: 下标 0 被使用了两次，题目要求两个不同的下标。
- **❌ 失败**　Half target first — Failed: 下标 0 被使用了两次，题目要求两个不同的下标。
- **❌ 失败**　Zero first — Failed: 下标 0 被使用了两次，题目要求两个不同的下标。

运行命令　<code>python -m coach test 1 a01</code>

<details><summary>第 2 次测试 · 2026-12-15 · 10/15 通过 · 5 失败</summary>

|用例|耗时|结果|
|---|---|---|
|Basic|0.000 s|✅ 通过|
|Min length|0.000 s|✅ 通过|
|Opposites|0.000 s|✅ 通过|
|Equal pair|0.000 s|❌ 失败|
|10K late match|2.660 s|✅ 通过|
|Two zeros|0.000 s|❌ 失败|
|Equal negatives|0.000 s|❌ 失败|
|Half target first|0.000 s|❌ 失败|
|Zero first|0.000 s|❌ 失败|
|Negative target|0.000 s|✅ 通过|
|Decoy duplicates|0.000 s|✅ 通过|
|First and last|0.000 s|✅ 通过|
|Value limits|0.000 s|✅ 通过|
|Max target|0.000 s|✅ 通过|
|Min target|0.000 s|✅ 通过|

#### 异常与失败详情

- **❌ 失败**　Equal pair — Failed: 输入  nums = [3, 3], target = 6<br>预期  [0, 1] 或 [1, 0]，对应 3 + 3 = 6<br>实际  [0, 0]<br>原因  下标 0 被使用了两次，题目要求两个不同的下标。
- **❌ 失败**　Two zeros — Failed: 输入  nums = [0, 0], target = 0<br>预期  [0, 1] 或 [1, 0]，对应 0 + 0 = 0<br>实际  [0, 0]<br>原因  下标 0 被使用了两次，题目要求两个不同的下标。
- **❌ 失败**　Equal negatives — Failed: 输入  nums = [-4, 8, -4], target = -8<br>预期  [0, 2] 或 [2, 0]，对应 -4 + -4 = -8<br>实际  [0, 0]<br>原因  下标 0 被使用了两次，题目要求两个不同的下标。
- **❌ 失败**　Half target first — Failed: 输入  nums = [3, 2, 4], target = 6<br>预期  [1, 2] 或 [2, 1]，对应 2 + 4 = 6<br>实际  [0, 0]<br>原因  下标 0 被使用了两次，题目要求两个不同的下标。
- **❌ 失败**　Zero first — Failed: 输入  nums = [0, -5, 5], target = 0<br>预期  [1, 2] 或 [2, 1]，对应 -5 + 5 = 0<br>实际  [0, 0]<br>原因  下标 0 被使用了两次，题目要求两个不同的下标。

运行命令　<code>python -m coach test 1 a01</code>

</details>

<details><summary>第 1 次测试 · 2026-12-13 · 4/5 通过 · 1 失败</summary>

|用例|耗时|结果|
|---|---|---|
|Basic|0.000 s|✅ 通过|
|Min length|0.000 s|✅ 通过|
|Opposites|0.000 s|✅ 通过|
|Equal pair|0.000 s|❌ 失败|
|10K late match|2.683 s|✅ 通过|

#### 异常与失败详情

- **❌ 失败**　Equal pair — assert 0 != 0

运行命令　<code>python -m coach test 1 v01</code>

</details>

### 教练评审 · 2026-12-13 · 35/100

|正确性|效率|Python|沟通|测试|
|---|---|---|---|---|
|1/4|2/4|3/4|1/4|0/4|

**时间复杂度**　两层循环，最坏时间复杂度 O(n^2)。

**空间复杂度**　除返回两个下标所需的 O(1) 输出空间外，额外空间 O(1)。

**做得好的地方**　用嵌套循环直接枚举候选组合，写法直观；常规示例、负数和小规模用例都能找到有效答案。

**问题与反例**　循环允许 i 和 j 相同。反例 nums=[3,3], target=6 时先返回 [0,0]，重复使用同一个元素，导致答案错误。

**下一步**　保留这份首稿；请自行修改候选组合的检查方式，保证两个下标不同，再运行五项测试，尤其确认重复值用例通过，并解释该方法是否满足 10^4 约束下的效率要求。

**Python 笔记**　类型标注 `List[int]` 只描述预期类型，不会在运行时验证返回值满足题意；下标范围、下标不同和元素和等约束仍需通过测试显式检查。

**参考与取舍**　Doocs Two Sum 题解可访问，给出哈希表查找已见补数的方法，平均时间 O(n)、额外空间 O(n)，并特别说明先查后插以避免复用同一下标。灵茶精选链接只返回页面栏目标题，未能读取正文。参考资料是在提交快照后由评审者读取，未在独立提交前提供给学习者，因此不计学习者查阅扣分。

**评审时的测试与评分依据**　针对归档快照运行 `uvx --from 'pytest&gt;=8,&lt;10' pytest -q practice/0001-two-sum/2026-12-09/v01/test_solution.py`：5 项中 4 项通过，1 项失败。失败输入 nums=[3,3], target=6，实际返回 [0,0]，下标相同，不符合题目要求。示例、长度为 2 的输入、负数输入和长度 10000 的输入通过。10k 用例随整套测试在 2.71 秒内完成。首次尝试 `python -m pytest` 因当前 Python 未安装 pytest 失败；改用 uvx 隔离运行，未修改全局 Python 环境。
