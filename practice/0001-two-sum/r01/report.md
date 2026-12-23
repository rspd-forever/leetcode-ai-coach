# LeetCode #1 · Two Sum · Round 1

**🟢 Easy** · 数组与哈希

[返回本轮总览](../README.md#round-1) · [a04 → v02](#a04) · [a03 → v01](#a03) · [a02](#a02) · [a01](#a01)

---

## 思路系列 s02 · 哈希表 / Hash Map

### a04

| 🔵 答案质量 | 🟣 面试表现 | 测试结果 |
|:---:|:---:|:---:|
| **99 / 100** | **76 / 100** | ✅ **20/20 通过** |

**算法 80/80**　正确性 40/40 · 时间 25/25 · 空间 15/15

**实现 19/20**　代码质量 9/10 · Python 风格 10/10

#### 🟠 答案扣分明细 · 共 1 分

|位置|维度|原因与建议|扣分|
|---|---|---|---:|
|[L7](attempts/s02-%E5%93%88%E5%B8%8C%E8%A1%A8-hash-map/a04/solution.py#L7)|代码质量|`res` 看起来像最终结果。用 `index_by_value` 能直接看出字典按值保存下标。|**−1**|

<details><summary>🟣 面试分怎么算 · 75.5 分（四舍五入为 76 分）</summary>

|维度|得分|依据|
|---|---:|---|
|答案质量|49.5/50|答案分 × 50%|
|独立性|10/20|2 次提示，辅助只在本项计入|
|表达|8/15|“主要就是运用了hash table，节省时间”点出了方法和目标。还需解释先查后写如何避免重复下标，以及平均 O(n) 的由来。|
|自主测试|5/10|你用提示中的重复值示例打印了结果。断言和 7,465 组交叉验证由教练补充。|
|时间管理|3/5|Easy 题累计主动用时 30 分钟，包含多次迭代。按本次面试训练节奏酌评。|

</details>

<details><summary>✅ 20/20 通过 · 答案 99/100 · 面试 76/100 · 测试与评审</summary>

2026-12-16 21:32:25-05:00 · 累计 30 分钟 · 2 次提示

[代码快照](attempts/s02-%E5%93%88%E5%B8%8C%E8%A1%A8-hash-map/a04/solution.py) · [提交时的思路](attempts/s02-%E5%93%88%E5%B8%8C%E8%A1%A8-hash-map/a04/approach.md) · [test_solution.py](attempts/s02-%E5%93%88%E5%B8%8C%E8%A1%A8-hash-map/a04/test_solution.py) · [测试原始记录](attempts/s02-%E5%93%88%E5%B8%8C%E8%A1%A8-hash-map/a04/test-results.json)

### ✅ 第 1 次测试 · 2026-12-16 · 20/20 通过

<details><summary>查看全部 20 个测试用例</summary>

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|example|nums = [2, 7, 11, 15], target = 9|[0, 1] 或 [1, 0]|[0, 1]|0.000 s|✅ 通过|
|minimum length|nums = [1, 2], target = 3|[0, 1] 或 [1, 0]|[0, 1]|0.000 s|✅ 通过|
|opposite signs|nums = [-3, 4, 3, 90], target = 0|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|
|equal pair|nums = [3, 3], target = 6|[0, 1] 或 [1, 0]|[0, 1]|0.000 s|✅ 通过|
|10K late match|nums = list(range(10000)), target = 19997|[9998, 9999] 或 [9999, 9998]|[9998, 9999]|0.001 s|✅ 通过|
|equal ends|nums = [3, 0, 3], target = 6|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|
|equal last two|nums = [0, 3, 3], target = 6|[1, 2] 或 [2, 1]|[1, 2]|0.000 s|✅ 通过|
|two zeros apart|nums = [0, 1, 0], target = 0|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|
|10K early match|nums = [1, 2, *range(100, 10098)], target = 3|[0, 1] 或 [1, 0]|[0, 1]|0.000 s|✅ 通过|
|two zeros|nums = [0, 0], target = 0|[0, 1] 或 [1, 0]|[0, 1]|0.000 s|✅ 通过|
|negative duplicates|nums = [-4, 8, -4], target = -8|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|
|half target first|nums = [3, 2, 4], target = 6|[1, 2] 或 [2, 1]|[1, 2]|0.000 s|✅ 通过|
|zero before opposit…|nums = [0, -5, 5], target = 0|[1, 2] 或 [2, 1]|[1, 2]|0.000 s|✅ 通过|
|negative target|nums = [-8, -2, -6, -1], target = -9|[0, 3] 或 [3, 0]|[0, 3]|0.000 s|✅ 通过|
|unrelated duplicates|nums = [8, 8, 1, 4], target = 5|[2, 3] 或 [3, 2]|[2, 3]|0.000 s|✅ 通过|
|zero and last|nums = [0, 8, 1, 7], target = 7|[0, 3] 或 [3, 0]|[0, 3]|0.000 s|✅ 通过|
|value limits|nums = [1000000000, 1, -1000000000], target = 0|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|
|maximum target|nums = [999999999, 4, 1], target = 1000000000|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|
|minimum target|nums = [-1, 3, -999999999], target = -1000000000|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|
|small arrays|n = 2..5, values = -2..2, unique pair|7,465 matches with brute force|7,465 matches with brute force|0.011 s|✅ 通过|

运行命令　<code>python -m coach test 1 a04</code>

</details>

<details><summary>原评分 · 用于复习安排</summary>

### 📊 原评分 · 67/100 · 2026-12-16

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🟢 **4/4**|🔵 **3/4**|🔵 **3/4**|🟠 **2/4**|🟠 **2/4**|

辅助扣分前的质量分为 79/100。

</details>

#### 代码点评

**🟢 做得好的地方**　进入第 i 轮时，res 只保存先前出现过的数及其下标。因此命中时已有下标严格小于 i。对任意有效配对，遍历到较晚的下标时，另一个值已在字典里。

**🟠 问题与反例**　当前用例未发现正确性错误。res 这个名称没有直接说明字典存储的内容，面试口述也缺少先查后写的理由。

> **💡 下一步**　用 [3,3]、目标 6 口述两轮查找时的字典内容，说明为何不会把下标 0 使用两次，并解释额外空间的来源。

#### 复杂度与取舍

**时间复杂度**　平均 O(n)。最多遍历 n 项，每项进行常数次字典查询和写入，按平均查找和摊销插入均为常数计。万项末尾命中单次实测 0.001 s，上一版为 1.548 s，计时精度为毫秒。

**空间复杂度**　额外空间 O(n)。若答案出现在末尾且之前的数各不相同，字典最多保存 n−1 个键值对。返回的两个下标只占常数空间。

**参考与取舍**　与 Doocs 的单遍哈希表思路一致。与 a03 相比，平均时间由平方级降至线性，额外空间由常数级增至线性。灵茶精选的指定链接此前只读到题面和提示，未核实文章正文。

> [!NOTE]
> **Python 笔记**　enumerate(nums) 同时提供下标和值。rem in res 判断键是否存在，即使对应的下标是 0 也能正确命中。

<details><summary>评审时的测试与评分依据</summary>

运行 `.venv/bin/python -m coach test 1 a04 --session r01`，20/20 通过。18 个回归用例覆盖最短数组、重复值、正负数、数值边界与万项首尾命中。学习者在主程序用提示中的 [3,0,3]、目标 6 打印结果，教练补充断言，实测 [0,2]。另用暴力枚举交叉核验 7,465 组唯一解输入，全部一致。学习者说“主要就是运用了hash table，节省时间”，指出了工具和目的，尚未说明键值含义、操作顺序与复杂度推导。测试分依据学习者自己的测试，教练增加的用例单独记录。两次提示共扣 12 分。

</details>

</details>

---

## 思路系列 s01 · 双重循环 / Nested Loops

### a03

<details><summary>✅ 18/18 通过 · 原评分 74/100 · 测试与评审</summary>

2026-12-15 22:52:09-05:00 · 累计 5 分钟 · 0 次提示

[代码快照](attempts/s01-%E5%8F%8C%E9%87%8D%E5%BE%AA%E7%8E%AF-nested-loops/a03/solution.py) · [提交时的思路](attempts/s01-%E5%8F%8C%E9%87%8D%E5%BE%AA%E7%8E%AF-nested-loops/a03/approach.md) · [test_solution.py](attempts/s01-%E5%8F%8C%E9%87%8D%E5%BE%AA%E7%8E%AF-nested-loops/a03/test_solution.py) · [测试原始记录](attempts/s01-%E5%8F%8C%E9%87%8D%E5%BE%AA%E7%8E%AF-nested-loops/a03/test-results.json)

### ✅ 第 1 次测试 · 2026-12-15 · 18/18 通过

<details><summary>查看全部 18 个测试用例</summary>

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|example|nums = [2, 7, 11, 15], target = 9|[0, 1] 或 [1, 0]|[0, 1]|0.000 s|✅ 通过|
|minimum length|nums = [1, 2], target = 3|[0, 1] 或 [1, 0]|[0, 1]|0.000 s|✅ 通过|
|opposite signs|nums = [-3, 4, 3, 90], target = 0|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|
|equal pair|nums = [3, 3], target = 6|[0, 1] 或 [1, 0]|[0, 1]|0.000 s|✅ 通过|
|10K late match|nums = list(range(10000)), target = 19997|[9998, 9999] 或 [9999, 9998]|[9998, 9999]|1.548 s|✅ 通过|
|equal last two|nums = [0, 3, 3], target = 6|[1, 2] 或 [2, 1]|[1, 2]|0.000 s|✅ 通过|
|two zeros apart|nums = [0, 1, 0], target = 0|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|
|10K early match|nums = [1, 2, *range(100, 10098)], target = 3|[0, 1] 或 [1, 0]|[0, 1]|0.000 s|✅ 通过|
|two zeros|nums = [0, 0], target = 0|[0, 1] 或 [1, 0]|[0, 1]|0.000 s|✅ 通过|
|negative duplicates|nums = [-4, 8, -4], target = -8|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|
|half target first|nums = [3, 2, 4], target = 6|[1, 2] 或 [2, 1]|[1, 2]|0.000 s|✅ 通过|
|zero before opposit…|nums = [0, -5, 5], target = 0|[1, 2] 或 [2, 1]|[1, 2]|0.000 s|✅ 通过|
|negative target|nums = [-8, -2, -6, -1], target = -9|[0, 3] 或 [3, 0]|[0, 3]|0.000 s|✅ 通过|
|unrelated duplicates|nums = [8, 8, 1, 4], target = 5|[2, 3] 或 [3, 2]|[2, 3]|0.000 s|✅ 通过|
|zero and last|nums = [0, 8, 1, 7], target = 7|[0, 3] 或 [3, 0]|[0, 3]|0.001 s|✅ 通过|
|value limits|nums = [1000000000, 1, -1000000000], target = 0|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|
|maximum target|nums = [999999999, 4, 1], target = 1000000000|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|
|minimum target|nums = [-1, 3, -999999999], target = -1000000000|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|

运行命令　<code>python -m coach test 1 a03</code>

</details>

### 📊 原评分 · 74/100 · 2026-12-15

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🟢 **4/4**|🟠 **2/4**|🔵 **3/4**|🟠 **2/4**|🟠 **2/4**|

#### 代码点评

**🟢 做得好的地方**　内层从 i+1 起步，始终有 i &lt; j。任意两个不同下标都有唯一的升序排列，所以所有合法下标对都恰好有一次被检查的机会。

**🟠 问题与反例**　当前用例未发现正确性错误。最坏运行时间仍为平方级，尚未达到题目的进阶要求。

> **💡 下一步**　把 [3,3] 和 [0,3,3] 写成可自动判断对错的回归测试，并口述为什么不会漏掉合法下标对。

#### 复杂度与取舍

**时间复杂度**　最坏 O(n²)。每个 i 对应 n−1−i 个候选，最坏共 n(n−1)/2 次检查。n=10000 时最多 49,995,000 次。本次删除输出降低单次迭代成本，枚举次数相同。

**空间复杂度**　额外空间 O(1)。range 按需生成下标，循环只保存固定数量的变量，返回列表长度为 2。外部日志存储另计。

**参考与取舍**　Doocs 的参考实现以 O(n) 额外空间换取期望 O(n) 时间。当前版本节省辅助空间。灵茶精选链接返回题面和提示，未取得该篇题解正文。

> [!NOTE]
> **Python 笔记**　range 的右端点不包含在结果中。i 到达最后一个下标时，range(i+1, len(nums)) 为空，内层自然结束。

<details><summary>评审时的测试与评分依据</summary>

运行 `.venv/bin/python -m coach test 1 a03 --session r01`，18/18 通过。学习者在主程序选择了 [3,3]，目标 6，返回 [0,1]，示例只打印结果。教练补充断言和回归测试，包括 [0,3,3]，目标 6，预期 [1,2] 或 [2,1]，实际 [1,2]，以及负数、数值边界、万项首尾命中。万项末尾命中实测 1.548 s，与移除调试输出前的 16.145 s 相比，18 项返回值全部一致。 学习者解释“把第二层loop变成动态推进，避免了重复利用某个元素”，说明了修改目的，尚缺完整性和复杂度推导。已移除内层调试输出，示例输出位于主程序入口。

</details>

</details>

### a02

<details><summary>❌ 6/7 通过 · 1 失败 · 原评分 41/100 · 测试与评审</summary>

2026-12-14 23:06:05-05:00 · 累计 5 分钟 · 0 次提示

[代码快照](attempts/s01-%E5%8F%8C%E9%87%8D%E5%BE%AA%E7%8E%AF-nested-loops/a02/solution.py) · [提交时的思路](attempts/s01-%E5%8F%8C%E9%87%8D%E5%BE%AA%E7%8E%AF-nested-loops/a02/approach.md) · [test_solution.py](attempts/s01-%E5%8F%8C%E9%87%8D%E5%BE%AA%E7%8E%AF-nested-loops/a02/test_solution.py) · [测试原始记录](attempts/s01-%E5%8F%8C%E9%87%8D%E5%BE%AA%E7%8E%AF-nested-loops/a02/test-results.json)

### ❌ 第 2 次测试 · 2026-12-15 · 6/7 通过 · 1 失败

<details><summary>查看全部 7 个测试用例</summary>

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|Basic|nums = [2, 7, 11, 15], target = 9|[0, 1] 或 [1, 0]|[0, 1]|0.000 s|✅ 通过|
|Last two|nums = [3, 2, 4], target = 6|[1, 2] 或 [2, 1]|[1, 2]|0.000 s|✅ 通过|
|Equal pair|nums = [3, 3], target = 6|[0, 1] 或 [1, 0]|[0, 1]|0.000 s|✅ 通过|
|Equal last two|nums = [0, 3, 3], target = 6|[1, 2] 或 [2, 1]|[1, 1]|0.000 s|❌ 失败|
|Opposites|nums = [-3, 4, 3, 90], target = 0|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|
|Two zeros|nums = [0, 1, 0], target = 0|[0, 2] 或 [2, 0]|[0, 2]|0.000 s|✅ 通过|
|10K early match|nums = [1, 2, *range(100, 10098)], target = 3|[0, 1] 或 [1, 0]|[0, 1]|0.000 s|✅ 通过|

运行命令　<code>python -m coach test 1 a02</code>

</details>

> [!WARNING]
> **未通过的用例**
>
> - **❌ 失败**　Equal last two — Failed: 下标 1 被使用了两次，题目要求两个不同的下标。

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

运行命令　<code>python -m coach test 1 v02</code>

> [!WARNING]
> **未通过的用例**
>
> - **❌ 失败**　Equal last two — assert 1 != 1

</details>

### 📊 原评分 · 41/100 · 2026-12-14

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🟠 **2/4**|🔴 **1/4**|🟠 **2/4**|🔴 **1/4**|🟠 **2/4**|

#### 代码点评

**🟢 做得好的地方**　草稿有类型标注，也放了 [3,2,4]、目标 6 的样例。上一版失败的 [3,3]、目标 6 在这一版通过。

**🟠 问题与反例**　内层从固定下标 1 开始。外层到达 i=1 时，内层也可以从 j=1 开始，于是可能对同一个元素求和两次。

> **💡 下一步**　自己修正候选下标的检查，再提交下一版。验证 [0,3,3]、目标 6 能返回两个不同下标，并解释为什么你的循环始终满足这个条件。

#### 复杂度与取舍

**时间复杂度**　最坏 O(n²)。外层最多执行 n 次，内层最多执行 n−1 次，每次做一次求和比较，调试输出也随迭代次数增长。

**空间复杂度**　算法额外空间 O(1)，除固定大小的返回列表外，仅使用循环变量；以 Python 程序本身的工作内存计，不含外部捕获的标准输出。

**参考与取舍**　CLI 提供了 Doocs 和灵茶精选链接，两处均因环境无法解析域名而未能读取。本次复杂度判断来自已保存代码和实测用例。

> [!NOTE]
> **Python 笔记**　range(start, stop) 会包含 start。如果 start 是固定值，循环进入下一次外层迭代时，内层起点仍是同一个值。

<details><summary>评审时的测试与评分依据</summary>

运行 `.venv/bin/python -m coach test 1 v02 --session r01`，7 个用例中 6 个通过、1 个失败。最小失败例 nums=[0,3,3], target=6，应返回 [1,2] 或 [2,1]，实测返回 [1,1]。长度 10000 的用例只验证了能快速命中的情况。你在草稿里放了一个正常样例，未展示对重复值和下标边界的检查。你此前说明了两层循环遍历，未解释候选下标如何保持不同，也未给出复杂度推导。

</details>

</details>

### a01

<details><summary>❌ 10/15 通过 · 5 失败 · 原评分 35/100 · 测试与评审</summary>

2026-12-13 · 累计 5 分钟 · 0 次提示

[代码快照](attempts/s01-%E5%8F%8C%E9%87%8D%E5%BE%AA%E7%8E%AF-nested-loops/a01/solution.py) · [提交时的思路](attempts/s01-%E5%8F%8C%E9%87%8D%E5%BE%AA%E7%8E%AF-nested-loops/a01/approach.md) · [test_solution.py](attempts/s01-%E5%8F%8C%E9%87%8D%E5%BE%AA%E7%8E%AF-nested-loops/a01/test_solution.py) · [测试原始记录](attempts/s01-%E5%8F%8C%E9%87%8D%E5%BE%AA%E7%8E%AF-nested-loops/a01/test-results.json)

### ❌ 第 3 次测试 · 2026-12-15 · 10/15 通过 · 5 失败

<details><summary>查看全部 15 个测试用例</summary>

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

运行命令　<code>python -m coach test 1 a01</code>

</details>

> [!WARNING]
> **未通过的用例**
>
> - **❌ 失败**　Equal pair — Failed: 下标 0 被使用了两次，题目要求两个不同的下标。
> - **❌ 失败**　Two zeros — Failed: 下标 0 被使用了两次，题目要求两个不同的下标。
> - **❌ 失败**　Equal negatives — Failed: 下标 0 被使用了两次，题目要求两个不同的下标。
> - **❌ 失败**　Half target first — Failed: 下标 0 被使用了两次，题目要求两个不同的下标。
> - **❌ 失败**　Zero first — Failed: 下标 0 被使用了两次，题目要求两个不同的下标。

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

运行命令　<code>python -m coach test 1 a01</code>

> [!WARNING]
> **未通过的用例**
>
> - **❌ 失败**　Equal pair — Failed: 输入  nums = [3, 3], target = 6<br>预期  [0, 1] 或 [1, 0]，对应 3 + 3 = 6<br>实际  [0, 0]<br>原因  下标 0 被使用了两次，题目要求两个不同的下标。
> - **❌ 失败**　Two zeros — Failed: 输入  nums = [0, 0], target = 0<br>预期  [0, 1] 或 [1, 0]，对应 0 + 0 = 0<br>实际  [0, 0]<br>原因  下标 0 被使用了两次，题目要求两个不同的下标。
> - **❌ 失败**　Equal negatives — Failed: 输入  nums = [-4, 8, -4], target = -8<br>预期  [0, 2] 或 [2, 0]，对应 -4 + -4 = -8<br>实际  [0, 0]<br>原因  下标 0 被使用了两次，题目要求两个不同的下标。
> - **❌ 失败**　Half target first — Failed: 输入  nums = [3, 2, 4], target = 6<br>预期  [1, 2] 或 [2, 1]，对应 2 + 4 = 6<br>实际  [0, 0]<br>原因  下标 0 被使用了两次，题目要求两个不同的下标。
> - **❌ 失败**　Zero first — Failed: 输入  nums = [0, -5, 5], target = 0<br>预期  [1, 2] 或 [2, 1]，对应 -5 + 5 = 0<br>实际  [0, 0]<br>原因  下标 0 被使用了两次，题目要求两个不同的下标。

</details>

<details><summary>第 1 次测试 · 2026-12-13 · 4/5 通过 · 1 失败</summary>

|用例|耗时|结果|
|---|---|---|
|Basic|0.000 s|✅ 通过|
|Min length|0.000 s|✅ 通过|
|Opposites|0.000 s|✅ 通过|
|Equal pair|0.000 s|❌ 失败|
|10K late match|2.683 s|✅ 通过|

运行命令　<code>python -m coach test 1 v01</code>

> [!WARNING]
> **未通过的用例**
>
> - **❌ 失败**　Equal pair — assert 0 != 0

</details>

### 📊 原评分 · 35/100 · 2026-12-13

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🔴 **1/4**|🟠 **2/4**|🔵 **3/4**|🔴 **1/4**|🔴 **0/4**|

#### 代码点评

**🟢 做得好的地方**　用嵌套循环直接枚举候选组合，写法直观；常规示例、负数和小规模用例都能找到有效答案。

**🟠 问题与反例**　循环允许 i 和 j 相同。反例 nums=[3,3], target=6 时先返回 [0,0]，重复使用同一个元素，导致答案错误。

> **💡 下一步**　保留这份首稿；请自行修改候选组合的检查方式，保证两个下标不同，再运行五项测试，尤其确认重复值用例通过，并解释该方法是否满足 10^4 约束下的效率要求。

#### 复杂度与取舍

**时间复杂度**　两层循环，最坏时间复杂度 O(n^2)。

**空间复杂度**　除返回两个下标所需的 O(1) 输出空间外，额外空间 O(1)。

**参考与取舍**　Doocs Two Sum 题解可访问，给出哈希表查找已见补数的方法，平均时间 O(n)、额外空间 O(n)，并特别说明先查后插以避免复用同一下标。灵茶精选链接只返回页面栏目标题，未能读取正文。参考资料是在提交快照后由评审者读取，未在独立提交前提供给学习者，因此不计学习者查阅扣分。

> [!NOTE]
> **Python 笔记**　类型标注 `List[int]` 只描述预期类型，不会在运行时验证返回值满足题意；下标范围、下标不同和元素和等约束仍需通过测试显式检查。

<details><summary>评审时的测试与评分依据</summary>

针对归档快照运行 `uvx --from 'pytest&gt;=8,&lt;10' pytest -q practice/0001-two-sum/2026-12-09/v01/test_solution.py`：5 项中 4 项通过，1 项失败。失败输入 nums=[3,3], target=6，实际返回 [0,0]，下标相同，不符合题目要求。示例、长度为 2 的输入、负数输入和长度 10000 的输入通过。10k 用例随整套测试在 2.71 秒内完成。首次尝试 `python -m pytest` 因当前 Python 未安装 pytest 失败；改用 uvx 隔离运行，未修改全局 Python 环境。

</details>

</details>
