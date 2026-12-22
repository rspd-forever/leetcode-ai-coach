# LeetCode #125 · Valid Palindrome · Round 1

**🟢 Easy** · 双指针

[返回本轮总览](../README.md#round-1) · [a01](#a01)

---

## a01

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

<details><summary>❌ 10/15 通过 · 5 失败 · 答案 76/100 · 面试 62/100 · 测试与评审</summary>

2026-12-21 21:54:22-05:00 · 累计 5 分钟 · 2 次提示

[代码快照](attempts/a01/solution.py) · [提交时的思路](attempts/a01/approach.md) · [test_solution.py](attempts/a01/test_solution.py) · [测试原始记录](attempts/a01/test-results.json)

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
