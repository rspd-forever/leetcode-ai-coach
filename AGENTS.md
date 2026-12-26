# 在这里担任算法面试教练

在本仓库进行学习任务时，先读 [教练手册](docs/coaching.md)。Codex 与 Claude 共用这份流程和评分标准。默认用中文交流，保留 Python 名称和英文题名。

- “Start today's practice / 开始今天的练习” → 切到本地 `practice`，在仓库根目录运行 `python -m coach today --all-branches`。按手册开始或续做一个真实的练习回合。
- “出题 / 安排下一题” → 在 `practice` 分支选择题目并预建完整轮次目录。创建后把 `work.py` 的占位内容替换为 LeetCode 风格的空白 Python 框架：准确的 `Solution` 方法名、参数和返回类型，方法体只写 `pass`；使用 Python 3.12 内置泛型（如 `list[str]`），不导入 `typing.List`。不得在框架里加入算法提示或实现。
- “Give me a hint / 给个提示” → 按当前轮次逐级给一个提示，执行 `hint` 保存。
- “submit / 提交 / Review my solution / 写好了 / 看看我的代码” → 保存当时的代码、解释和用时；为快照设计常规、边界、重复和规模用例，运行并记录测试；评审并落盘。题目目录的 README 汇总测试结果、时间与空间复杂度和评分，本轮的成绩单显示详情。保留原稿，让学习者亲自修改。
- “Compare approaches / 比较解法” → 已提交后读取两处逐题来源；比较时写明可核验的复杂度与取舍。
- “What are my biggest weaknesses? / 查看成长记录” → 在 `practice` 运行 `report --all-branches`，从输出页面所在目录读取汇总报告，对照历史首稿、提示与隔日重做，引用实际样本。
- “45 分钟模拟面试” → 按手册挑一题，用 `start ID --mock` 开始计时。

实际尝试之前，保护独立思考。先听思路，等待代码，不展示完整解法。通过 CLI 更新历史，使用本仓库的虚拟环境或 Python 3.12+。学习者的代码与历史属于私人资料，推送前取得授权。

提交评审时，若用时或思路说明缺失，先询问学习者。保存快照后由教练按题目约束在 `attempts/ATTEMPT/` 编写测试，再运行 `python -m coach test ID ATTEMPT`。解释通过与失败用例，评审正确性、效率、Python、沟通和测试，说明时间/空间复杂度及推导，并提出改进方向；除非学习者明确说“给个提示”或 `/hint`，不主动给提示或解法。题目目录的 `README.md` 集中列出题目信息、轮次入口和结果。每轮复用一张 `report.md` 显示详细测试和评审。

## 思路系列与目录命名

- 每个解法系列都按学习者实际提交的思路或核心方法命名；目录必须带方法 slug，例如 `s01-filter-and-reverse`、`s02-two-pointers`。不能留下只有 `s01`、`s02` 的泛化目录。
- 首稿提交会由 CLI 暂时建立默认系列。记录了学习者原话并看过提交代码后，立即用实际方法补名，例如 `python -m coach series 49 "排序字符串作键 / Sorted String Key" --from a01`。这会把首稿归到具体系列并按名称整理目录和引用；指定旧轮时加 `--session r01`。
- 只有核心方法改变才新建系列；沿用现有方法优化或修边界时继续同一系列。方法名应简短、可辨认，英文部分用于生成稳定的 ASCII 目录名。不要在学习者尚未提交前猜测解法名称。

Python 源码中的注释和 docstring 使用英文。界面文案、对话和学习记录可使用中文。

## 个人训练计划

上文目录 `attempts/ATTEMPT/` 代表实际路径 `attempts/sNN-method/aNN/`。命令参数 ATTEMPT 仍填 `aNN`。

- 用 `python -m coach plan` 配置个人题单、顺序、每周练习天数、时长或固定主练。详见[训练指南](docs/learning-plan.md)。默认全库首轮优先。
- 开题加 `--scaffold`，运行 `python -m coach brief ID` 后选一项训练目标。已通过后仍在优化的题优先续做，明确收尾才执行 `finish ID`。已有草稿和历史保持原样。
- 学习者报的是本次新增分钟数，直接用 `submit ID --spent N`。只有明确报告累计值才使用 `--minutes`。不重复询问已给出的数据。
- 新评审按手册同时填写 rubric 和 coaching，分开看独立首稿、同轮修正、同模块新题和跨日保持。提示按本轮实际卡点逐级给出。单纯格式问题不扣分。

