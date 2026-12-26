# 练习手记 · LeetCode AI Coach

一个属于自己的 Python 算法面试练习仓库。从一道题的首稿开始，保留每次提交、当时的解释、使用的提示、代码评审以及隔日重做结果。适合准备 Quant Developer、Desk Strat 和 Senior SWE 技术面的日常训练。

**[互动面板](progress/index.html) · [GitHub 可读的进度摘要](progress/dashboard.md) · [成长档案](progress/growth.md)**

公开的 GitHub Pages 面板位于 [rspd-forever.github.io/leetcode-ai-coach](https://rspd-forever.github.io/leetcode-ai-coach/)。GitHub Actions 从 `practice` 生成 Tracker，只部署一个 `index.html`。题目记录保留在对应的 `practice/` 目录。Tracker 结构与分支同步规则见 [Dashboard 与 GitHub Pages](docs/dashboard.md)。

## 复制自己的计划

先读[训练指南与方法来源](docs/learning-plan.md)。可以在独立目录从零开始，或在自己的 `practice` 分支训练。示例中的题单、天数和时长均可替换。下面的命令在已初始化的练习目录运行。

```sh
python -m coach plan --name "算法基础" --weekly 4 --minutes 30 --problems 1 217 49 125 167 643 3
python -m coach today
python -m coach start 1 --scaffold
python -m coach brief 1
```

默认计划覆盖整个题库。只想恢复全库时运行 `python -m coach plan --focus 0 --problems`。个人计划保存在 `practice/plan.json`，不改公共题库。面板首屏展示主练、周目标、首稿表现和一个行动建议。展开「复盘与迁移」，先口述，再读评审。

## 开始第一天

在这个目录打开 Codex 或 Claude Code，说 **「开始今天的练习」**。教练读取历史和复习日期、建立工作文件，然后请你先讲思路。首日从数组和哈希开始，后续方向随实际表现调整。可用中文或英文对话。

在 Codex 中也可以输入 `/skills`，选择 **LeetCode 出题**，或直接输入 `$leetcode-practice`。这个 skill 会按学习记录选题并建立本轮练习文件。

写完后可以用 `$leetcode-review` 测试、点评并给代码打分，结果会保存到本轮答题卡。

当前第一题已建立：[LeetCode #1 · Two Sum · 两数之和 题目卡](practice/0001-two-sum/README.md)，里面有可点击的官方题目链接和本轮 Python 作答文件。

在 macOS / Linux / WSL 的仓库根目录运行以下命令。日常使用 Python 3.12+ 标准库即可。安装开发依赖后也可使用 `lc-coach`。

```sh
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
python -m coach init
python -m coach today
```

双击 `progress/index.html` 打开面板，可以查看今天练什么，并按日期查看开题和提交。逐次得分、测试和评审集中在 [成长档案](progress/growth.md)。练习后刷新页面即可看到更新。

面板中的 **已通过解法对比 · Accepted** 按题目和思路系列列出最近一次本地回归测试全部通过的快照，并展示通过数、复杂度、评分和代码入口；失败、错误、跳过及待测尝试不显示。这里的 Accepted 指本地测试状态，不代表 LeetCode 在线判题结果。

## 一轮练习怎么进行

日常练习先运行 `git switch practice`。首次使用且没有既有记录时，用 `git switch -c practice main` 创建本地练习分支。所有题的草稿、提交、评审和进度都保存在这里。用 `python -m coach today` 选题，用 `python -m coach report` 刷新进度面板。

`main` 维护通用功能和空白模板。功能 PR 从 `main` 开始。合入后按 [做题分支规则](AGENTS.md#做题分支) 同步到 `practice` 并重建面板。

1. 运行 `python -m coach start 1 --scaffold`，打开显示的 `work.py`。同一轮用 `r01` 编号，隔天可以打开同一个文件继续写。
2. 保存文件后告诉教练「提交 Two Sum，这次用时 18 分钟，思路是……」。也可以直接运行 `python -m coach submit 1 --spent 18` 保存快照，随后告诉教练「测试和评审 `r01/a01`」。
3. 每份快照先获得尝试编号 `a01`、`a02` 等，代码、思路和提交元数据保存在 `attempts/<series-dir>/aNN/`。首稿按实际方法运行 `python -m coach series 1 "双重循环 / Nested Loops" --from a01` 补名。目录名带英文方法名。中英文全称只显示在 README 和 report 中。同一种解题方法的多次提交会留在同一个思路系列文件夹里；只有核心方法改变时才运行 `python -m coach series 125 "双指针 / Two Pointers"` 开启新系列。需要整理旧提交时，可用 `--from a03` 指定新系列从哪次尝试开始。修改边界、修 bug 或优化同一方法不必开新系列。`work.py` 顶部显示最近一次尝试及其成功版本号（如果有）。用 `--date` 记录其他日期时只保存日期。同日重复提交完全相同的代码和思路会返回原尝试。
4. 完成本轮评审后，另一天想从空白独立重做时，运行 `python -m coach start 1 --redo`，开启 `r02`。要评审旧轮时可以用 `--session r01`。

保存快照时状态为待测试。首次全部测试通过的尝试获得 `v01`，之后通过的不同尝试依次获得 `v02`、`v03`。失败、错误和跳过都保存在原尝试的 `test-results.json` 中。重跑会追加结果，已获得的版本号保留。测试和评审命令可用尝试编号，也可用已经获得的成功版本号。

查看结果时，从成长档案打开对应轮次的测试与评审。题目目录的 `README.md` 按思路系列分组，系列标题列出该方法的尝试次数；组内每次尝试单独列出提交日期、测试结果、时间与空间复杂度及两项百分制评分。**答案质量**只看代码。**面试表现**综合答案质量、独立性、表达、自主测试和时间管理。点某次尝试可打开该轮共用的 `report.md`，查看答案质量、面试表现、逐项扣分及具体测试结果。未补充双评分的历史记录保留原评分。测试和评审后页面会自动更新。运行 `python -m coach report` 可重建已有结果。

|你说或做什么|教练和仓库做什么|
|---|---|
|“开始今天的练习”|选 1–2 题，说明难度、约束与目标，请你先提出一个自己的例子。|
|你讲思路，在 work.py 写代码|把解释保存在 approach.md。中断时保留工作文件，下次继续。|
|“给我一个提示”|每次给一级提示并记录。|
|“submit，用时 18 分钟；思路是……”|原样保存快照，按题目设计并运行测试，更新题目 README 和本轮成绩单，给出五项评分、复杂度推导、点评和改进方向；不主动给 hint。|
|“我改好了，这次 6 分钟”|自动累加到 24 分钟。只有明确说累计才用 `--minutes`。展示首稿与修改稿的具体差异。|
|“比较一下其他解法”|用已核实的 Doocs / 灵茶精选链接讨论取舍；可按需对照 C++、Java 和 Go。|
|“我最近的薄弱点是什么？”|结合失误、辅助依赖和跨日首稿，给出有记录可查的判断。|
|“给我一场 45 分钟模拟面试”|选题、限时独立实现、测试和口头追问，并以 mock 模式记录。|

AI 面试与评审由当前官方 Codex / Claude Code 会话完成。CLI 负责选题、记录和生成报告，离线可用。查看外部题目和题解需要联网。无需配置模型 API Key。

## 调度与评分

已通过后再要提示会进入优化状态。保存新版本或用 `python -m coach finish ID` 明确收尾，历史分数保留。新版评审使用 `coaching` 记录成立条件、反例、迁移和追问。正确性按每级 10 分计入答案。表达和自测按证据等级映射到面试分。同轮改稿独立性至多 10 分。新旧评分的差异见[教练手册](docs/coaching.md#报告评分)。

首批 59 道题、11 个方向。先从数组与哈希、双指针、滑动窗口和二分进入，再覆盖栈与队列、链表、树、图、堆、回溯和动态规划。基础轮按方向推进，后续轮次偏重 Quant Dev 常见的窗口、搜索和 Top-K。已练方向得分较低时插入针对性训练；基础较强时优先选 Medium，在同方向已有多题高分时加入 Hard。第一轮完成后，到期复习才进入每日推荐，并可与新题搭配。

- **复习间隔**　当前优先完成 59 道题的第一轮；全部完成前不把复习题放进每日推荐。独立首稿正确且得分至少 75 后，复习间隔按 30、60、120、240、365 天递增；未达标、使用提示或参考后隔 14 天再做。同日修改可以计为已解，间隔晋级取决于新一轮首稿。
- **独立解出率**　分母为有评审的练习轮数；分子为无提示、无参考且首稿正确的轮数。平均用时也只看这些轮次的首稿。已解总数按题号去重。
- **面试准备度**　各已练方向平均首稿分占 45%，已探索方向比例占 20%，已练题中连续两轮独立达标的比例占 20%，限时模拟占 15%。模拟项要求 45 分钟内独立达标，3 道不同的 Medium / Hard 计满。空历史显示待建立基线。该指标用于跟踪个人练习趋势；分数旁同时给出样本数。
- **观察提升**　同轮 a01 → a02 显示你能否吸收反馈。跨轮首稿的分差、用时、提示数和边界用例表现更适合观察记忆保持。具体评分依据见[教练手册](docs/coaching.md)。

## 命令入口

```sh
python -m coach today
python -m coach start 1 --scaffold
python -m coach hint 1 '给过的提示'
python -m coach consult 1 '自己查阅的资料'
python -m coach submit 1 --spent 18
python -m coach series 1 "哈希表 / Hash Table" --from a03
python -m coach test 1 a01
python -m coach refs 1
python -m coach review 1 a01 /path/to/feedback.json
python -m coach report
```

`test` 会运行指定快照目录里的 `test_*.py`，把结果写进版本记录和答题卡；需先安装开发依赖。评审 JSON 格式见教练手册。用 `start ID --mock` 开始模拟。顶层 `--root PATH` 和 `--date YYYY-MM-DD` 须放在子命令之前，可用于独立示例目录或复现某日推荐。

## 单次函数调用计时

想快速查看某个解法的一次运行时间时，在本地 `work.py` 的演示代码中使用：

```python
from coach.timing import timer

print(timer(Solution().isPalindrome, s="...!?"))
```

`timer` 会打印运行时间（毫秒），并返回函数原本的结果，所以外层 `print` 仍会显示答案。它只测这一次函数调用；正式提交到 LeetCode 时不要依赖这个本地辅助模块，也不要把它当作练习用时。

运行 `python -m coach migrate` 可以将旧版日期目录改为轮次编号、把旧的 `archive/` 迁到 `attempts/`、将平铺快照迁入对应思路文件夹、把旧系列目录名迁为 ASCII 英文 slug 或 `sNN`，并将旧轮次索引合并到题目的 `README.md`。迁移只移动快照目录，不改写其中的代码或思路。旧索引中的手写内容保存在该轮的 `notes.md`。缺失的提交日期显示为「提交日期未记录」。

## 数据和代码在哪里

|位置|内容|
|---|---|
|practice/题号-slug/README.md|题目信息、轮次入口、测试结果与评分。|
|practice/题号-slug/r01/、r02/…|每轮的 `work.py`、`approach.md`、成绩单及辅助记录。|
|同目录 series.json|本轮双语思路名称、起始尝试、ASCII 系列文件夹名和当前系列。新提交自动沿用当前系列。|
|同目录 attempts/<series-dir>/aNN/|系列目录只用 ASCII 英文 slug 或 `sNN` 简写；中英文全称显示在 README 和 report 中。每次尝试独立保存代码、思路、测试和评审。成功版本号记在首次通过的测试结果中。|
|同目录 report.md|本轮的 Markdown 详情页。先按思路系列分组，再列出每次提交的用例、预期与实际返回值、失败原因、复杂度推导和五项评分；尝试链接保持稳定。|
|progress/|学习库版本标记、离线 HTML、进度摘要和成长档案。报告可从 practice 重建。|
|coach/|题库、调度、历史读写、报告和 CLI。|
|AGENTS.md、CLAUDE.md、docs/|两种教练入口、评审手册及上游署名。|

`init` 可以重复运行。写操作经文件锁串行化，提交按完整目录一次落盘，相同代码和解释的重复提交返回同一版本。提交与评审分开保存，中断后可继续完成待评版本。建议将 work.py、快照、评审、测试及 progress 一并提交到自己的私有 Git 仓库。

## 验证与示例

```sh
python -m pytest -q
ruff check coach tests examples
python -m examples.session
```

示例在新的系统临时目录运行，用独立的演示记录完成一次有提示的提交、一次修改、次日空白重做以及 4 个用例的实测。最后一行是示例面板路径。可以在其中查看分差、代码和下次复习日期。个人面板只包含自己的学习记录。

## GitHub 与来源

首次 clone 后运行 `git config --local core.hooksPath .githooks`，启用提交消息检查。提交时机与消息格式见 [Git 提交约定](AGENTS.md#git-提交)。

公开仓库使用 GitHub Actions 更新 Pages。练习后在本地 `practice` 运行 `python -m coach report` 刷新面板。推送或公开个人记录前，先取得学习者对相应内容的明确授权。

```sh
python -m coach report
git add practice progress
git commit -m "docs(practice): record the latest practice session"
git push
```

以后可在本地积累多次练习提交，再自行决定何时 `git push`。公开仓库的提交历史也公开，保存个人资料前请确认内容适合公开。题目按照题号、中英文题名和核实过的链接引用。[来源、许可证和扩充题库方法](docs/sources.md)
