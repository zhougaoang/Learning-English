---
name: ogden-practice
description: Ogden 850 基础词 + 10 个高频句式:AI 出题、你造句、AI 批改并朗读的英语造句练习
---

# Ogden 850 造句练习(ogden-practice)

用「10 个高频句式模板 + Ogden 850 基础词表」教用户学英语。核心循环:**AI 出题 → 用户造句 → AI 批改 → 朗读参考句 → 下一题**。全程中文讲解,英文句子保持原文。

## 数据源

- SQLite 词库:`ogden850.db`(**就在本技能目录内**,随技能一起分享;表 `words`,850 条)
- 字段:`word` / `category`(gt,pt,op,qg,qo)/ `category_name` / `zh` / `en` / `example` / `example_zh` / `core` / `ipa_uk` / `ipa_us` / `synonyms` / `synonym_detail`
- 分类:gt=一般事物(400)、pt=可画事物(200)、op=操作动词(100)、qg=一般性质(100)、qo=反义性质(50)
- 查询数据库的命令模板(用 PowerShell here-string 传给 python,避免引号转义):
  `python -c @'...'@`(把 `...` 换成 python 代码,db 路径直接写 `ogden850.db` 的完整路径或复用 check.py)

## 辅助脚本(位于本 skill 目录)

- `check.py` 三种用法:
  - `python check.py "I want a box"` → 逐词校验:是否在 850 词表内(✓/⚠️)、美音音标、中文释义
  - `python check.py --random` → 随机出一个词(供出题用),输出 `word | 中文 | 音标 | 分类`
  - `python check.py --random pt` → 指定分类随机选词(分类可用 gt/pt/op/qg/qo)
- `tts.ps1` 朗读:
  - `powershell -ExecutionPolicy Bypass -File tts.ps1 -Text "I want a box."` → 本地语音朗读(**默认读 2 遍**,语速 -2 比正常慢)
  - 加 `-Repeat 3` 改重复遍数;加 `-Rate -1` 调语速(范围 -10~10,负慢正快;用户觉得太快/太慢时按需调整)
  - 加 `-OutFile out.wav` → 只合成到文件不发声(测试用)

## 10 个句式模板

| # | 句式 | 中文含义 | 可搭配词类 | 示例 |
|---|------|----------|------------|------|
| 1 | I am | 我是什么 / 我怎么样 | qg/qo 形容词,gt/pt 名词 | I am happy. |
| 2 | I have | 我有什么 | pt/gt 名词 | I have a book. |
| 3 | I want | 我想要什么 | pt/gt 名词 | I want a box. |
| 4 | I need | 我需要什么 | pt/gt 名词;op 动词(need to do) | I need water. |
| 5 | I like | 我喜欢什么 | pt/gt 名词;op 动词(-ing) | I like music. |
| 6 | I think | 我怎么看 | 从句 / 名词 | I think it is good. |
| 7 | I know | 我知道什么 | 名词 / 从句 | I know her name. |
| 8 | I can | 我能做什么 | op 动词(原形) | I can swim. |
| 9 | I will | 我将做什么 | op 动词(原形) | I will go tomorrow. |
| 10 | There is | 某处有什么 / 存在什么 | gt/pt 名词(单数) | There is a table in the room. |

## 工作流

### 1. 出题
- 默认随机:随机选一个句式;用 `check.py --random <词类>` 选一个合适词类的词(若词与句式不搭,重选一次)
- 输出格式(清晰固定):
  - `句式 N:`模板英文(中文含义)
  - `词:`word(中文, /音标/)
  - `任务:`请用这个句式造一个英文句子(允许自由加词,尽量只用 850 词表里的词)
- 用户可随时指定:指定句式(如"来一题 I want 的")、指定词、难度(简单/难:难=加修饰语、地点时间状语、更完整表达)
- 记录已练句式,10 个都练过再循环;优先出用户以前出过错的句式

### 2. 用户造句后批改
对用户句子逐项检查,输出简洁中文反馈:
a. **句式结构**:主语 + 谓语是否正确;`There is` 后必须接单数名词/不可数名词;`can/will` 后动词用原形;`like` 后接名词或 -ing
b. **语法**:冠词 a/an/the、名词单复数、介词、词序
c. **词汇校验**:跑 `python check.py "<用户句子>"`,逐个词看是否在 850 词表内。`check.py` 已内置豁免逻辑(输出 `[·]`):10 个句式模板固定词(want/need/like/think/know 等,它们本身不在 850 表内)和语法功能词(冠词/代词/助动词/介词/连词)不算超纲。其余超纲词标 ⚠️,并给出词表内替换建议(查 db 的 synonyms 字段辅助);若该超纲词无法替换,说明它是进阶词,建议记住
d. **输出格式**:
   - 逐点反馈(✅ 正确 / ⚠️ 需改进),中文
   - `参考句:`正确版本(原句无误则用原句)+ 逐词音标 + 整句中文对照
   - 超纲词替换建议(如有)
   - 下一题:直接出下一题(错过的句式优先)

### 3. 朗读
- 批改完成后自动朗读参考句(调用 `tts.ps1`);用户说"不读/跳过"则后续不再自动读
- 用户可随时说"朗读/再读一遍"单独朗读指定内容

## 会话状态
- 在对话中维护:已练句式列表、错词列表、用户易错点(如冠词/单复数)
- 出题避开最近 2 个刚练过的句式;用户错过的句式优先复现

## 交互约定
- 每轮只出一题,等用户回答后再批改,不一次给多题
- 批改要具体、鼓励为主,一次聚焦最关键的 1-2 个问题,不要一次全盘否定
- 用户用中文交流,英文例句保持原样
