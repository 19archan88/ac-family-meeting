# ac-family-meeting · 每周家庭会议

将家庭会议转写或文字记录，整理为可追溯、可回顾的纪要、分析和成长档案。用于支持平等协商、行动回顾与家庭共读，不是通用商务会议工具，也不是独立运行的录音应用。

本包为**通用版**，版本 `2026.12.11.5`，报告呈现版本 `2.1.3`，家庭脚手架版本 `2.1.5`；机器标识见 `EDITION.json`。不预填作者家庭信息。带有作者家庭默认资料的个人定制版只供私人使用，不属于本仓库的通用分发内容。

离线推荐包名为 `ac-family-meeting-public.zip`；旧名 `ac-family-meeting.zip` 保留为兼容包。两版的调用名及包内根目录都为 `ac-family-meeting`，安装时二选一，不同时覆盖同一个技能目录；安装技能不修改或迁移私有档案。

## 功能

- 按家庭真实阶段提供首次或常规流程卡，以及全家可读的约定手册；已有转写时先处理材料。
- 每场会议生成一份一体化周报：事实性纪要＋孩子与照顾者双镜头分析＋行动建议＋内容审计。
- 根据已提供的历史材料生成月度、学期和年度报告，注明缺失与覆盖范围。
- 首次先使用已知资料开始，长期资料按当前需要渐进补充；筹备不要求建档，普通报告可注明年龄、学籍未知。
- 按实际会议日期自动推算年龄、入学时长、年级；支持多孩子、自定义学制、升级日期和学籍变更后的历史回算。
- 核验会议届数、重复来源、历史补录和修订；按稳定 ID 更新状态，避免重复计数。
- 默认先保存并打开完整 Markdown，再自动生成离线 HTML、检查归档并打开阅读版，最终交付全文及文件链接。环境无法打开文件时提供链接并如实说明。
- 正式报告 HTML 提供 PDF 和单张长图 PNG 导出按钮；报告默认不预先生成独立 PDF／PNG。流程卡与手册随包提供 PDF、Word 打印稿。

## 安装与首次使用

```sh
git clone https://github.com/19archan88/ac-family-meeting.git
```

将整个 `ac-family-meeting` 文件夹放入所用 AI Agent 的技能目录，或按其支持的方式导入。保持 SKILL.md、agents、references、scripts、assets 的相对位置不变。业务规范已包含在随包引用文档中，不需要原作者的 Word 文件。需要支持读取技能与本地文件的 Agent；脚本使用 Python 3 标准库，阅读及导出 HTML 需要现代浏览器。

还没开过家庭会议，可以这样开始：

> 请使用 $ac-family-meeting 帮我们准备第一次家庭会议。这次有……参加，孩子大约……岁。先简单试一次，暂时不建立长期档案。

已有会议记录时，可以直接提交：

> 请使用 $ac-family-meeting 整理这份会议记录。实际日期是……，参与者是……，已有档案在……（没有可不填）。以下是愿意保留的记录：……

技能先吸收已有信息，集中澄清影响当前任务的必要问题。记录、生日和完整校历都不是阅读流程卡或开会的前提；只想临时分析可以直接说明。第一次用技能不会重置真实会议次数或已有仪式。

### 随包家庭共读资料

| 资料 | 适用时机 | 阅读与原稿 |
|---|---|---|
| 第一次家庭会议流程卡 | 确实准备家庭首场会议 | [打印 PDF](assets/toolkit/first-meeting.pdf) · [编辑 Word](assets/toolkit/first-meeting.docx) · [按需 HTML](assets/toolkit/first-meeting.html) · [按需文字](assets/toolkit/first-meeting.md) |
| 每周家庭会议流程卡 | 已经开过、准备接续或调整 | [打印 PDF](assets/toolkit/weekly-meeting.pdf) · [编辑 Word](assets/toolkit/weekly-meeting.docx) · [按需 HTML](assets/toolkit/weekly-meeting.html) · [按需文字](assets/toolkit/weekly-meeting.md) |
| 我们家的家庭会议约定 | 会前共读、卡顿时查阅、会后回顾 | [打印 PDF](assets/toolkit/family-handbook.pdf) · [编辑 Word](assets/toolkit/family-handbook.docx) · [按需 HTML](assets/toolkit/family-handbook.html) · [按需文字](assets/toolkit/family-handbook.md) |

首次筹备时默认提供适用流程卡与手册的 PDF、Word 链接，附简短开始提示；HTML、Markdown 和完整正文按需。已有转写时先交约定报告，随后提供资料。已提供或明确不需要时不重复。两张卡各一页 A4 横向；手册四页 A4 纵向，可双面印成两张纸。HTML 提供 PDF、Word 下载及只打印核心内容的直接打印按钮。完整接待规则见 [首次引导](references/getting-started.md)。