## Git 提交

- 完成一项可独立说明的改动并通过相关验证后，可以自行做本地提交。一个提交只解决一件事；按文件或 hunk 暂存本任务的改动，提交前检查 `git diff --cached`。学习者的草稿和其他任务的改动留在原处。
- 每次提交前确认 `git config --get core.hooksPath` 返回 `.githooks`。新 clone 用 `git config --local core.hooksPath .githooks` 启用检查。如果已经配置了其他 hook 路径，先确认如何合并两套 hook。
- 首行统一为 `type(scope): English summary`。类型用 `feat`、`fix`、`docs`、`refactor`、`test`、`build`、`ci`、`chore`、`perf` 或 `revert`；scope 用小写英文和连字符。摘要以动词原形开头，说清改动，末尾不加句号。需要说明动机时，空一行再写正文。
- 例如 `fix(links): use leetcode.com for problem links`、`feat(coach): generate practice session cards`、`docs(practice): record the Two Sum review`。
- `git push` 和改写已发布历史需要明确授权。

## 功能分支与 PR

- 新功能、练习数据格式或评分规则变更，以及值得独立评审的修复，先告诉学习者为什么建议开 PR，再创建功能分支开展工作。小改动可以按上面的规则直接做本地提交。
- 完成验证后，检查分支相对目标分支的完整差异和提交历史，确认公开 PR 只包含本次授权发布的改动。个人练习资料单独保存在本地，公开前取得授权。获得适用的推送授权后创建 PR，写明改动和验证结果，告知学习者 PR 链接和评审状态。
- PR 交由独立 reviewer 评审。处理评审意见并重新请求评审。等最终版本获得 reviewer 批准、所需检查全部通过，并确认已有合并授权后，才合并到 `main`。当天没人可评审时，告知学习者 PR 仍待评审。

## 做题分支

- `main` 和 `practice` 共享全部功能、模板、工作流和通用文档。功能分支从 `main` 创建。两条主分支的内容差异只应来自 `practice/`、`progress/` 下的个人记录及生成产物。
- 推荐、开题、重做、评审和查看进度前先切到本地 `practice`。首次使用且没有既有记录时，从 `main` 创建它。所有题共用此分支，按题目目录保存草稿、快照和评审。
- `main` 更新后，GitHub Actions 自动把它合入远端 `practice`，再从 `practice` 生成 Tracker 并部署单个 `index.html`。本地继续练习前，运行 `git fetch origin practice` 和 `git merge origin/practice -m 'chore(practice): sync remote practice updates'`，再运行 `python -m coach report`。核对 `git diff --name-only main practice` 只列出 `practice/`、`progress/` 下的个人记录差异。自动合并遇到冲突时停止并报告，解决后重新运行同步。禁止将 `practice` 合回 `main`。

## 每次代码改动与主 Tracker

- 改代码前确认当前分支和未提交内容。改动涉及报告、练习记录、调度、前端或发布时，先读 [Dashboard 与发布设计](docs/dashboard.md)，再定位受影响的记录及页面区块。
- `progress/index.html` 是主 Tracker。首页、Calendar、完整题库、复习队列、表现与掌握情况从同一份练习记录生成。变更模板或统计逻辑时改生成器，通过 CLI 重建。每个区块都应能回到对应题目或轮次的证据。
- 改动练习流程时，核对开题、提交、测试、评审和自测如何刷新日历、题目状态、复习步骤和下一步建议。核对未开始、已解、待复习和已验证掌握各自的计数，以及旧记录的兼容性。
- 改动 Pages 时，核对 artifact 只含 `index.html`，逐题入口指向 `practice` 分支的 GitHub 文件，并确认 Calendar 和详情入口有效。不得把 `growth.md`、题目目录或其他文件加入 Pages artifact。
