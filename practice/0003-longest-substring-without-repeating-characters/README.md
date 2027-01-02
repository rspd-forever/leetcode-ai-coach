# LeetCode #3 · Longest Substring Without Repeating Characters · 无重复字符的最长子串

**🟠 Medium** · 滑动窗口 · [官方题目 ↗](https://leetcode.com/problems/longest-substring-without-repeating-characters/description/)

> **题目约束**　0–10⁵ 个字符，可以包括空格和符号。

<!-- coach:rounds:start -->
## 📊 练习结果

### Round 1

开始于 2027-01-01 · 普通练习　｜　[继续作答](r01/work.py) · [思路](r01/approach.md) · [详细评审](r01/report.md)

#### 思路系列 s01 · 按长度降序枚举 / Descending Window Enumeration · 2 次尝试

|尝试|提交日期|累计用时|状态|最近测试|测试日期|时间复杂度|额外空间|🔵 答案质量|🟣 面试表现|
|---|---|---:|---|---|---|---|---|---:|---:|
|[a02 → v01](r01/report.md#a02)|2027-01-01|11 分钟|✅ 提交成功|10/10 通过|2027-01-01|设 n 为输入长度、u 为不同字符数。非空时每个长度 k 最多检查 n−k+1 个窗口，每窗切片和建集合 O(k)，总上界 O(nu²)。空串 Θ(1)。|O(u)|**82/100**|**60/100**|
|[a01](r01/report.md#a01)|2027-01-01|10 分钟|❌ 失败记录|9/10 通过 · 1 失败|2027-01-01|设 n 为字符串长度，u 为不同字符数。每个长度 k 最多检查 n−k+1 个窗口，每窗切片和建集合为 O(k)，总上界 O(nu²)。固定字符集时 u 有上界，实际成本仍受候选长度和重复分布影响。|O(u)|**72/100**|**69/100**|

🔵 **答案质量**只看代码。🟣 **面试表现**综合答案质量、独立性、表达、自主测试和时间管理。
<!-- coach:rounds:end -->