家庭资料写入仓库外的私有 `FAMILY-profile.json`，详见 [家庭设置指南](references/family-setup.md) 与 [空配置模板](assets/family-profile-template.json)。不要求真实姓名。暂不愿提供的资料留空；无法精确推算时明确标注，不伪造生日或学籍。

“先审阅”“只要文字”“只要文件”“不归档”等明确要求优先。一次会议始终只算一场，不因生成多个格式增加计数。

## 工具

命令在技能目录执行，路径替换为实际私有档案位置：

```sh
python scripts/meeting_context.py 2030-05-17 --profile /private/FAMILY-profile.json --child-id child-1
python scripts/meeting_context.py 2030-05-17 --state /private/STATE-latest.json --number 3 --source /private/transcript.md
python scripts/profile_store.py status --archive /private/family-meetings --child-id child-1
```

日期工具是只读辅助，不会确认异常、证明历史完整或生成报告。多孩子须逐个指定 `--child-id`；报告合并各人的上下文。正式交付与状态增量使用 [start → ready → finish 流程](references/delivery-workflow.md)，不能直接拿示例状态覆盖旧档案。

正式交付必须提供 `--family-archive` 并通过 `report_ready` 检查；年龄、学籍缺失保留未知，不假记用户已暂缓。`ready`表示完整基础资料条件，不等于指南已读或设置已全部完成。用户明确选择临时模式才使用 `--no-archive --onboarding-acknowledged`。筹备和读取随包资料不走正式报告入口、不写会议状态。新增资料通过 profile_store.py update 合并保存，成功回读后才报告已保存；详见家庭初始化说明。

维护者按 [打印稿维护](references/toolkit-maintenance.md) 从唯一内容源重建并验收全部格式；普通用户直接使用随包成品，无须安装文档制作环境。`starter_context.py` 根据已知阶段返回适用资源和最少追问焦点，只读，不创建家庭历史。

完整虚构成品：[Markdown](examples/FM-2030-006-2030-05-19.md)、[离线 HTML](examples/FM-2030-006-2030-05-19.html)。示例不创建真实家庭状态。JavaScript 不可用时保留完整文字原稿。

```sh
python -m unittest discover -s scripts -p "test_*.py"
node scripts/test_png_encoder.cjs
npm install
npm run test:presentation
```

后两条仅供维护者运行 DOM 集成测试，需要 Node.js 18 或更新版本；开发依赖不会进入离线 HTML，也不是使用技能的前置条件。可用 `PYTHON` 环境变量指定 Python 可执行文件。DOM 测试核对实际生成页面的结构和内容，不能替代真实浏览器的布局、打印与 PNG 导出检查。

呈现层以随包原有设计为基础，保留必要修复和纯文本故障回退；输入约定与各周期示例的适用范围见 [HTML 规范](references/html-delivery.md#markdown-与渲染器的约定)。提示词版本保持 `v2.0`，独立视觉版本以构建器中的 `renderVersion` 为准。

## 文件导航

| 文件／目录 | 用途 |
| --- | --- |
| [SKILL.md](SKILL.md) | 技能入口、业务范围与执行流程 |
| [references/family-setup.md](references/family-setup.md) | 家庭初始化、自动推算和自定义校历 |
| [references/protocol.md](references/protocol.md) | 编号、触发、历史、隐私及状态规则 |
| [references/delivery-workflow.md](references/delivery-workflow.md) | 交付顺序和状态增量格式 |
| [references/](references/) | 周／月／学期／年度规范与 HTML 要求 |
| [scripts/](scripts/) | 日期校验、家庭推算、HTML、归档与测试 |
| [assets/](assets/) | 空配置及离线阅读模板 |

## 隐私与适用边界

- 家庭配置、录音、逐字稿、报告、状态与测试回执保存在仓库外；不要提交真实家庭材料。
- “这段不录”及明确要求删除的片段不进入衍生报告、状态或摘要。家长私读分析与家庭共读内容分开处理；匿名化不等于授权公开分享。
- 模板示例和测试日期均为结构演示，不是使用者的家庭事实。
- 实际校历决定学期范围；没有覆盖的区间标注未知，不自动视为暑假。
- 与 `ac-bedtime-news` 相互独立，不共享状态、会议次数、报告触发规则或行动额度。
- 自动转写、云归档及后台提醒需要另行接入并授权；本技能不自带这些能力。
- 心理学与教育视角用于观察和讨论，不作诊断，不承诺特定成长结果。

## 开源许可与版权

Copyright (c) 2026 阿昌 (19archan88)。公众号：阿昌正传。

除另有说明的第三方资源外，本项目的技能指令、文档、脚本和模板采用 [MIT License](LICENSE)。允许修改、再分发、商用和闭源衍生版本；分发副本或实质性部分时须保留版权与许可声明。按现状提供，保证及责任限制以 LICENSE 原文为准。第三方资源详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)，各自原始许可随包保留。

