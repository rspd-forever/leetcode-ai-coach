# LeetCode #643 · Maximum Average Subarray I · 子数组最大平均数 I

**🟢 Easy** · 滑动窗口 · [官方题目 ↗](https://leetcode.com/problems/maximum-average-subarray-i/description/)

> **题目约束**　1 ≤ k ≤ n ≤ 10⁵；元素可以全为负数。

<!-- coach:rounds:start -->
## 📊 练习结果

### Round 1

开始于 2026-12-25 · 普通练习　｜　[继续作答](r01/work.py) · [思路](r01/approach.md) · [详细评审](r01/report.md)

#### 思路系列 s01 · 逐窗切片求和 / Brute Force Slice Sum · 1 次尝试

|尝试|提交日期|累计用时|状态|最近测试|测试日期|时间复杂度|额外空间|🔵 答案质量|🟣 面试表现|
|---|---|---:|---|---|---|---|---|---:|---:|
|[a01 → v01](r01/report.md#a01)|2027-01-01|5 分钟|✅ 提交成功|11/11 通过|2027-01-01|Θ((n−k+1)k)。共 n−k+1 个窗口，每次切片及 sum 各需 Θ(k)。k 接近 n/2 时为 Θ(n²)。|Θ(k)|**70/100**|**68/100**|

🔵 **答案质量**只看代码。🟣 **面试表现**综合答案质量、独立性、表达、自主测试和时间管理。
<!-- coach:rounds:end -->
