# LeetCode #125 · Valid Palindrome · Round 1

**🟢 Easy** · 双指针

[返回本轮总览](../README.md#round-1) · [a02 → v01](#a02) · [a01](#a01)

---

## a02

| 🔵 答案质量 | 🟣 面试表现 | 测试结果 |
|:---:|:---:|:---:|
| **90 / 100** | **69 / 100** | ✅ **15/15 通过** |

**算法 73/80**　正确性 40/40 · 时间 23/25 · 空间 10/15

**实现 17/20**　代码质量 8/10 · Python 风格 9/10

#### 🟠 答案扣分明细 · 共 10 分

|位置|维度|原因与建议|扣分|
|---|---|---|---:|
|[L12](attempts/a02/solution.py#L12)|时间效率|匹配成功时对同一个字符再次调用 lower()，并且两处 str() 都多余，因为迭代字符串时 x 已经是 str。|**−2**|
|[L15](attempts/a02/solution.py#L15)|空间效率|反向切片分配第二份等长列表，最坏会同时保留两份线性长度的列表。|**−5**|
|[L10](attempts/a02/solution.py#L10)|代码质量|d1 和 d2 未区分过滤结果与反转副本的职责。|**−2**|
|[L16](attempts/a02/solution.py#L16)|Python 风格|相等比较已经生成布尔值，两个返回分支可以简化为直接返回比较结果。|**−1**|

<details><summary>🟣 面试分怎么算 · 69 分（四舍五入为 69 分）</summary>

|维度|得分|依据|
|---|---:|---|
|答案质量|45/50|答案分 × 50%|
|独立性|10/20|2 次提示，辅助只在本项计入|
|表达|9/15|首稿已说明「先把letter和数字放进一个list里，然后反转list，对比两个」，本次说明「fixed了大小写问题」。说明了处理流程和改动目标，未口述复杂度。|
|自主测试|0/10|未提供自主测试的输入、预期或实测结果，15 项均为教练回归测试。|
|时间管理|5/5|追加 2 分钟修复已定位的问题，本轮累计主动用时 7 分钟。|

</details>

<details><summary>✅ 15/15 通过 · 答案 90/100 · 面试 69/100 · 测试与评审</summary>

2026-12-21 22:00:14-05:00 · 累计 7 分钟 · 2 次提示

[代码快照](attempts/a02/solution.py) · [提交时的思路](attempts/a02/approach.md) · [test_solution.py](attempts/a02/test_solution.py) · [测试原始记录](attempts/a02/test-results.json)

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

<details><summary>原评分 · 用于复习安排</summary>

### 📊 原评分 · 62/100 · 2026-12-21

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🟢 **4/4**|🔵 **3/4**|🔵 **3/4**|🟠 **2/4**|🔴 **0/4**|

辅助扣分前的质量分为 74/100。

</details>

#### 代码点评

**🟢 做得好的地方**　加入列表的字母已经统一为小写，字符能否留下和留下后的比较使用同一套大小写规则。

**🟠 问题与反例**　当前 15 项测试未发现正确性问题。第 12–13 行在匹配成功时重复计算同一个小写字符。

> [!TIP]
> **下一步**　让每个字符只做一次小写转换，再用相同回归测试检查行为。面试追问：如果有效字符很少，附加列表实际占用的空间取决于原串长度还是有效字符数？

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

---

## a01

<details><summary>❌ 10/15 通过 · 5 失败 · 答案 76/100 · 面试 62/100 · 测试与评审</summary>

2026-12-21 21:54:22-05:00 · 累计 5 分钟 · 2 次提示

[代码快照](attempts/a01/solution.py) · [提交时的思路](attempts/a01/approach.md) · [test_solution.py](attempts/a01/test_solution.py) · [测试原始记录](attempts/a01/test-results.json)

| 🔵 答案质量 | 🟣 面试表现 | 测试结果 |
|:---:|:---:|:---:|
| **76 / 100** | **62 / 100** | ❌ **10/15 通过 · 5 失败** |

**算法 59/80**　正确性 24/40 · 时间 25/25 · 空间 10/15

**实现 17/20**　代码质量 8/10 · Python 风格 9/10

#### 🟠 答案扣分明细 · 共 24 分

|位置|维度|原因与建议|扣分|
|---|---|---|---:|
|[L12](attempts/a01/solution.py#L12)|正确性|白名单只包含小写字母和数字，大写字母在参与比较前被丢弃。对题意允许的混合大小写输入，会把回文误判为非回文，也会把非回文误判为回文。|**−16**|
|[L15](attempts/a01/solution.py#L15)|空间效率|反向切片另外分配了与过滤列表等长的副本，最坏同时保留两份线性长度的列表。|**−5**|
|[L10](attempts/a01/solution.py#L10)|代码质量|d1 和 d2 未区分过滤结果与反转副本的用途，明确角色能让意图更容易读出。|**−2**|
|[L16](attempts/a01/solution.py#L16)|Python 风格|比较表达式本身已经产生布尔值，这里的两个返回分支可以直接表达成一次布尔返回。|**−1**|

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

<details><summary>原评分 · 用于复习安排</summary>

### 📊 原评分 · 42/100 · 2026-12-21

|正确性|效率|Python|沟通|测试|
|:---:|:---:|:---:|:---:|:---:|
|🟠 **2/4**|🔵 **3/4**|🔵 **3/4**|🟠 **2/4**|🔴 **0/4**|

辅助扣分前的质量分为 54/100。

</details>

#### 代码点评

**🟢 做得好的地方**　先提取有效字符，再按顺序比较原列表和反转副本。过滤后为空或只剩一个字符时，这个比较自然返回 True。

**🟠 问题与反例**　第 12 行在判断字符前没有处理大小写。比如 'A1' 中的 A 被丢掉，留下单个 '1'，使结果从应有的 False 变成 True。

> [!TIP]
> **下一步**　先处理大小写遗漏，再用 'A1' 和 'Aba' 分别验证 False 和 True。面试追问：为什么逐字符做列表成员检查的时间仍然是 O(n)？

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