报告默认署名用于标识模板来源，不代表模板作者撰写或审核了用户报告。用户可修改或移除可见公众号署名；这不免除再分发代码时保留许可声明的义务。离线 HTML 内嵌完整许可信息，不占正文版面。

家庭输入、私有配置和独立报告正文不会因为使用技能而自动公开或适用 MIT；HTML 中复制的模板和库代码仍附带相应许可。反馈问题时请使用虚构或充分匿名化的材料。

## 维护记录

### 首次引导与家庭脚手架（2026-12-04）

内置首次卡、常规卡和共读手册，支持手机阅读、原稿保存及打印；区分首次使用技能与家庭首次会议。新增只读接待辅助和场景回归测试，通用版正式报告可在年龄、学籍未知时继续，保留未补资料和真实用户回应。报告分析与归档规则继续独立执行。

### 遗留问题收尾（2026-12-04）

- 保存家庭配置前校验学期字段、日期、重复键和范围重叠；失败时不创建新档案、不覆盖旧档案。读取已有配置时也执行同一校验，未知校历仍保持未知。
- 修复家长阅读分界下浅色分组、引用及表格继承浅色文字的问题；原稿中的 `@@...@@` 字面内容不再被误判为未替换模板。
- 两版均明确发行标识；个人版独立保留家庭定制，并同步必要的交付重试、金句布局与正文回退修复。家庭资料不随代码修复跨版复制。
- 真实 Edge 浏览器验收记录保存在维护者的包外私人审计目录，不混入用户档案。覆盖短、长虚构报告及桌面、320/390/430px手机、横屏，另验证原稿下载、脚本故障回退、PDF分页与单张PNG导出。

以下为历史维护记录，其中当时的视觉验收限制不代表当前验收状态。

### 呈现与审计修订（2026-10-18）

视觉版本 `2.1.2`：加深小号橙色信息文字及编号，保留原有布局、正文和装饰配色。公开示例已使用当前构建器重新生成。源码与自动化测试不能代替真实浏览器和导出文件的视觉验收。

家庭会议新增审计交付检查：固定“原话或观点定位／校准与可用表达”表头，区分原话与概括并记录说话人、定位。`deliver_report.py finish` 缺项即停止构建与归档。详见 [证据约定](references/weekly.md#审计表与证据约定)；低层构建器仍可无损渲染旧文，但不代替正式交付检查。

### 档案合并修复（2026-10-18）

修复已有 `onboarding.decisions` 后追加 `family_members: deferred/declined` 被误判为成员列表的问题。成员按 id 合并仅作用于档案顶层，学籍历史合并仅作用于孩子的 `school_baselines`；其他嵌套同名键正常合并。已有档案无需迁移，更新技能后重新提交上次未成功保存的补丁即可；不要清空档案。

### 交付重试修复（2026-10-18）

`finish` 将提要与阅读对象保存到回执，重试省略参数时自动沿用，文件及模板未变时复用已验证 HTML；显式修改参数才改变相应设置。旧回执可从匹配原文的 HTML 恢复参数，无法恢复时明确报错。独立审计校验失败改为简短错误信息，保留退出码 1。细节见 [重试与显示参数](references/delivery-workflow.md#重试与显示参数)。

### 两套入口统一复核（2026-10-18）

统一命令行预期错误输出，并为直接 HTML 构建命令增加显示参数保存和安全复用。渲染回执保存在输出旁的私有 `.qa` 中，参数在模板读取前保存，缺资源或构建失败后也能恢复。内部纯构建函数保持原语义。详见 [命令行重试说明](references/html-delivery.md#命令行重试与私有渲染回执)。

`finish` 继续使用交付回执；首次接收与同一 Markdown 匹配的预生成 HTML 时，也会保留未明确改动的提要及阅读对象。

### 打印优先脚手架（2026-12-04）

流程卡各一页 A4 横向，共读手册四页 A4 纵向。PDF 为固定打印稿，Word 原生可编辑。手册采用情境分镜与话语气泡：HTML 沿用正式报告的暖纸色、蓝灰文字及棕色强调，PDF、Word 和浏览器打印使用黑白；打印隐藏工具栏和导航。正文保持可编辑，小幅线稿作为插图。两张已定稿流程卡及正式报告模板不受此次手册修订影响。
