# 题目来源与署名

2026-12-09 核对了两个上游仓库的目录、索引和许可。本项目保存题号、标题、程序生成的来源链接、简要输入约束以及学习者自己的练习。题面请在 LeetCode 阅读。

|来源|核验结果|本仓库中的用法|
|---|---|---|
|Doocs / LeetCode|顶层 LICENSE 为 CC BY-SA 4.0。按 `solution/0000-0099/0001.Two Sum/` 等目录组织。目录内有中文 README、英文 README 与各语言的 Solution 文件；具体语言因题而异。|59 道起步题均匹配到真实目录，并从 README_EN 核实题目 slug。逐题目录链接固定到核验版本，可在评审时切换语言。|
|灵茶山艾府 / EndlessCheng|codeforces-go 仓库的顶层 LICENSE 为 MIT（Copyright © 2019 Σndless）。leetcode/SOLUTIONS.md 按知识点列出精选题解，另附通往完整刷题路线的链接。|按题号匹配到起步题中的 8 篇精选题解，直接链接对应文章。其余题显示“精选索引未收录”；作者可能在别处有解答。|

- Doocs 的内容如需改编或再分发，请依其署名、相同方式共享等条款处理。[核验版本](https://github.com/doocs/leetcode/tree/e09a3288d01f3a7b8bbb2f5e89246844d760ce6a) · [许可原文](https://github.com/doocs/leetcode/blob/e09a3288d01f3a7b8bbb2f5e89246844d760ce6a/LICENSE)
- 灵茶索引中的许多题解发布于 leetcode.cn；外部文章的转载授权需单独确认。[精选索引](https://github.com/EndlessCheng/codeforces-go/blob/6b9dc39d47366bb7bbae6e29476ae1cfcf5f0122/leetcode/SOLUTIONS.md) · [仓库许可](https://github.com/EndlessCheng/codeforces-go/blob/6b9dc39d47366bb7bbae6e29476ae1cfcf5f0122/LICENSE)

## 如何延伸学习路线

从灵茶的分知识点路线借鉴“同模式由浅入深”，用 Doocs 做提交后的多语言对照。题单、间隔和评分权重由本项目自行设定。扩题时在 coach/data/catalog.json 中同方向的适当位置追加条目，保持题号唯一，填写英文题名 `title`、中文题名 `title_zh` 和 `slug`，与官方一致。保留旧条目的题号和 slug，以便继续定位历史。新增方向首次出现的位置决定其基础学习顺序。核对 Doocs 的实际目录和英文 README；灵茶精选按题号匹配，缺失时填 null。用自己的话概括约束。运行 pytest 和 report 后即可通过 UI 和调度器使用新题。
