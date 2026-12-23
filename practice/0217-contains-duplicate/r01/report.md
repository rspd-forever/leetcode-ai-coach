# LeetCode #217 · Contains Duplicate · Round 1

**🟢 Easy** · 数组与哈希

[返回本轮总览](../README.md#round-1) · [a03 → v03](#a03) · [a02 → v02](#a02) · [a01 → v01](#a01)

---

## 思路系列 s02 · 逐项维护已见集合 / Incremental Seen Set

### a03

| 🔵 答案质量 | 🟣 面试表现 | 测试结果 |
|:---:|:---:|:---:|
| **100 / 100** | **91 / 100** | ✅ **17/17 通过** |

**算法 80/80**　正确性 40/40 · 时间 25/25 · 空间 15/15

**实现 20/20**　代码质量 10/10 · Python 风格 10/10

<details><summary>🟣 面试分怎么算 · 91 分（四舍五入为 91 分）</summary>

|维度|得分|依据|
|---|---:|---|
|答案质量|50/50|答案分 × 50%|
|独立性|20/20|0 次提示，辅助只在本项计入|
|表达|12/15|说明了要保存遍历过的元素，提出 O(n) 目标。还可以从集合查找和插入的成本推出平均时间。|
|自主测试|4/10|草稿附有 [1, 2, 3, 1] 的打印示例，教练运行得到 True。草稿未写预期断言或无重复对照。报告中的 17 项为教练测试。|
|时间管理|5/5|累计主动用时 3 分钟，完成了另一种实现。|

</details>

<details><summary>✅ 17/17 通过 · 答案 100/100 · 面试 91/100 · 测试与评审</summary>

2026-12-18 22:14:06-05:00 · 累计 3 分钟 · 0 次提示

[代码快照](attempts/s02-%E9%80%90%E9%A1%B9%E7%BB%B4%E6%8A%A4%E5%B7%B2%E8%A7%81%E9%9B%86%E5%90%88-incremental-seen-set/a03/solution.py) · [提交时的思路](attempts/s02-%E9%80%90%E9%A1%B9%E7%BB%B4%E6%8A%A4%E5%B7%B2%E8%A7%81%E9%9B%86%E5%90%88-incremental-seen-set/a03/approach.md) · [test_solution.py](attempts/s02-%E9%80%90%E9%A1%B9%E7%BB%B4%E6%8A%A4%E5%B7%B2%E8%A7%81%E9%9B%86%E5%90%88-incremental-seen-set/a03/test_solution.py) · [测试原始记录](attempts/s02-%E9%80%90%E9%A1%B9%E7%BB%B4%E6%8A%A4%E5%B7%B2%E8%A7%81%E9%9B%86%E5%90%88-incremental-seen-set/a03/test-results.json)

### ✅ 第 1 次测试 · 2026-12-18 · 17/17 通过

<details><summary>查看全部 17 个测试用例</summary>

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|equal ends|[1, 2, 3, 1]|True|True|0.000 s|✅ 通过|
|all distinct|[1, 2, 3, 4]|False|False|0.000 s|✅ 通过|
|many repeats|[1, 1, 1, 3, 3, 4, 3, 2, 4, 2]|True|True|0.000 s|✅ 通过|
|singleton|[0]|False|False|0.000 s|✅ 通过|
|two zeros|[0, 0]|True|True|0.000 s|✅ 通过|
|opposite signs|[-1, 1]|False|False|0.000 s|✅ 通过|
|hash collision|[-1, -2]|False|False|0.000 s|✅ 通过|
|negative repeat|[-5, 0, -5]|True|True|0.000 s|✅ 通过|
|middle pair|[5, 4, 4, 1]|True|True|0.000 s|✅ 通过|
|mixed unique|[2, 0, -1, 3]|False|False|0.000 s|✅ 通过|
|limits distinct|[-1000000000, 0, 1000000000]|False|False|0.000 s|✅ 通过|
|limit repeat|[1000000000, -1000000000, 1000000000]|True|True|0.000 s|✅ 通过|
|100k distinct|0..99999|False|False|0.004 s|✅ 通过|
|100k identical|[7] × 100000|True|True|0.000 s|✅ 通过|
|100k late repeat|0..99998, 0|True|True|0.003 s|✅ 通过|
|100k early repeat|0, 0..99998|True|True|0.000 s|✅ 通过|
|small cross check|[-1, 0, 1], lengths 1–7|3279 matches|3279 matches|0.002 s|✅ 通过|

运行命令　<code>python -m coach test 217 a03</code>

</details>

<details><summary>原评分 · 用于复习安排</summary>

### 📊 原评分 · 85/100 · 2026-12-18

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🟢 **4/4**|🟢 **4/4**|🔵 **3/4**|🔵 **3/4**|🔴 **1/4**|

</details>

#### 代码点评

**🟢 做得好的地方**　每次进入循环时，集合恰好保存已经扫描过的不同值。先判断再加入，所以命中必然来自更早的位置。循环结束时仍未命中，说明全部元素互异。

**🟠 问题与反例**　测试未发现正确性错误。可以给独立示例补充预期断言和一个无重复的对照用例。

> **💡 下一步**　用 [1, 2, 3, 1] 和 [1, 2, 3] 写两个断言。面试追问：当重复出现在第二项时，两次提交分别读取了多少项？

#### 复杂度与取舍

**时间复杂度**　平均 O(n)，找到重复即可提前返回。若检查了 k 个元素，总时间平均 O(k)，因为每次集合查找和插入的平均摊销成本是 O(1)。无重复时要读完 n 项。

**空间复杂度**　最坏额外空间 O(n)。集合存储目前已见的不同值，全不重复时保存 n 项。

**参考与取舍**　Doocs 的 Python 解法一次性构造集合并比较长度。a02 也是全量构造。a03 逐项维护集合，可在首次发现重复时停下。两版的平均时间上界及最坏额外空间都是 O(n)。灵茶精选索引未收录本题。

> [!NOTE]
> **Python 笔记**　空集合用 set()，新增元素用 add()。对这题的整数，set 的成员查找平均 O(1)，list 的成员查找最坏 O(n)。

<details><summary>评审时的测试与评分依据</summary>

运行 `.venv/bin/python -m coach test 217 a03 --session r01`，17/17 通过。12 个常规和边界用例、4 个十万元素用例通过，另外 3,279 组小数组与逐对比较基准一致。十万元素全异本次为 0.004 s，末尾重复为 0.003 s。草稿的本地示例运行得到 True。修改经历了关于 list、set 和哈希表的讨论，属于同轮迭代。独立性按系统记录的 0 次提示计分，本次未新增独立首稿。

</details>

</details>

---

## 思路系列 s01 · 集合长度比较 / Set Conversion and Length Check

### a02

<details><summary>✅ 17/17 通过 · 答案 99/100 · 面试 87/100 · 测试与评审</summary>

2026-12-18 20:40:21-05:00 · 累计 2 分钟 · 0 次提示

[代码快照](attempts/s01-%E9%9B%86%E5%90%88%E9%95%BF%E5%BA%A6%E6%AF%94%E8%BE%83-set-conversion-and-length-check/a02/solution.py) · [提交时的思路](attempts/s01-%E9%9B%86%E5%90%88%E9%95%BF%E5%BA%A6%E6%AF%94%E8%BE%83-set-conversion-and-length-check/a02/approach.md) · [test_solution.py](attempts/s01-%E9%9B%86%E5%90%88%E9%95%BF%E5%BA%A6%E6%AF%94%E8%BE%83-set-conversion-and-length-check/a02/test_solution.py) · [测试原始记录](attempts/s01-%E9%9B%86%E5%90%88%E9%95%BF%E5%BA%A6%E6%AF%94%E8%BE%83-set-conversion-and-length-check/a02/test-results.json)

| 🔵 答案质量 | 🟣 面试表现 | 测试结果 |
|:---:|:---:|:---:|
| **99 / 100** | **87 / 100** | ✅ **17/17 通过** |

**算法 80/80**　正确性 40/40 · 时间 25/25 · 空间 15/15

**实现 19/20**　代码质量 10/10 · Python 风格 9/10

#### 🟠 答案扣分明细 · 共 1 分

|位置|维度|原因与建议|扣分|
|---|---|---|---:|
|[L4](attempts/s01-%E9%9B%86%E5%90%88%E9%95%BF%E5%BA%A6%E6%AF%94%E8%BE%83-set-conversion-and-length-check/a02/solution.py#L4)|Python 风格|两个长度都是整数，直接用 `!=` 比先判断相等再取反更直观。|**−1**|

<details><summary>🟣 面试分怎么算 · 86.5 分（四舍五入为 87 分）</summary>

|维度|得分|依据|
|---|---:|---|
|答案质量|49.5/50|答案分 × 50%|
|独立性|20/20|0 次提示，辅助只在本项计入|
|表达|12/15|“一样就false，不一样就true”与去重思路对应，判断条件清楚。还缺构造集合的时间与空间推导。|
|自主测试|0/10|提交的代码和说明中未展示自行验证的输入、预期值或实际结果。下方 17 项均为教练补测。|
|时间管理|5/5|Easy 首稿用时 2 分钟，独立完成，留有充足的自测时间。|

</details>

### ✅ 第 1 次测试 · 2026-12-18 · 17/17 通过

<details><summary>查看全部 17 个测试用例</summary>

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|equal ends|[1, 2, 3, 1]|True|True|0.000 s|✅ 通过|
|all distinct|[1, 2, 3, 4]|False|False|0.000 s|✅ 通过|
|many repeats|[1, 1, 1, 3, 3, 4, 3, 2, 4, 2]|True|True|0.000 s|✅ 通过|
|singleton|[0]|False|False|0.000 s|✅ 通过|
|two zeros|[0, 0]|True|True|0.000 s|✅ 通过|
|opposite signs|[-1, 1]|False|False|0.000 s|✅ 通过|
|hash collision|[-1, -2]|False|False|0.000 s|✅ 通过|
|negative repeat|[-5, 0, -5]|True|True|0.000 s|✅ 通过|
|middle pair|[5, 4, 4, 1]|True|True|0.000 s|✅ 通过|
|mixed unique|[2, 0, -1, 3]|False|False|0.000 s|✅ 通过|
|limits distinct|[-1000000000, 0, 1000000000]|False|False|0.000 s|✅ 通过|
|limit repeat|[1000000000, -1000000000, 1000000000]|True|True|0.000 s|✅ 通过|
|100k distinct|0..99999|False|False|0.002 s|✅ 通过|
|100k identical|[7] × 100000|True|True|0.001 s|✅ 通过|
|100k late repeat|0..99998, 0|True|True|0.001 s|✅ 通过|
|100k early repeat|0, 0..99998|True|True|0.001 s|✅ 通过|
|small cross check|[-1, 0, 1], lengths 1–7|3279 matches|3279 matches|0.002 s|✅ 通过|

运行命令　<code>python -m coach test 217 a02</code>

</details>

<details><summary>原评分 · 用于复习安排</summary>

### 📊 原评分 · 78/100 · 2026-12-18

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🟢 **4/4**|🔵 **3/4**|🔵 **3/4**|🔵 **3/4**|🔴 **0/4**|

</details>

#### 代码点评

**🟢 做得好的地方**　去掉了显式分支。集合大小等于原列表长度时没有重复，not 将 True 转为 False；有重复时集合较短，结果为 True。

**🟠 问题与反例**　当前用例未发现错误。第 4 行的 not 与相等比较可以合并为一次不等比较。

> **💡 下一步**　自行构造一组有重复和一组无重复的输入，先预测再验证返回值和类型。追问：如果把 not 换成 ~，没有重复的输入会返回什么？

#### 复杂度与取舍

**时间复杂度**　平均 O(n)。构造 set 时会读取全部 n 个元素，每次插入平均摊销为常数时间。两次 len 和比较均为常数时间。即使前两个元素相同，也要处理完整输入。

**空间复杂度**　最坏额外空间 O(n)。若有 k 个不同值，临时集合保存 k 个元素；全不重复时 k = n。原列表无需复制。

**参考与取舍**　已核对 Doocs #217 的 Python 哈希表实现。你的判断与参考实现等价，平均时间和最坏额外空间均为线性，保留原列表顺序。灵茶精选索引未收录本题。

> [!NOTE]
> **Python 笔记**　not 对真值取反，结果是 bool。Python 3.15 中 ~ 作用于布尔值时按整数取反并发出弃用警告。~x 等于 -x - 1，因此 ~True 得到 -2，~False 得到 -1。两个非零整数都为真。

<details><summary>评审时的测试与评分依据</summary>

运行 `.venv/bin/python -m coach test 217 a02 --session r01`，17/17 通过，返回类型均为 bool。12 组常规与边界用例中 [0] 返回 False、[0, 0] 返回 True。4 组 10 万元素输入通过，3,279 组小数组与逐对比较结果完全一致。沿用首稿去重说明和教练回归测试，未新增自主测试或复杂度推导。此次是首稿评审后的同轮修改，未新增独立解题次数。

</details>

</details>

### a01

<details><summary>✅ 17/17 通过 · 答案 99/100 · 面试 87/100 · 测试与评审</summary>

2026-12-18 20:31:51-05:00 · 累计 2 分钟 · 0 次提示

[代码快照](attempts/s01-%E9%9B%86%E5%90%88%E9%95%BF%E5%BA%A6%E6%AF%94%E8%BE%83-set-conversion-and-length-check/a01/solution.py) · [提交时的思路](attempts/s01-%E9%9B%86%E5%90%88%E9%95%BF%E5%BA%A6%E6%AF%94%E8%BE%83-set-conversion-and-length-check/a01/approach.md) · [test_solution.py](attempts/s01-%E9%9B%86%E5%90%88%E9%95%BF%E5%BA%A6%E6%AF%94%E8%BE%83-set-conversion-and-length-check/a01/test_solution.py) · [测试原始记录](attempts/s01-%E9%9B%86%E5%90%88%E9%95%BF%E5%BA%A6%E6%AF%94%E8%BE%83-set-conversion-and-length-check/a01/test-results.json)

| 🔵 答案质量 | 🟣 面试表现 | 测试结果 |
|:---:|:---:|:---:|
| **99 / 100** | **87 / 100** | ✅ **17/17 通过** |

**算法 80/80**　正确性 40/40 · 时间 25/25 · 空间 15/15

**实现 19/20**　代码质量 10/10 · Python 风格 9/10

#### 🟠 答案扣分明细 · 共 1 分

|位置|维度|原因与建议|扣分|
|---|---|---|---:|
|[L4](attempts/s01-%E9%9B%86%E5%90%88%E9%95%BF%E5%BA%A6%E6%AF%94%E8%BE%83-set-conversion-and-length-check/a01/solution.py#L4)|Python 风格|第 4–7 行用两个分支返回布尔常量，判断本身已经产生布尔值，表达可以更直接。|**−1**|

<details><summary>🟣 面试分怎么算 · 86.5 分（四舍五入为 87 分）</summary>

|维度|得分|依据|
|---|---:|---|
|答案质量|49.5/50|答案分 × 50%|
|独立性|20/20|0 次提示，辅助只在本项计入|
|表达|12/15|“一样就false，不一样就true”与去重思路对应，判断条件清楚。还缺构造集合的时间与空间推导。|
|自主测试|0/10|提交的代码和说明中未展示自行验证的输入、预期值或实际结果。下方 17 项均为教练补测。|
|时间管理|5/5|Easy 首稿用时 2 分钟，独立完成，留有充足的自测时间。|

</details>

### ✅ 第 1 次测试 · 2026-12-18 · 17/17 通过

<details><summary>查看全部 17 个测试用例</summary>

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|equal ends|[1, 2, 3, 1]|True|True|0.000 s|✅ 通过|
|all distinct|[1, 2, 3, 4]|False|False|0.000 s|✅ 通过|
|many repeats|[1, 1, 1, 3, 3, 4, 3, 2, 4, 2]|True|True|0.000 s|✅ 通过|
|singleton|[0]|False|False|0.000 s|✅ 通过|
|two zeros|[0, 0]|True|True|0.000 s|✅ 通过|
|opposite signs|[-1, 1]|False|False|0.000 s|✅ 通过|
|hash collision|[-1, -2]|False|False|0.000 s|✅ 通过|
|negative repeat|[-5, 0, -5]|True|True|0.000 s|✅ 通过|
|middle pair|[5, 4, 4, 1]|True|True|0.000 s|✅ 通过|
|mixed unique|[2, 0, -1, 3]|False|False|0.000 s|✅ 通过|
|limits distinct|[-1000000000, 0, 1000000000]|False|False|0.000 s|✅ 通过|
|limit repeat|[1000000000, -1000000000, 1000000000]|True|True|0.000 s|✅ 通过|
|100k distinct|0..99999|False|False|0.001 s|✅ 通过|
|100k identical|[7] × 100000|True|True|0.001 s|✅ 通过|
|100k late repeat|0..99998, 0|True|True|0.001 s|✅ 通过|
|100k early repeat|0, 0..99998|True|True|0.001 s|✅ 通过|
|small cross check|[-1, 0, 1], lengths 1–7|3279 matches|3279 matches|0.002 s|✅ 通过|

运行命令　<code>python -m coach test 217 a01</code>

</details>

<details><summary>原评分 · 用于复习安排</summary>

### 📊 原评分 · 78/100 · 2026-12-18

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🟢 **4/4**|🔵 **3/4**|🔵 **3/4**|🔵 **3/4**|🔴 **0/4**|

</details>

#### 代码点评

**🟢 做得好的地方**　每个不同的整数在集合中只占一项。没有重复时集合与列表等长，有重复时至少少一项。你的两个分支覆盖了这两种情况。

**🟠 问题与反例**　当前用例未发现正确性错误。提交说明尚未包含自主验证记录，也未解释临时集合的开销。

> **💡 下一步**　自己选一组应返回 True 的输入和一组应返回 False 的输入，先写预期再运行并记录结果。面试追问：如果前两个数相同，你的实现还会读取剩余元素吗？为什么？

#### 复杂度与取舍

**时间复杂度**　平均 O(n)。构造 set 时会读取全部 n 个元素，每次插入平均摊销为常数时间。两次 len 和比较均为常数时间。即使前两个元素相同，也要处理完整输入。

**空间复杂度**　最坏额外空间 O(n)。若有 k 个不同值，临时集合保存 k 个元素；全不重复时 k = n。原列表无需复制。

**参考与取舍**　已核对 Doocs #217 的 Python 哈希表实现。你的判断与参考实现等价，平均时间和最坏额外空间均为线性，保留原列表顺序。灵茶精选索引未收录本题。

> [!NOTE]
> **Python 笔记**　len(set(nums)) 中的集合是临时对象。len 只读取已保存的大小，但调用前必须先完成集合构造。没有为集合起变量名也会占用内存。

<details><summary>评审时的测试与评分依据</summary>

运行 `.venv/bin/python -m coach test 217 a01 --session r01`，17/17 通过。12 组常规与边界用例包括 [0] 返回 False、[0, 0] 返回 True 和 [-1, -2] 返回 False。4 组十万元素输入覆盖全异、全部相同、开头重复、末尾重复。对取值为 −1、0、1，长度为 1 至 7 的全部 3,279 个数组，逐对比较基准与提交的返回值完全一致。学习者说明了去重和长度判断，未给出复杂度推导或自主测试记录。0 次提示。

</details>

</details>
