# LeetCode #125 · Valid Palindrome · Round 1

**🟢 Easy** · 双指针

[返回本轮总览](../README.md#round-1) · [a10 → v04](#a10) · [a09 → v03](#a09) · [a08 → v02](#a08) · [a07](#a07) · [a06](#a06) · [a05](#a05) · [a04](#a04) · [a03](#a03) · [a02 → v01](#a02) · [a01](#a01)

---

## 思路系列 s02 · 双指针 / Two Pointers

### a10

| 🔵 答案质量 | 🟣 面试表现 | 测试结果 |
|:---:|:---:|:---:|
| **99 / 100** | **69 / 100** | ✅ **23/23 通过** |

**算法 80/80**　正确性 40/40 · 时间 25/25 · 空间 15/15

**实现 19/20**　代码质量 10/10 · Python 风格 9/10

#### 🟠 答案扣分明细 · 共 1 分

|位置|维度|原因与建议|扣分|
|---|---|---|---:|
|[L6](attempts/s02-two-pointers/a10/solution.py#L6)|Python 风格|字符串索引已经返回 str，str(s[i]) 是冗余转换；直接调用字符串方法更清晰。|**−1**|

<details><summary>🟣 面试分怎么算 · 68.5 分（四舍五入为 69 分）</summary>

|维度|得分|依据|
|---|---:|---|
|答案质量|49.5/50|答案分 × 50%|
|独立性|5/20|3 次提示，辅助只在本项计入|
|表达|10/15|说明了在原字符串上按需跳过无效字符，不再构造过滤列表；但没有说明指针不变量、O(n) 时间和 O(1) 额外空间的推导，并把实际时间节省写成预期。|
|自主测试|0/10|本次 23 项测试均由教练补充，学习者没有记录自主提出并验证的用例，因此不计自主测试分。|
|时间管理|4/5|本次新增 5 分钟，累计 38 分钟；测试全部通过。实际运行速度未做同输入基准对比，不据此确认速度提升。|

</details>

<details><summary>✅ 23/23 通过 · 答案 99/100 · 面试 69/100 · 测试与评审</summary>

2026-12-22 22:51:54-05:00 · 累计 38 分钟 · 3 次提示

[代码快照](attempts/s02-two-pointers/a10/solution.py) · [提交时的思路](attempts/s02-two-pointers/a10/approach.md) · [test_solution.py](attempts/s02-two-pointers/a10/test_solution.py) · [测试原始记录](attempts/s02-two-pointers/a10/test-results.json)

### ✅ 第 1 次测试 · 2026-12-22 · 23/23 通过

<details><summary>查看全部 23 个测试用例</summary>

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|example palindrome|'A man, a plan, a canal: Panama'|True|True|0.029 s|✅ 通过|
|example not palindr…|'race a car'|False|False|0.027 s|✅ 通过|
|empty|''|True|True|0.029 s|✅ 通过|
|single uppercase|'Z'|True|True|0.027 s|✅ 通过|
|punctuation only|'...!?'|True|True|0.028 s|✅ 通过|
|one valid character|'!!!a!!!'|True|True|0.029 s|✅ 通过|
|punctuated palindro…|'!!!aba!!!'|True|True|0.029 s|✅ 通过|
|matching characters…|'a!!!a'|True|True|0.029 s|✅ 通过|
|mismatching charact…|'a!!!b'|False|False|0.028 s|✅ 通过|
|ignore case|'a-A'|True|True|0.029 s|✅ 通过|
|uppercase and digit|'A1'|False|False|0.029 s|✅ 通过|
|distinct uppercase|'AB'|False|False|0.028 s|✅ 通过|
|mixed case palindro…|'Aba'|True|True|0.027 s|✅ 通过|
|numeric palindrome|'12-21'|True|True|0.027 s|✅ 通过|
|letter and digit|'0p'|False|False|0.026 s|✅ 通过|
|repeated letter|'z.Z.z'|True|True|0.027 s|✅ 通过|
|middle punctuation …|'a!!a'|True|True|0.028 s|✅ 通过|
|middle punctuation …|'ab!!ba'|True|True|0.027 s|✅ 通过|
|alternating letters…|'a!b!b!a'|True|True|0.026 s|✅ 通过|
|punctuation between…|'!a.b!'|False|False|0.028 s|✅ 通过|
|limit punctuation o…|'!!!!!!!!'…'!!!!!!!!', length 200000|True|True|0.061 s|✅ 通过|
|limit palindrome|'aaaaaaaa'…'aaaaaaaa', length 200000|True|True|0.042 s|✅ 通过|
|limit mismatch|'aaaaaaaa'…'aaaaaaaB', length 200000|False|False|0.030 s|✅ 通过|

运行命令　<code>python -m coach test 125 a10</code>

</details>

<details><summary>复习基准 · 用于安排间隔</summary>

### 📊 复习基准 · 60/100 · 2026-12-22

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🟢 **4/4**|🔵 **3/4**|🔵 **3/4**|🔵 **3/4**|🔴 **0/4**|

辅助扣分前的质量分为 78/100。

</details>

#### 代码点评

**🟢 做得好的地方**　双指针直接扫描原字符串，按需跳过非字母数字字符，并在比较时统一大小写；避免了 a09 保存所有有效字符的 O(n) 额外列表。23 项回归测试全部通过。

**🟠 问题与反例**　当前测试未发现正确性问题。时间复杂度仍是 O(n)，因此「节省时间」尚未得到证明；此外，str(s[i]) 和 str(s[j]) 是冗余转换。

> **💡 下一步**　移除索引字符上的冗余 str() 转换，保留现有算法并重跑 23 项测试；若要声称实际更快，再用相同输入对 a09 和 a10 做多轮 timeit 对比。

#### 复杂度与取舍

**时间复杂度**　O(n)。i 只递增、j 只递减；两段跳过逻辑与外层比较合计至多扫描输入的线性次数，每个指针最多经过字符串长度数量级的字符。ASCII 输入下每次 isalnum/lower 操作为常数时间。相比 a09，渐进时间仍为 O(n)，不能仅凭本次测试断言实际更快。

**空间复杂度**　O(1) 额外空间。只保存 i、j 和当前两侧的单字符临时值，不创建随输入长度增长的过滤列表；与 a09 的 O(n) 字符列表相比，渐进额外空间降低。

**参考与取舍**　已读取 Doocs 在固定提交 e09a3288d01f3a7b8bbb2f5e89246844d760ce6a 的 Python 实现：https://raw.githubusercontent.com/doocs/leetcode/e09a3288d01f3a7b8bbb2f5e89246844d760ce6a/solution/0100-0199/0125.Valid%20Palindrome/Solution.py。参考解也在原字符串上使用双指针，跳过非字母数字字符并忽略大小写，时间 O(n)、额外空间 O(1)；a10 达到相同渐进界。灵茶精选索引未收录此题。

> [!NOTE]
> **Python 笔记**　字符串按索引取得的值已经是长度为 1 的 str，因此可直接使用该值的 .lower() 和 .isalnum()；str(value) 不会增加类型保证。

<details><summary>评审时的测试与评分依据</summary>

执行 .venv/bin/python -m coach test 125 a10，23 项通过、0 失败/错误/跳过，包含官方样例、空串、全标点、单个有效字符、大小写、数字、中心标点交叉及 200,000 字符输入。边界例「!!!a!!!」预期 True、实际 True；规模例 200,000 个相同字母预期 True、实际 True，首尾不匹配规模例预期 False、实际 False。测试均为教练补充。提交说明称按需处理以节省空间和时间；空间改进可由代码证明，实际速度改进尚未基准验证。

</details>

</details>

### a09

<details><summary>✅ 19/19 通过 · 答案 94/100 · 面试 67/100 · 测试与评审</summary>

2026-12-22 21:56:59-05:00 · 累计 33 分钟 · 3 次提示

[代码快照](attempts/s02-two-pointers/a09/solution.py) · [提交时的思路](attempts/s02-two-pointers/a09/approach.md) · [test_solution.py](attempts/s02-two-pointers/a09/test_solution.py) · [测试原始记录](attempts/s02-two-pointers/a09/test-results.json)

| 🔵 答案质量 | 🟣 面试表现 | 测试结果 |
|:---:|:---:|:---:|
| **94 / 100** | **67 / 100** | ✅ **19/19 通过** |

**算法 75/80**　正确性 40/40 · 时间 25/25 · 空间 10/15

**实现 19/20**　代码质量 10/10 · Python 风格 9/10

#### 🟠 答案扣分明细 · 共 6 分

|位置|维度|原因与建议|扣分|
|---|---|---|---:|
|[L4](attempts/s02-two-pointers/a09/solution.py#L4)|空间效率|过滤列表 ss 在最坏情况下保存 n 个有效字符，额外空间为 O(n)；相比 a08 直接扫描原字符串的 O(1) 空间有所退化。|**−5**|
|[L4](attempts/s02-two-pointers/a09/solution.py#L4)|Python 风格|字符串迭代得到的已经是单字符 str，str(ch) 是冗余转换；直接使用 ch.isalnum() 也更符合 Python 惯用写法。|**−1**|

<details><summary>🟣 面试分怎么算 · 67 分（四舍五入为 67 分）</summary>

|维度|得分|依据|
|---|---:|---|
|答案质量|47/50|答案分 × 50%|
|独立性|5/20|3 次提示，辅助只在本项计入|
|表达|11/15|说明了用 isalnum 替代手写白名单并保留两端指针思路，但没有解释先构造过滤列表的原因、额外空间或循环不变量。|
|自主测试|0/10|19 项测试均由教练补充；没有记录学习者自行提出或运行的测试，因此不计自主测试分。|
|时间管理|4/5|本次新增用时 10 分钟，本轮累计 33 分钟；改进后 19 项回归测试全部通过。|

</details>

### ✅ 第 1 次测试 · 2026-12-22 · 19/19 通过

<details><summary>查看全部 19 个测试用例</summary>

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|example palindrome|'A man, a plan, a canal: Panama'|True|True|0.029 s|✅ 通过|
|example not palindr…|'race a car'|False|False|0.027 s|✅ 通过|
|empty|''|True|True|0.027 s|✅ 通过|
|single uppercase|'Z'|True|True|0.029 s|✅ 通过|
|punctuation only|'...!?'|True|True|0.027 s|✅ 通过|
|one valid character|'!!!a!!!'|True|True|0.028 s|✅ 通过|
|punctuated palindro…|'!!!aba!!!'|True|True|0.028 s|✅ 通过|
|matching characters…|'a!!!a'|True|True|0.027 s|✅ 通过|
|mismatching charact…|'a!!!b'|False|False|0.028 s|✅ 通过|
|ignore case|'a-A'|True|True|0.030 s|✅ 通过|
|uppercase and digit|'A1'|False|False|0.028 s|✅ 通过|
|distinct uppercase|'AB'|False|False|0.026 s|✅ 通过|
|mixed case palindro…|'Aba'|True|True|0.027 s|✅ 通过|
|numeric palindrome|'12-21'|True|True|0.028 s|✅ 通过|
|letter and digit|'0p'|False|False|0.029 s|✅ 通过|
|repeated letter|'z.Z.z'|True|True|0.028 s|✅ 通过|
|limit filtered empty|'!!!!!!!!'…'!!!!!!!!', length 200000|True|True|0.034 s|✅ 通过|
|limit palindrome|'aaaaaaaa'…'aaaaaaaa', length 200000|True|True|0.044 s|✅ 通过|
|limit mismatch|'aaaaaaaa'…'aaaaaaaB', length 200000|False|False|0.041 s|✅ 通过|

运行命令　<code>python -m coach test 125 a09</code>

</details>

<details><summary>复习基准 · 用于安排间隔</summary>

### 📊 复习基准 · 60/100 · 2026-12-22

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🟢 **4/4**|🔵 **3/4**|🔵 **3/4**|🔵 **3/4**|🔴 **0/4**|

辅助扣分前的质量分为 78/100。

</details>

#### 代码点评

**🟢 做得好的地方**　使用内置 isalnum 判断题目定义的有效字符，并统一转成小写后比较；双指针在不匹配时可提前返回。全标点、大小写混合及 200,000 字符用例均通过。

**🟠 问题与反例**　当前测试未发现正确性问题。先构造 ss 再比较使额外空间升为 O(n)；此外 str(ch) 是冗余转换，str.isalnum(ch) 也不如 ch.isalnum() 直观。

> **💡 下一步**　删去字符上冗余的 str() 转换，保持判定结果不变，并重跑这 19 项测试。随后对照 a08 解释两版的额外空间差异。

#### 复杂度与取舍

**时间复杂度**　O(n)。列表推导式完整扫描输入一次；双指针最多比较过滤后列表的一半，最坏仍为 O(n)。

**空间复杂度**　O(n) 额外空间。ss 保存所有字母数字字符，最坏情况下长度为 n；与直接在原字符串上移动指针的 O(1) 额外空间不同。

**参考与取舍**　已读取此前核对过的 Doocs Python 参考实现：它在原字符串上用双指针跳过非字母数字字符，时间 O(n)、额外空间 O(1)。本版先构造过滤列表再用双指针，逻辑直观但额外空间为 O(n)。灵茶精选索引未收录此题。参考：https://raw.githubusercontent.com/doocs/leetcode/e09a3288d01f3a7b8bbb2f5e89246844d760ce6a/solution/0100-0199/0125.Valid%20Palindrome/Solution.py

> [!NOTE]
> **Python 笔记**　遍历字符串时 ch 已经是长度为 1 的 str，可以直接调用 ch.isalnum() 和 ch.lower()；str(ch) 不会提供额外类型保证。列表推导式会为保留下来的字符分配 O(n) 空间。

<details><summary>评审时的测试与评分依据</summary>

执行 .venv/bin/python -m coach test 125 a09 --session r01，19 项通过，0 项失败、错误或跳过。覆盖官方示例、空串、全标点、单个有效字符、大小写、数字、重复字符及 200,000 字符规模。前版失败的「...!?」现在预期 True、实际 True；最大规模回文预期 True、实际 True。19 项均为教练设计，不计入自主测试。

</details>

</details>

### a08

<details><summary>✅ 19/19 通过 · 答案 99/100 · 面试 69/100 · 测试与评审</summary>

2026-12-22 16:22:32-05:00 · 累计 23 分钟 · 3 次提示

[代码快照](attempts/s02-two-pointers/a08/solution.py) · [提交时的思路](attempts/s02-two-pointers/a08/approach.md) · [test_solution.py](attempts/s02-two-pointers/a08/test_solution.py) · [测试原始记录](attempts/s02-two-pointers/a08/test-results.json)

| 🔵 答案质量 | 🟣 面试表现 | 测试结果 |
|:---:|:---:|:---:|
| **99 / 100** | **69 / 100** | ✅ **19/19 通过** |

**算法 80/80**　正确性 40/40 · 时间 25/25 · 空间 15/15

**实现 19/20**　代码质量 10/10 · Python 风格 9/10

#### 🟠 答案扣分明细 · 共 1 分

|位置|维度|原因与建议|扣分|
|---|---|---|---:|
|[L12](attempts/s02-two-pointers/a08/solution.py#L12)|Python 风格|字符串索引已经返回 str，str(s[i]) 和 str(s[j]) 是冗余转换；可直接调用 lower()。|**−1**|

<details><summary>🟣 面试分怎么算 · 68.5 分（四舍五入为 69 分）</summary>

|维度|得分|依据|
|---|---:|---|
|答案质量|49.5/50|答案分 × 50%|
|独立性|5/20|3 次提示，辅助只在本项计入|
|表达|9/15|此前说明「从两边开始，设置两个指针，直到重合」并指出本次修复边界问题；未说明跳过无效字符的不变量或复杂度。|
|自主测试|0/10|未记录学习者自行提出或运行的测试；19 项均为教练回归测试。|
|时间管理|5/5|本次新增 5 分钟，修复上一版全标点输入的越界后，19 项回归测试全部通过；本轮累计 23 分钟。|

</details>

### ✅ 第 1 次测试 · 2026-12-22 · 19/19 通过

<details><summary>查看全部 19 个测试用例</summary>

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|example palindrome|'A man, a plan, a canal: Panama'|True|True|0.028 s|✅ 通过|
|example not palindr…|'race a car'|False|False|0.028 s|✅ 通过|
|empty|''|True|True|0.028 s|✅ 通过|
|single uppercase|'Z'|True|True|0.028 s|✅ 通过|
|punctuation only|'...!?'|True|True|0.032 s|✅ 通过|
|one valid character|'!!!a!!!'|True|True|0.028 s|✅ 通过|
|punctuated palindro…|'!!!aba!!!'|True|True|0.028 s|✅ 通过|
|matching characters…|'a!!!a'|True|True|0.026 s|✅ 通过|
|mismatching charact…|'a!!!b'|False|False|0.028 s|✅ 通过|
|ignore case|'a-A'|True|True|0.027 s|✅ 通过|
|uppercase and digit|'A1'|False|False|0.027 s|✅ 通过|
|distinct uppercase|'AB'|False|False|0.030 s|✅ 通过|
|mixed case palindro…|'Aba'|True|True|0.030 s|✅ 通过|
|numeric palindrome|'12-21'|True|True|0.028 s|✅ 通过|
|letter and digit|'0p'|False|False|0.028 s|✅ 通过|
|repeated letter|'z.Z.z'|True|True|0.027 s|✅ 通过|
|limit filtered empty|'!!!!!!!!'…'!!!!!!!!', length 200000|True|True|0.175 s|✅ 通过|
|limit palindrome|'aaaaaaaa'…'aaaaaaaa', length 200000|True|True|0.043 s|✅ 通过|
|limit mismatch|'aaaaaaaa'…'aaaaaaaB', length 200000|False|False|0.029 s|✅ 通过|

运行命令　<code>python -m coach test 125 a08</code>

</details>

<details><summary>复习基准 · 用于安排间隔</summary>

### 📊 复习基准 · 61/100 · 2026-12-22

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🟢 **4/4**|🟢 **4/4**|🔵 **3/4**|🟠 **2/4**|🔴 **0/4**|

辅助扣分前的质量分为 79/100。

</details>

#### 代码点评

**🟢 做得好的地方**　左右指针跳过无效字符时加入边界保护，并在越过字符串端点时使用空字符串哨兵；这修复了全标点输入的越界，之前的短串及 200,000 长度边界回归均通过。

**🟠 问题与反例**　当前测试未发现正确性问题。代码仍对字符串索引结果调用冗余的 str() 转换，可删去以简化字符处理。

> **💡 下一步**　删去 str(s[i]) 和 str(s[j]) 中的冗余 str()，保留大小写及指针行为，然后重跑 a08 的 19 项测试确认结果不变。面试追问：当左右指针跳过标点后相遇或交错时，为什么可以直接判定剩余部分无需比较？

#### 复杂度与取舍

**时间复杂度**　O(n)。左右指针只向中间移动，每个字符最多被检查常数次；allowed 固定包含 36 个字符，因此列表成员检查是 O(1)。

**空间复杂度**　O(1) 额外空间。allowed 的长度固定为 36，只保存常数个局部变量，不随输入长度增长。

**参考与取舍**　已读取 Doocs 的 Python 参考实现；其同样使用左右双指针，逐步跳过非字母数字字符并比较小写字符，时间 O(n)、额外空间 O(1)。参考：https://raw.githubusercontent.com/doocs/leetcode/e09a3288d01f3a7b8bbb2f5e89246844d760ce6a/solution/0100-0199/0125.Valid%20Palindrome/Solution.py。灵茶精选索引未收录此题。

> [!NOTE]
> **Python 笔记**　Python 字符串索引 s[i] 已经产生长度为 1 的 str，因此可直接写 s[i].lower()；对字符再套 str() 不会增加类型保证。Doocs 参考实现用 str.isalnum() 判断有效字符，适合按题目定义过滤字母和数字。

<details><summary>评审时的测试与评分依据</summary>

运行 .venv/bin/python -m coach test 125 a08，19 项全部通过。覆盖两个官方示例、空输入、单字符、全标点、有效字符夹在标点中、大小写、重复字符及 200,000 字符规模。上一版失败的最小反例「...!?」现在预期 True、实际 True；200,000 个标点也预期 True、实际 True。以上用例由教练设计，未将其计作学习者自主测试。

</details>

</details>

### a07

<details><summary>❌ 14/16 通过 · 2 失败 · 答案 87/100 · 面试 59/100 · 测试与评审</summary>

2026-12-21 23:05:10-05:00 · 累计 18 分钟 · 3 次提示

[代码快照](attempts/s02-two-pointers/a07/solution.py) · [提交时的思路](attempts/s02-two-pointers/a07/approach.md) · [test_solution.py](attempts/s02-two-pointers/a07/test_solution.py) · [测试原始记录](attempts/s02-two-pointers/a07/test-results.json)

| 🔵 答案质量 | 🟣 面试表现 | 测试结果 |
|:---:|:---:|:---:|
| **87 / 100** | **59 / 100** | ❌ **14/16 通过 · 2 失败** |

**算法 68/80**　正确性 28/40 · 时间 25/25 · 空间 15/15

**实现 19/20**　代码质量 10/10 · Python 风格 9/10

#### 🟠 答案扣分明细 · 共 13 分

|位置|维度|原因与建议|扣分|
|---|---|---|---:|
|[L14](attempts/s02-two-pointers/a07/solution.py#L14)|正确性|左指针遇到无效字符时只检查 i &lt; len(s)；当 i 已在最后一个字符时仍会递增并立即读取 s[len(s)]，全标点输入因此触发 IndexError。|**−12**|
|[L12](attempts/s02-two-pointers/a07/solution.py#L12)|Python 风格|字符串索引 s[i] 本身已经返回 str，外层 str() 转换是多余的。|**−1**|

<details><summary>🟣 面试分怎么算 · 58.5 分（四舍五入为 59 分）</summary>

|维度|得分|依据|
|---|---:|---|
|答案质量|43.5/50|答案分 × 50%|
|独立性|5/20|3 次提示，辅助只在本项计入|
|表达|6/15|说明继续尝试并给出 2 分钟用时，但没有描述本次具体改动、边界不变量或自测结果。|
|自主测试|0/10|未记录学习者自行设计或运行的测试；本次 16 项均为教练回归测试。|
|时间管理|4/5|本次新增 2 分钟，累计 18 分钟；测试通过数从 10 项提升到 14 项，剩余失败集中在全无效字符的边界。|

</details>

### ❌ 第 1 次测试 · 2026-12-21 · 14/16 通过 · 2 失败

<details><summary>查看全部 16 个测试用例</summary>

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|example palindrome|'A man, a plan, a canal: Panama'|True|True|0.030 s|✅ 通过|
|example not palindr…|'race a car'|False|False|0.028 s|✅ 通过|
|empty|''|True|True|0.029 s|✅ 通过|
|filtered empty|' '|True|True|0.029 s|✅ 通过|
|single uppercase|'Z'|True|True|0.028 s|✅ 通过|
|punctuation only|'...!?'|True|'error: IndexError: string index out of range'|0.041 s|❌ 失败|
|ignore case|'a-A'|True|True|0.028 s|✅ 通过|
|uppercase must count|'A1'|False|False|0.029 s|✅ 通过|
|distinct uppercase|'AB'|False|False|0.030 s|✅ 通过|
|mixed case palindro…|'Aba'|True|True|0.030 s|✅ 通过|
|numeric palindrome|'12-21'|True|True|0.029 s|✅ 通过|
|letter and digit|'0p'|False|False|0.030 s|✅ 通过|
|repeated letter|'z.Z.z'|True|True|0.030 s|✅ 通过|
|limit filtered empty|'!!!!!!!!'…'!!!!!!!!', length 200000|True|'error: IndexError: string index out of range'|0.114 s|❌ 失败|
|limit palindrome|'aaaaaaaa'…'aaaaaaaa', length 200000|True|True|0.041 s|✅ 通过|
|limit uppercase mis…|'aaaaaaaa'…'aaaaaaaB', length 200000|False|False|0.030 s|✅ 通过|

运行命令　<code>python -m coach test 125 a07</code>

</details>

> [!WARNING]
> **未通过的用例**
>
> - **❌ 失败**　punctuation only — AssertionError: assert 'error: IndexError: string index out of range' is True
> - **❌ 失败**　limit filtered empty — AssertionError: assert 'error: IndexError: string index out of range' is True

<details><summary>复习基准 · 用于安排间隔</summary>

### 📊 复习基准 · 47/100 · 2026-12-21

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🔵 **3/4**|🟢 **4/4**|🔵 **3/4**|🔴 **1/4**|🔴 **0/4**|

辅助扣分前的质量分为 65/100。

</details>

#### 代码点评

**🟢 做得好的地方**　现在会在跳过无效字符后重新读取并规范化对应位置，大小写混合的回文和重复字符用例通过；两指针在匹配后也向中间推进。

**🟠 问题与反例**　全字符串都由无效字符组成时，左指针到达末尾后仍尝试读取 s[i]，造成越界；200,000 个标点用例复现了这个边界问题。

> **💡 下一步**　补充「有效字符被跳过后，指针是否仍在可比较区间」的检查；先用空格以外的全标点短串和 200,000 个标点确认能返回 True，再跑完整 16 项。

#### 复杂度与取舍

**时间复杂度**　O(n)。每个指针只向中间移动或跳过字符，最多移动 n 次；固定 36 项白名单成员检查为常数时间。全标点输入目前会在扫描后越界，尚未正确返回结果。

**空间复杂度**　O(1) 额外空间。白名单是固定大小，除此之外只保存两个指针和当前字符。

**参考与取舍**　已读取 Doocs 的 Python 参考实现。其双指针同样为 O(n) 时间、O(1) 额外空间，并在每次继续访问前处理无效字符；当前稿只剩全无效输入时的越界边界。参考：https://raw.githubusercontent.com/doocs/leetcode/e09a3288d01f3a7b8bbb2f5e89246844d760ce6a/solution/0100-0199/0125.Valid%20Palindrome/Solution.py

> [!NOTE]
> **Python 笔记**　对 str 做索引会直接得到单字符 str，因此 str(s[i]) 是冗余转换；可以直接对该字符调用 lower()。

<details><summary>评审时的测试与评分依据</summary>

使用 .venv/bin/python -m coach test 125 a07 --session r01 运行 16 项，14 项通过、2 项失败。LeetCode 示例、a-A、Aba、z.Z.z、数字回文、200,000 个有效字符回文和末尾大写不匹配用例均通过；...!? 与 200,000 个标点触发 IndexError。学习者说明「再试一次」，本次新增用时 2 分钟。

</details>

</details>

### a06

<details><summary>❌ 10/16 通过 · 6 失败 · 答案 68/100 · 面试 49/100 · 测试与评审</summary>

2026-12-21 23:02:07-05:00 · 累计 16 分钟 · 3 次提示

[代码快照](attempts/s02-two-pointers/a06/solution.py) · [提交时的思路](attempts/s02-two-pointers/a06/approach.md) · [test_solution.py](attempts/s02-two-pointers/a06/test_solution.py) · [测试原始记录](attempts/s02-two-pointers/a06/test-results.json)

| 🔵 答案质量 | 🟣 面试表现 | 测试结果 |
|:---:|:---:|:---:|
| **68 / 100** | **49 / 100** | ❌ **10/16 通过 · 6 失败** |

**算法 48/80**　正确性 8/40 · 时间 25/25 · 空间 15/15

**实现 20/20**　代码质量 10/10 · Python 风格 10/10

#### 🟠 答案扣分明细 · 共 32 分

|位置|维度|原因与建议|扣分|
|---|---|---|---:|
|[L12](attempts/s02-two-pointers/a06/solution.py#L12)|正确性|x 和 y 在跳过字符前保存；i/j 移动后它们仍是旧字符，内层循环可能一直推进到越界。全标点和带标点重复字符用例触发 IndexError。|**−20**|
|[L18](attempts/s02-two-pointers/a06/solution.py#L18)|正确性|筛选时使用小写副本，但比较时仍比较原字符；A 与 a 等大小写不同的有效字符会被误判为不相等。|**−12**|

<details><summary>🟣 面试分怎么算 · 49 分（四舍五入为 49 分）</summary>

|维度|得分|依据|
|---|---:|---|
|答案质量|34/50|答案分 × 50%|
|独立性|5/20|3 次提示，辅助只在本项计入|
|表达|6/15|说明本次修了一些 bug 并给出 2 分钟用时，但未指出具体修复内容、思路不变量或自测结果。|
|自主测试|0/10|未记录学习者自行设计或运行的测试；本次 16 项均为教练回归测试。|
|时间管理|4/5|本次新增 2 分钟，累计 16 分钟；测试通过数从上一版的 3 项增加到 10 项，但仍有 6 项失败。|

</details>

### ❌ 第 1 次测试 · 2026-12-21 · 10/16 通过 · 6 失败

<details><summary>查看全部 16 个测试用例</summary>

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|example palindrome|'A man, a plan, a canal: Panama'|True|False|0.048 s|❌ 失败|
|example not palindr…|'race a car'|False|False|0.030 s|✅ 通过|
|empty|''|True|True|0.028 s|✅ 通过|
|filtered empty|' '|True|True|0.026 s|✅ 通过|
|single uppercase|'Z'|True|True|0.028 s|✅ 通过|
|punctuation only|'...!?'|True|'error: IndexError: string index out of range'|0.042 s|❌ 失败|
|ignore case|'a-A'|True|False|0.029 s|❌ 失败|
|uppercase must count|'A1'|False|False|0.028 s|✅ 通过|
|distinct uppercase|'AB'|False|False|0.033 s|✅ 通过|
|mixed case palindro…|'Aba'|True|False|0.028 s|❌ 失败|
|numeric palindrome|'12-21'|True|True|0.028 s|✅ 通过|
|letter and digit|'0p'|False|False|0.028 s|✅ 通过|
|repeated letter|'z.Z.z'|True|'error: IndexError: string index out of range'|0.041 s|❌ 失败|
|limit filtered empty|'!!!!!!!!'…'!!!!!!!!', length 200000|True|'error: IndexError: string index out of range'|0.172 s|❌ 失败|
|limit palindrome|'aaaaaaaa'…'aaaaaaaa', length 200000|True|True|0.044 s|✅ 通过|
|limit uppercase mis…|'aaaaaaaa'…'aaaaaaaB', length 200000|False|False|0.031 s|✅ 通过|

运行命令　<code>python -m coach test 125 a06</code>

</details>

> [!WARNING]
> **未通过的用例**
>
> - **❌ 失败**　example palindrome — assert False is True
> - **❌ 失败**　punctuation only — AssertionError: assert 'error: IndexError: string index out of range' is True
> - **❌ 失败**　ignore case — assert False is True
> - **❌ 失败**　mixed case palindro… — assert False is True
> - **❌ 失败**　repeated letter — AssertionError: assert 'error: IndexError: string index out of range' is True
> - **❌ 失败**　limit filtered empty — AssertionError: assert 'error: IndexError: string index out of range' is True

<details><summary>复习基准 · 用于安排间隔</summary>

### 📊 复习基准 · 32/100 · 2026-12-21

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🟠 **2/4**|🔵 **3/4**|🔵 **3/4**|🔴 **1/4**|🔴 **0/4**|

辅助扣分前的质量分为 50/100。

</details>

#### 代码点评

**🟢 做得好的地方**　已修复前版中按位与造成的 TypeError，匹配后两个指针也都向中间移动；测试通过数从 a05 的 3 项提升到 10 项。

**🟠 问题与反例**　x 和 y 在每轮开始时从当前下标读取，但跳过标点时只移动 i/j，没有同步更新这两个局部值；因此内层循环使用过期字符继续移动，可能越界。比较时也仍使用原始大小写字符。

> **💡 下一步**　检查跳过循环中的字符值是否始终来自当前指针位置；指针移动后再确认循环条件和比较对象，并在比较前验证指针仍处于有效区间。先用 ...!?、z.Z.z 和 Aba 验证，再跑全部 16 项。

#### 复杂度与取舍

**时间复杂度**　每个指针的移动次数最多与输入长度成正比，因此扫描工作量为 O(n)；但当前缓存的 x/y 不随指针变化更新，标点输入可能扫描到边界后抛出 IndexError，不能正确完成全部输入。修复后目标仍是 O(n) 时间。

**空间复杂度**　O(1) 额外空间。白名单大小固定，其他状态只有两个指针和常数个局部变量。

**参考与取舍**　已读取 Doocs 的 Python 参考实现。它也使用双指针，但每次判断都基于当前 i/j 对应字符，并在有效字符比较时统一大小写；当前稿在跳过标点后仍使用旧的 x/y。参考：https://raw.githubusercontent.com/doocs/leetcode/e09a3288d01f3a7b8bbb2f5e89246844d760ce6a/solution/0100-0199/0125.Valid%20Palindrome/Solution.py

> [!NOTE]
> **Python 笔记**　x 和 y 是赋值时取得的普通字符串值，不会随 i 或 j 改变而自动刷新。若局部变量来自可变索引状态，移动索引后需要重新读取对应值。

<details><summary>评审时的测试与评分依据</summary>

使用 .venv/bin/python -m coach test 125 a06 --session r01 运行 16 项，10 项通过、6 项失败。A man, a plan, a canal: Panama、a-A、Aba 返回 False，预期 True；全标点、z.Z.z 和 200,000 个标点触发 IndexError。空串、单字符、非回文及若干数字/字母组合用例通过。学习者说明「再试一次，fix一些bug」，本次新增用时 2 分钟。

</details>

</details>

### a05

<details><summary>❌ 3/16 通过 · 13 失败 · 答案 55/100 · 面试 43/100 · 测试与评审</summary>

2026-12-21 22:58:22-05:00 · 累计 14 分钟 · 3 次提示

[代码快照](attempts/s02-two-pointers/a05/solution.py) · [提交时的思路](attempts/s02-two-pointers/a05/approach.md) · [test_solution.py](attempts/s02-two-pointers/a05/test_solution.py) · [测试原始记录](attempts/s02-two-pointers/a05/test-results.json)

| 🔵 答案质量 | 🟣 面试表现 | 测试结果 |
|:---:|:---:|:---:|
| **55 / 100** | **43 / 100** | ❌ **3/16 通过 · 13 失败** |

**算法 35/80**　正确性 5/40 · 时间 15/25 · 空间 15/15

**实现 20/20**　代码质量 10/10 · Python 风格 10/10

#### 🟠 答案扣分明细 · 共 45 分

|位置|维度|原因与建议|扣分|
|---|---|---|---:|
|[L14](attempts/s02-two-pointers/a05/solution.py#L14)|正确性|not in 的比较优先级使右侧条件解析成 allowed &amp; (j &gt; 0)；list 与 bool 不能做按位与，普通输入首轮就会触发 TypeError。|**−18**|
|[L12](attempts/s02-two-pointers/a05/solution.py#L12)|正确性|左侧条件先访问 s[i] 再检查 i &lt; len(s)，而且按位 &amp; 不会短路；全标点输入会越界。|**−10**|
|[L16](attempts/s02-two-pointers/a05/solution.py#L16)|正确性|筛选时虽将字符转小写，但比较时仍使用原字符；大小写不同的有效字符仍会被判为不相等。|**−7**|
|[L19](attempts/s02-two-pointers/a05/solution.py#L19)|时间效率|匹配后 j += 1 会把右指针向字符串外侧移动，不会收缩搜索区间，后续可能越界。|**−10**|

<details><summary>🟣 面试分怎么算 · 42.5 分（四舍五入为 43 分）</summary>

|维度|得分|依据|
|---|---:|---|
|答案质量|27.5/50|答案分 × 50%|
|独立性|5/20|3 次提示，辅助只在本项计入|
|表达|6/15|说明了本次目标是修复边界和大小写，但没有说明指针不变量、条件的求值顺序或测试验证结果。|
|自主测试|0/10|未记录学习者自行设计或运行的测试；本次 16 项均为教练回归测试。|
|时间管理|4/5|本次新增 3 分钟，累计 14 分钟；改动针对前次问题，但回归用例仍暴露多个控制流错误。|

</details>

### ❌ 第 1 次测试 · 2026-12-21 · 3/16 通过 · 13 失败

<details><summary>查看全部 16 个测试用例</summary>

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|example palindrome|'A man, a plan, a canal: Panama'|True|"error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'"|0.041 s|❌ 失败|
|example not palindr…|'race a car'|False|"error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'"|0.040 s|❌ 失败|
|empty|''|True|True|0.027 s|✅ 通过|
|filtered empty|' '|True|True|0.027 s|✅ 通过|
|single uppercase|'Z'|True|True|0.030 s|✅ 通过|
|punctuation only|'...!?'|True|'error: IndexError: string index out of range'|0.041 s|❌ 失败|
|ignore case|'a-A'|True|"error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'"|0.040 s|❌ 失败|
|uppercase must count|'A1'|False|"error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'"|0.042 s|❌ 失败|
|distinct uppercase|'AB'|False|"error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'"|0.041 s|❌ 失败|
|mixed case palindro…|'Aba'|True|"error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'"|0.043 s|❌ 失败|
|numeric palindrome|'12-21'|True|"error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'"|0.039 s|❌ 失败|
|letter and digit|'0p'|False|"error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'"|0.040 s|❌ 失败|
|repeated letter|'z.Z.z'|True|"error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'"|0.042 s|❌ 失败|
|limit filtered empty|'!!!!!!!!'…'!!!!!!!!', length 200000|True|'error: IndexError: string index out of range'|0.114 s|❌ 失败|
|limit palindrome|'aaaaaaaa'…'aaaaaaaa', length 200000|True|"error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'"|0.042 s|❌ 失败|
|limit uppercase mis…|'aaaaaaaa'…'aaaaaaaB', length 200000|False|"error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'"|0.059 s|❌ 失败|

运行命令　<code>python -m coach test 125 a05</code>

</details>

> [!WARNING]
> **未通过的用例**
>
> - **❌ 失败**　example palindrome — assert "error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'" is True
> - **❌ 失败**　example not palindr… — assert "error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'" is False
> - **❌ 失败**　punctuation only — AssertionError: assert 'error: IndexError: string index out of range' is True
> - **❌ 失败**　ignore case — assert "error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'" is True
> - **❌ 失败**　uppercase must count — assert "error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'" is False
> - **❌ 失败**　distinct uppercase — assert "error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'" is False
> - **❌ 失败**　mixed case palindro… — assert "error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'" is True
> - **❌ 失败**　numeric palindrome — assert "error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'" is True
> - **❌ 失败**　letter and digit — assert "error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'" is False
> - **❌ 失败**　repeated letter — assert "error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'" is True
> - **❌ 失败**　limit filtered empty — AssertionError: assert 'error: IndexError: string index out of range' is True
> - **❌ 失败**　limit palindrome — assert "error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'" is True
> - **❌ 失败**　limit uppercase mis… — assert "error: TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'" is False

<details><summary>复习基准 · 用于安排间隔</summary>

### 📊 复习基准 · 8/100 · 2026-12-21

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🔴 **1/4**|🔴 **1/4**|🟠 **2/4**|🔴 **1/4**|🔴 **0/4**|

辅助扣分前的质量分为 26/100。

</details>

#### 代码点评

**🟢 做得好的地方**　已尝试在字符筛选时使用 lower()，关注到了题目忽略大小写的要求；代码仍保持常数额外空间。

**🟠 问题与反例**　本次改动没有完整修复边界和大小写：按位 &amp; 不会短路，右侧 not in 表达式因运算符优先级导致 list 与 bool 做 &amp;；左侧先索引后检查边界；比较时未统一大小写；匹配后 j 还向外移动。

> **💡 下一步**　先拆开并逐项检查两个跳过条件：确认下标有效后再读取字符，并用逻辑短路表达组合条件；再让筛选和比较遵循同一大小写规则，确认匹配后两指针都朝中间移动。优先验证 A1、a-A、...!?、aa 和 race a car，再跑全套测试。

#### 复杂度与取舍

**时间复杂度**　当前常见输入会在首轮触发 TypeError，全标点输入会越界，因此没有已验证的正确运行复杂度。修复条件与边界后，双指针扫描可随输入长度线性增长，每个指针最多经过字符串一次。

**空间复杂度**　O(1) 额外空间。只使用两个指针和固定大小的白名单，没有按输入长度构造新列表。

**参考与取舍**　已读取 Doocs 的 Python 参考实现。其条件判断采用短路逻辑，先跳过非字母数字字符，再统一大小写比较，并保证匹配后指针向中间推进。当前稿的筛选与比较规则仍不一致。参考：https://raw.githubusercontent.com/doocs/leetcode/e09a3288d01f3a7b8bbb2f5e89246844d760ce6a/solution/0100-0199/0125.Valid%20Palindrome/Solution.py

> [!NOTE]
> **Python 笔记**　Python 的 &amp; 是按位运算符，不会像 and 那样短路；布尔条件应注意运算符优先级和求值顺序。这里的 list &amp; bool 会直接抛 TypeError。

<details><summary>评审时的测试与评分依据</summary>

使用 .venv/bin/python -m coach test 125 a05 --session r01 运行 16 项，3 项通过、13 项失败。A man, a plan, a canal: Panama、race a car、A1、AB、a-A 等普通输入触发 TypeError: unsupported operand type(s) for &amp;: 'list' and 'bool'；全标点输入触发 IndexError；最大长度输入也未通过。测试在隔离子进程运行，避免循环错误阻塞整套测试。学习者说明「修复了边界和大小写问题」，本次新增用时 3 分钟。

</details>

</details>

### a04

<details><summary>❌ 5/16 通过 · 11 失败 · 答案 57/100 · 面试 44/100 · 测试与评审</summary>

2026-12-21 22:48:59-05:00 · 累计 11 分钟 · 3 次提示

[代码快照](attempts/s02-two-pointers/a04/solution.py) · [提交时的思路](attempts/s02-two-pointers/a04/approach.md) · [test_solution.py](attempts/s02-two-pointers/a04/test_solution.py) · [测试原始记录](attempts/s02-two-pointers/a04/test-results.json)

| 🔵 答案质量 | 🟣 面试表现 | 测试结果 |
|:---:|:---:|:---:|
| **57 / 100** | **44 / 100** | ❌ **5/16 通过 · 11 失败** |

**算法 37/80**　正确性 12/40 · 时间 10/25 · 空间 15/15

**实现 20/20**　代码质量 10/10 · Python 风格 10/10

#### 🟠 答案扣分明细 · 共 43 分

|位置|维度|原因与建议|扣分|
|---|---|---|---:|
|[L12](attempts/s02-two-pointers/a04/solution.py#L12)|正确性|左指针跳过无效字符时没有检查是否仍在有效范围内；全标点输入会把 i 推到字符串末尾后再访问 s[i]，触发 IndexError。|**−12**|
|[L4](attempts/s02-two-pointers/a04/solution.py#L4)|正确性|白名单没有大写字母，也没有在比较前统一大小写；例如 A1 被误判为回文，混合大小写样例也会失败。|**−16**|
|[L16](attempts/s02-two-pointers/a04/solution.py#L16)|时间效率|两侧字符相等时没有推进指针，循环无法取得进展；race a car、重复字符和长回文用例会超时。|**−15**|

<details><summary>🟣 面试分怎么算 · 43.5 分（四舍五入为 44 分）</summary>

|维度|得分|依据|
|---|---:|---|
|答案质量|28.5/50|答案分 × 50%|
|独立性|5/20|3 次提示，辅助只在本项计入|
|表达|6/15|清楚说明本次修复的是 j 的方向且只用 1 分钟，但没有说明指针不变量、相等时的处理或复杂度。|
|自主测试|0/10|未记录学习者自行设计或运行的测试；本次 16 项均为教练回归测试。|
|时间管理|4/5|本次用 1 分钟修复了已定位的方向错误，累计用时 11 分钟；仍需继续验证剩余分支。|

</details>

### ❌ 第 1 次测试 · 2026-12-21 · 5/16 通过 · 11 失败

<details><summary>查看全部 16 个测试用例</summary>

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|example palindrome|'A man, a plan, a canal: Panama'|True|False|0.036 s|❌ 失败|
|example not palindr…|'race a car'|False|'timeout'|1.010 s|❌ 失败|
|empty|''|True|True|0.044 s|✅ 通过|
|filtered empty|' '|True|True|0.028 s|✅ 通过|
|single uppercase|'Z'|True|True|0.029 s|✅ 通过|
|punctuation only|'...!?'|True|'error: IndexError: string index out of range'|0.041 s|❌ 失败|
|ignore case|'a-A'|True|True|0.028 s|✅ 通过|
|uppercase must count|'A1'|False|True|0.026 s|❌ 失败|
|distinct uppercase|'AB'|False|'error: IndexError: string index out of range'|0.040 s|❌ 失败|
|mixed case palindro…|'Aba'|True|False|0.029 s|❌ 失败|
|numeric palindrome|'12-21'|True|'timeout'|1.005 s|❌ 失败|
|letter and digit|'0p'|False|False|0.026 s|✅ 通过|
|repeated letter|'z.Z.z'|True|'timeout'|1.005 s|❌ 失败|
|limit filtered empty|'!!!!!!!!'…'!!!!!!!!', length 200000|True|'error: IndexError: string index out of range'|0.104 s|❌ 失败|
|limit palindrome|'aaaaaaaa'…'aaaaaaaa', length 200000|True|'timeout'|1.006 s|❌ 失败|
|limit uppercase mis…|'aaaaaaaa'…'aaaaaaaB', length 200000|False|'timeout'|1.006 s|❌ 失败|

运行命令　<code>python -m coach test 125 a04</code>

</details>

> [!WARNING]
> **未通过的用例**
>
> - **❌ 失败**　example palindrome — assert False is True
> - **❌ 失败**　example not palindr… — AssertionError: assert 'timeout' is False
> - **❌ 失败**　punctuation only — AssertionError: assert 'error: IndexError: string index out of range' is True
> - **❌ 失败**　uppercase must count — assert True is False
> - **❌ 失败**　distinct uppercase — AssertionError: assert 'error: IndexError: string index out of range' is False
> - **❌ 失败**　mixed case palindro… — assert False is True
> - **❌ 失败**　numeric palindrome — AssertionError: assert 'timeout' is True
> - **❌ 失败**　repeated letter — AssertionError: assert 'timeout' is True
> - **❌ 失败**　limit filtered empty — AssertionError: assert 'error: IndexError: string index out of range' is True
> - **❌ 失败**　limit palindrome — AssertionError: assert 'timeout' is True
> - **❌ 失败**　limit uppercase mis… — AssertionError: assert 'timeout' is False

<details><summary>复习基准 · 用于安排间隔</summary>

### 📊 复习基准 · 12/100 · 2026-12-21

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🔴 **1/4**|🔴 **1/4**|🔵 **3/4**|🔴 **1/4**|🔴 **0/4**|

辅助扣分前的质量分为 30/100。

</details>

#### 代码点评

**🟢 做得好的地方**　已修复右指针跳过无效字符时的移动方向；现在 j 会向字符串中间移动，而不是向外越界。

**🟠 问题与反例**　本次改动解决了右指针方向错误，但左侧跳过无效字符时仍缺少边界保护；字符相等时仍未移动指针；大写字母仍会被白名单误当成无效字符。

> **💡 下一步**　先用全标点输入、A1、aa 和 race a car 逐项检查：每次读取前指针是否有效、字符相等时循环如何取得进展、大小写是否按题意比较；修完后再跑全套 16 项。

#### 复杂度与取舍

**时间复杂度**　当前没有有限的最坏时间界：两端有效字符相同时指针不推进，可能无限循环；跳过无效字符也可能越界。修复所有分支后，每个指针最多移动 n 次，扫描工作随输入长度线性增长。

**空间复杂度**　O(1) 额外空间。只使用两个指针和固定大小的白名单，没有按输入长度构造新列表。

**参考与取舍**　已读取 Doocs 的 Python 参考实现。它也使用双指针，但会在每轮跳过或比较后推进指针；本稿修正了 j 的方向后，仍需补齐左侧越界处理、大小写规则和相等时的推进。参考：https://raw.githubusercontent.com/doocs/leetcode/e09a3288d01f3a7b8bbb2f5e89246844d760ce6a/solution/0100-0199/0125.Valid%20Palindrome/Solution.py

> [!NOTE]
> **Python 笔记**　Python 字符串支持负索引，s[-1] 会取最后一个字符；因此把右指针减到 0 以下不一定立刻报错，访问可能继续返回字符串尾部字符，边界检查很重要。

<details><summary>评审时的测试与评分依据</summary>

使用 .venv/bin/python -m coach test 125 a04 --session r01 运行 16 项，5 项通过、11 项失败。A man, a plan, a canal: Panama 预期 True、实际 False；race a car 超时；全标点输入触发 IndexError；A1 预期 False、实际 True；混合大小写输入失败，数字回文、重复字符和最大长度回文超时。测试在隔离子进程中运行，1 秒超时可捕获不前进的循环。学习者说明「fix了j的方向错误」，本次新增用时 1 分钟。

</details>

</details>

### a03

<details><summary>❌ 4/16 通过 · 12 失败 · 答案 55/100 · 面试 45/100 · 测试与评审</summary>

2026-12-21 22:43:57-05:00 · 累计 10 分钟 · 3 次提示

[代码快照](attempts/s02-two-pointers/a03/solution.py) · [提交时的思路](attempts/s02-two-pointers/a03/approach.md) · [test_solution.py](attempts/s02-two-pointers/a03/test_solution.py) · [测试原始记录](attempts/s02-two-pointers/a03/test-results.json)

| 🔵 答案质量 | 🟣 面试表现 | 测试结果 |
|:---:|:---:|:---:|
| **55 / 100** | **45 / 100** | ❌ **4/16 通过 · 12 失败** |

**算法 37/80**　正确性 12/40 · 时间 10/25 · 空间 15/15

**实现 18/20**　代码质量 8/10 · Python 风格 10/10

#### 🟠 答案扣分明细 · 共 45 分

|位置|维度|原因与建议|扣分|
|---|---|---|---:|
|[L16](attempts/s02-two-pointers/a03/solution.py#L16)|正确性|跳过右侧无效字符时 j += 1 会让指针离开字符串并触发 IndexError，未能按题意忽略标点。|**−12**|
|[L4](attempts/s02-two-pointers/a03/solution.py#L4)|正确性|白名单没有大写字母，也没有在比较前统一大小写；例如混合大小写的有效字符会被当成无效字符，造成误判或越界。|**−16**|
|[L17](attempts/s02-two-pointers/a03/solution.py#L17)|时间效率|两侧字符相等时没有移动任何指针，循环无法取得进展；例如重复字符输入会一直运行，时间复杂度因此没有有限上界。|**−15**|
|[L10](attempts/s02-two-pointers/a03/solution.py#L10)|代码质量|l 和 e 被赋值后从未使用，删除无关计算可让双指针状态更清晰。|**−2**|

<details><summary>🟣 面试分怎么算 · 44.5 分（四舍五入为 45 分）</summary>

|维度|得分|依据|
|---|---:|---|
|答案质量|27.5/50|答案分 × 50%|
|独立性|5/20|3 次提示，辅助只在本项计入|
|表达|8/15|说明了从两端扫描、遇到不相等就返回，但没有说明怎样跳过标点、如何处理大小写，以及相等时如何让指针继续前进。|
|自主测试|0/10|未记录学习者自行设计或运行的测试；本次 16 项均为教练回归测试。|
|时间管理|4/5|Easy 题累计 10 分钟完成了从额外列表到双指针的思路改进；仍需用针对性用例排查边界和循环进展。|

</details>

### ❌ 第 1 次测试 · 2026-12-21 · 4/16 通过 · 12 失败

<details><summary>查看全部 16 个测试用例</summary>

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|example palindrome|'A man, a plan, a canal: Panama'|True|False|0.030 s|❌ 失败|
|example not palindr…|'race a car'|False|'timeout'|1.005 s|❌ 失败|
|empty|''|True|True|0.028 s|✅ 通过|
|filtered empty|' '|True|True|0.031 s|✅ 通过|
|single uppercase|'Z'|True|True|0.028 s|✅ 通过|
|punctuation only|'...!?'|True|'error: IndexError: string index out of range'|0.048 s|❌ 失败|
|ignore case|'a-A'|True|'error: IndexError: string index out of range'|0.043 s|❌ 失败|
|uppercase must count|'A1'|False|True|0.032 s|❌ 失败|
|distinct uppercase|'AB'|False|'error: IndexError: string index out of range'|0.068 s|❌ 失败|
|mixed case palindro…|'Aba'|True|False|0.031 s|❌ 失败|
|numeric palindrome|'12-21'|True|'timeout'|1.005 s|❌ 失败|
|letter and digit|'0p'|False|False|0.031 s|✅ 通过|
|repeated letter|'z.Z.z'|True|'timeout'|1.005 s|❌ 失败|
|limit filtered empty|'!!!!!!!!'…'!!!!!!!!', length 200000|True|'error: IndexError: string index out of range'|0.118 s|❌ 失败|
|limit palindrome|'aaaaaaaa'…'aaaaaaaa', length 200000|True|'timeout'|1.005 s|❌ 失败|
|limit uppercase mis…|'aaaaaaaa'…'aaaaaaaB', length 200000|False|'error: IndexError: string index out of range'|0.050 s|❌ 失败|

运行命令　<code>python -m coach test 125 a03</code>

</details>

> [!WARNING]
> **未通过的用例**
>
> - **❌ 失败**　example palindrome — assert False is True
> - **❌ 失败**　example not palindr… — AssertionError: assert 'timeout' is False
> - **❌ 失败**　punctuation only — AssertionError: assert 'error: IndexError: string index out of range' is True
> - **❌ 失败**　ignore case — AssertionError: assert 'error: IndexError: string index out of range' is True
> - **❌ 失败**　uppercase must count — assert True is False
> - **❌ 失败**　distinct uppercase — AssertionError: assert 'error: IndexError: string index out of range' is False
> - **❌ 失败**　mixed case palindro… — assert False is True
> - **❌ 失败**　numeric palindrome — AssertionError: assert 'timeout' is True
> - **❌ 失败**　repeated letter — AssertionError: assert 'timeout' is True
> - **❌ 失败**　limit filtered empty — AssertionError: assert 'error: IndexError: string index out of range' is True
> - **❌ 失败**　limit palindrome — AssertionError: assert 'timeout' is True
> - **❌ 失败**　limit uppercase mis… — AssertionError: assert 'error: IndexError: string index out of range' is False

<details><summary>复习基准 · 用于安排间隔</summary>

### 📊 复习基准 · 12/100 · 2026-12-21

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🔴 **1/4**|🔴 **1/4**|🟠 **2/4**|🟠 **2/4**|🔴 **0/4**|

辅助扣分前的质量分为 30/100。

</details>

#### 代码点评

**🟢 做得好的地方**　从收集字符并反转改为从字符串两端检查，是减少额外空间的正确方向；快照使用常数额外空间。

**🟠 问题与反例**　当前用例显示核心控制流尚未闭合：右指针跳过无效字符时方向错误，相等分支不推进指针；此外白名单仅含小写字母，使大写字符被错误跳过。

> **💡 下一步**　先列出每轮四种情况及指针动作：左侧无效、右侧无效、两侧有效但不同、两侧有效且相同；确保任何读取前都不会越界，并让继续扫描的分支至少移动一个指针。修改后先跑 A1、AB、Aba、...!?、aa 和 race a car，再跑全套测试。

#### 复杂度与取舍

**时间复杂度**　当前实现没有有限的最坏时间界：遇到两侧相同的有效字符时不移动指针，可能无限循环；跳过右侧无效字符时还可能越界。若每轮均正确推进指针，双指针扫描可为 O(n)，每个指针最多经过字符串一次。

**空间复杂度**　O(1) 额外空间。当前只使用两个指针、常数个变量和固定大小的白名单，没有按输入长度构造新列表。

**参考与取舍**　已读取 Doocs 的 Python 参考实现。它与本稿采用相同的双指针方向，区别在于使用字符分类与大小写归一化，并保证每轮跳过或比较后指针都会向中间推进；量级为 O(n) 时间、O(1) 额外空间。来源：https://raw.githubusercontent.com/doocs/leetcode/e09a3288d01f3a7b8bbb2f5e89246844d760ce6a/solution/0100-0199/0125.Valid%20Palindrome/Solution.py

> [!NOTE]
> **Python 笔记**　str.isalnum() 可直接判断一个字符是否为字母或数字，避免维护手写白名单；本题输入限定 ASCII，因此可以直接用于字符筛选。

<details><summary>评审时的测试与评分依据</summary>

使用 .venv/bin/python -m coach test 125 a03 --session r01 运行 16 项，4 项通过、12 项失败。A man, a plan, a canal: Panama 预期 True、实际 False；race a car 超时；AB、标点输入及 200,000 个标点触发 IndexError；A1 预期 False、实际 True；重复字符与数字回文用例超时。测试在隔离子进程中运行，1 秒超时可捕获不前进的循环。提交思路为「从两边开始，设置两个指针，直到重合，扫遍所有字符。一旦发现不一样的就返回。」

</details>

</details>

---

## 思路系列 s01 · 过滤后反转 / Filter and Reverse

### a02

<details><summary>✅ 15/15 通过 · 答案 90/100 · 面试 69/100 · 测试与评审</summary>

2026-12-21 22:00:14-05:00 · 累计 7 分钟 · 2 次提示

[代码快照](attempts/s01-filter-and-reverse/a02/solution.py) · [提交时的思路](attempts/s01-filter-and-reverse/a02/approach.md) · [test_solution.py](attempts/s01-filter-and-reverse/a02/test_solution.py) · [测试原始记录](attempts/s01-filter-and-reverse/a02/test-results.json)

| 🔵 答案质量 | 🟣 面试表现 | 测试结果 |
|:---:|:---:|:---:|
| **90 / 100** | **69 / 100** | ✅ **15/15 通过** |

**算法 73/80**　正确性 40/40 · 时间 23/25 · 空间 10/15

**实现 17/20**　代码质量 8/10 · Python 风格 9/10

#### 🟠 答案扣分明细 · 共 10 分

|位置|维度|原因与建议|扣分|
|---|---|---|---:|
|[L12](attempts/s01-filter-and-reverse/a02/solution.py#L12)|时间效率|匹配成功时对同一个字符再次调用 lower()，并且两处 str() 都多余，因为迭代字符串时 x 已经是 str。|**−2**|
|[L15](attempts/s01-filter-and-reverse/a02/solution.py#L15)|空间效率|反向切片分配第二份等长列表，最坏会同时保留两份线性长度的列表。|**−5**|
|[L10](attempts/s01-filter-and-reverse/a02/solution.py#L10)|代码质量|d1 和 d2 未区分过滤结果与反转副本的职责。|**−2**|
|[L16](attempts/s01-filter-and-reverse/a02/solution.py#L16)|Python 风格|相等比较已经生成布尔值，两个返回分支可以简化为直接返回比较结果。|**−1**|

<details><summary>🟣 面试分怎么算 · 69 分（四舍五入为 69 分）</summary>

|维度|得分|依据|
|---|---:|---|
|答案质量|45/50|答案分 × 50%|
|独立性|10/20|2 次提示，辅助只在本项计入|
|表达|9/15|首稿已说明「先把letter和数字放进一个list里，然后反转list，对比两个」，本次说明「fixed了大小写问题」。说明了处理流程和改动目标，未口述复杂度。|
|自主测试|0/10|未提供自主测试的输入、预期或实测结果，15 项均为教练回归测试。|
|时间管理|5/5|追加 2 分钟修复已定位的问题，本轮累计主动用时 7 分钟。|

</details>

### ✅ 第 1 次测试 · 2026-12-21 · 15/15 通过

<details><summary>查看全部 15 个测试用例</summary>

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|example palindrome|'A man, a plan, a canal: Panama'|True|True|0.000 s|✅ 通过|
|example not palindr…|'race a car'|False|False|0.000 s|✅ 通过|
|filtered empty|' '|True|True|0.000 s|✅ 通过|
|single uppercase|'Z'|True|True|0.000 s|✅ 通过|
|punctuation only|'...!?'|True|True|0.000 s|✅ 通过|
|ignore case|'a-A'|True|True|0.000 s|✅ 通过|
|uppercase must count|'A1'|False|False|0.000 s|✅ 通过|
|distinct uppercase|'AB'|False|False|0.000 s|✅ 通过|
|mixed case palindro…|'Aba'|True|True|0.000 s|✅ 通过|
|numeric palindrome|'12-21'|True|True|0.000 s|✅ 通过|
|letter and digit|'0p'|False|False|0.000 s|✅ 通过|
|repeated letter|'z.Z.z'|True|True|0.000 s|✅ 通过|
|limit filtered empty|'!!!!!!!!'…'!!!!!!!!', length 200000|True|True|0.070 s|✅ 通过|
|limit palindrome|'aaaaaaaa'…'aaaaaaaa', length 200000|True|True|0.021 s|✅ 通过|
|limit uppercase mis…|'aaaaaaaa'…'aaaaaaaB', length 200000|False|False|0.018 s|✅ 通过|

运行命令　<code>python -m coach test 125 a02</code>

</details>

<details><summary>复习基准 · 用于安排间隔</summary>

### 📊 复习基准 · 62/100 · 2026-12-21

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🟢 **4/4**|🔵 **3/4**|🔵 **3/4**|🟠 **2/4**|🔴 **0/4**|

辅助扣分前的质量分为 74/100。

</details>

#### 代码点评

**🟢 做得好的地方**　加入列表的字母已经统一为小写，字符能否留下和留下后的比较使用同一套大小写规则。

**🟠 问题与反例**　当前 15 项测试未发现正确性问题。第 12–13 行在匹配成功时重复计算同一个小写字符。

> **💡 下一步**　让每个字符只做一次小写转换，再用相同回归测试检查行为。面试追问：如果有效字符很少，附加列表实际占用的空间取决于原串长度还是有效字符数？

#### 复杂度与取舍

**时间复杂度**　O(n)。扫描 n 个 ASCII 字符，单字符转换以及至多 36 次白名单比较均为常数。过滤后留下 k 个字符时，反转复制和比较各最多处理 k 项，k ≤ n。

**空间复杂度**　最坏额外空间 O(n)。过滤列表和反向副本各存 k 项，固定的白名单使用常数空间。

**参考与取舍**　coach refs 返回 Doocs 链接。本机无法解析 raw.githubusercontent.com，未核对正文。灵茶精选索引未收录。与首稿相比，修复改变的是字符规范化，时空复杂度的量级相同。

> [!NOTE]
> **Python 笔记**　for x in s 得到的是长度为 1 的 str，调用 x.lower() 前已经具备正确类型。lower() 返回转换后的字符串。

<details><summary>评审时的测试与评分依据</summary>

.venv/bin/python -m coach test 125 a02 --session r01，重跑相同的 15 项，15/15 通过。上一版失败的 5 项全部转为通过。'A1' 从 True 修正为 False，'Aba' 从 False 修正为 True，200,000 字符末尾为大写 B 的用例返回 False。两次提示沿用本轮的提交时记录。

</details>

</details>

### a01

<details><summary>❌ 10/15 通过 · 5 失败 · 答案 76/100 · 面试 62/100 · 测试与评审</summary>

2026-12-21 21:54:22-05:00 · 累计 5 分钟 · 2 次提示

[代码快照](attempts/s01-filter-and-reverse/a01/solution.py) · [提交时的思路](attempts/s01-filter-and-reverse/a01/approach.md) · [test_solution.py](attempts/s01-filter-and-reverse/a01/test_solution.py) · [测试原始记录](attempts/s01-filter-and-reverse/a01/test-results.json)

| 🔵 答案质量 | 🟣 面试表现 | 测试结果 |
|:---:|:---:|:---:|
| **76 / 100** | **62 / 100** | ❌ **10/15 通过 · 5 失败** |

**算法 59/80**　正确性 24/40 · 时间 25/25 · 空间 10/15

**实现 17/20**　代码质量 8/10 · Python 风格 9/10

#### 🟠 答案扣分明细 · 共 24 分

|位置|维度|原因与建议|扣分|
|---|---|---|---:|
|[L12](attempts/s01-filter-and-reverse/a01/solution.py#L12)|正确性|白名单只包含小写字母和数字，大写字母在参与比较前被丢弃。对题意允许的混合大小写输入，会把回文误判为非回文，也会把非回文误判为回文。|**−16**|
|[L15](attempts/s01-filter-and-reverse/a01/solution.py#L15)|空间效率|反向切片另外分配了与过滤列表等长的副本，最坏同时保留两份线性长度的列表。|**−5**|
|[L10](attempts/s01-filter-and-reverse/a01/solution.py#L10)|代码质量|d1 和 d2 未区分过滤结果与反转副本的用途，明确角色能让意图更容易读出。|**−2**|
|[L16](attempts/s01-filter-and-reverse/a01/solution.py#L16)|Python 风格|比较表达式本身已经产生布尔值，这里的两个返回分支可以直接表达成一次布尔返回。|**−1**|

<details><summary>🟣 面试分怎么算 · 62 分（四舍五入为 62 分）</summary>

|维度|得分|依据|
|---|---:|---|
|答案质量|38/50|答案分 × 50%|
|独立性|10/20|2 次提示，辅助只在本项计入|
|表达|9/15|说清了「先把letter和数字放进一个list里，然后反转list，对比两个」，也指出了字符分类难点。说明未覆盖大小写和复杂度。|
|自主测试|0/10|没有提交学习者自行设计或运行的测试证据。15 项是教练补测。|
|时间管理|5/5|Easy 题在 5 分钟内交出可运行的首稿，并明确指出时间主要花在字符分类。|

</details>

### ❌ 第 1 次测试 · 2026-12-21 · 10/15 通过 · 5 失败

<details><summary>查看全部 15 个测试用例</summary>

|用例|输入|预期返回值|你的返回值|耗时|结果|
|---|---|---|---|---|---|
|example palindrome|'A man, a plan, a canal: Panama'|True|False|0.000 s|❌ 失败|
|example not palindr…|'race a car'|False|False|0.000 s|✅ 通过|
|filtered empty|' '|True|True|0.000 s|✅ 通过|
|single uppercase|'Z'|True|True|0.000 s|✅ 通过|
|punctuation only|'...!?'|True|True|0.000 s|✅ 通过|
|ignore case|'a-A'|True|True|0.000 s|✅ 通过|
|uppercase must count|'A1'|False|True|0.000 s|❌ 失败|
|distinct uppercase|'AB'|False|True|0.000 s|❌ 失败|
|mixed case palindro…|'Aba'|True|False|0.000 s|❌ 失败|
|numeric palindrome|'12-21'|True|True|0.000 s|✅ 通过|
|letter and digit|'0p'|False|False|0.000 s|✅ 通过|
|repeated letter|'z.Z.z'|True|True|0.000 s|✅ 通过|
|limit filtered empty|'!!!!!!!!'…'!!!!!!!!', length 200000|True|True|0.063 s|✅ 通过|
|limit palindrome|'aaaaaaaa'…'aaaaaaaa', length 200000|True|True|0.006 s|✅ 通过|
|limit uppercase mis…|'aaaaaaaa'…'aaaaaaaB', length 200000|False|True|0.005 s|❌ 失败|

运行命令　<code>python -m coach test 125 a01</code>

</details>

> [!WARNING]
> **未通过的用例**
>
> - **❌ 失败**　example palindrome — assert False is True
> - **❌ 失败**　uppercase must count — assert True is False
> - **❌ 失败**　distinct uppercase — assert True is False
> - **❌ 失败**　mixed case palindro… — assert False is True
> - **❌ 失败**　limit uppercase mis… — assert True is False

<details><summary>复习基准 · 用于安排间隔</summary>

### 📊 复习基准 · 42/100 · 2026-12-21

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🟠 **2/4**|🔵 **3/4**|🔵 **3/4**|🟠 **2/4**|🔴 **0/4**|

辅助扣分前的质量分为 54/100。

</details>

#### 代码点评

**🟢 做得好的地方**　先提取有效字符，再按顺序比较原列表和反转副本。过滤后为空或只剩一个字符时，这个比较自然返回 True。

**🟠 问题与反例**　第 12 行在判断字符前没有处理大小写。比如 'A1' 中的 A 被丢掉，留下单个 '1'，使结果从应有的 False 变成 True。

> **💡 下一步**　先处理大小写遗漏，再用 'A1' 和 'Aba' 分别验证 False 和 True。面试追问：为什么逐字符做列表成员检查的时间仍然是 O(n)？

#### 复杂度与取舍

**时间复杂度**　O(n)，其中 n 是原字符串长度。对每个字符检查固定的 36 项白名单，单字符最多比较 36 次。过滤后若保留 k 个字符（k ≤ n），反向切片与列表比较各最多处理 k 项。

**空间复杂度**　最坏额外空间 O(n)。过滤列表和反转副本各有 k 项，白名单固定为 36 项。输入全是小写字母或数字时 k = n。

**参考与取舍**　coach refs 给出了 Doocs 对应题解链接，本机解析 raw.githubusercontent.com 失败，未能核对正文。灵茶精选索引未收录本题。此处复杂度来自已归档的实现。

> [!NOTE]
> **Python 笔记**　列表的 [::-1] 会返回一个反序的新列表。原列表没有被写入，切片需要和结果长度成正比的额外空间。

<details><summary>评审时的测试与评分依据</summary>

.venv/bin/python -m coach test 125 a01 --session r01，10/15 通过，5 项失败。最短失败输入长度为 2：'A1' 应为 False，实际为 True；'AB' 同样预期 False、实测 True。'Aba' 应为 True，实测 False。200,000 个小写 a 的输入通过，末尾换成大写 B 的输入失败。纯标点、数字回文与小写非回文用例通过。累计 5 分钟、提交前有 2 次已记录提示。未见学习者自行测试的记录。

</details>

</details>
