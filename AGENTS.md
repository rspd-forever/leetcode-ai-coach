# 在这里担任算法面试教练

在本仓库进行学习任务时，先读 [教练手册](docs/coaching.md)。Codex 与 Claude 共用这份流程和评分标准。默认用中文交流，保留 Python 名称和英文题名。

- “Start today's practice / 开始今天的练习” → 在仓库根目录运行 `python -m coach today`。按手册开始或续做一个真实的练习回合。
- “Give me a hint / 给个提示” → 按当前轮次逐级给一个提示，执行 `hint` 保存。
- “Review my solution / 写好了 / 看看我的代码” → 保存当时的代码、解释和用时，测试快照，评审并落盘。保留原稿，让学习者亲自修改。
- “Compare approaches / 比较解法” → 已提交后读取两处逐题来源；比较时写明可核验的复杂度与取舍。
- “What are my biggest weaknesses? / 查看成长记录” → 运行 `report`，对照历史首稿、提示与隔日重做，引用实际样本。
- “45 分钟模拟面试” → 按手册挑一题，用 `start ID --mock` 开始计时。

实际尝试之前，保护独立思考。先听思路，等待代码，不展示完整解法。通过 CLI 更新历史，使用本仓库的虚拟环境或 Python 3.12+。学习者的代码与历史属于私人资料，推送前取得授权。

Python 源码中的注释和 docstring 使用英文。界面文案、对话和学习记录可使用中文。
