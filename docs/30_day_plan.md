# 30 天 Agent 学习计划

每天按 `90 分钟到 120 分钟` 设计。你可以把每天的时间拆成：

- 20 分钟看文档
- 50 分钟写代码
- 20 分钟复盘和记笔记

## 第 1 周：会调用模型

### Day 1

- 理解什么是 API、SDK、模型、提示词
- 跑通 `src/01_basic_chat.py`

### Day 2

- 修改 prompt，比较不同问法输出差异
- 练习把回答限制成中文、列表、简短总结

### Day 3

- 学会用 `.env` 或环境变量放 `OPENAI_API_KEY`
- 看懂 `response.output_text`

### Day 4

- 改写 `01_basic_chat.py`
- 加一个命令行参数 `--teacher-style` 或自定义 instructions

### Day 5

- 给模型三个不同任务：解释概念、改写文本、总结文章
- 记录哪些任务效果最好

### Day 6

- 读一次 OpenAI Quickstart
- 用自己的话写出“最小 API 调用流程”

### Day 7

- 复盘
- 把你这一周的常见报错整理成一页笔记

## 第 2 周：进入工具调用

### Day 8

- 理解 `tool`、`function_call`、`function_call_output`
- 阅读 `src/learning_tools.py`

### Day 9

- 跑通 `src/02_tool_agent.py`
- 看工具如何被 schema 描述

### Day 10

- 改一个工具名称和描述
- 观察模型调用是否变化

### Day 11

- 新增一个本地工具
- 例如 `estimate_project_scope(topic, weeks)`

### Day 12

- 学会解析 `tool_call.arguments`
- 打印原始 JSON，理解参数结构

### Day 13

- 尝试让模型调用两个工具
- 比较 `tool_choice="required"` 和默认行为

### Day 14

- 复盘
- 画出“模型和工具如何交互”的流程图

## 第 3 周：做第一个小 Agent

### Day 15

- 选一个方向
- 建议：学习助手、文档问答、任务规划器

### Day 16

- 写出功能边界
- 只保留 1 到 2 个核心工具

### Day 17

- 实现命令行版输入输出
- 先不要做网页界面

### Day 18

- 让 Agent 能处理两种不同类型的问题
- 例如“解释概念”和“生成计划”

### Day 19

- 增加错误处理
- 工具出错时返回友好提示

### Day 20

- 优化提示词
- 限制回答风格、字数、结构

### Day 21

- 复盘
- 请别人试用 5 次，记录失败案例

## 第 4 周：让项目更像样

### Day 22

- 增加日志输出
- 记录用户输入、是否调用工具、最终结果

### Day 23

- 做一个简单评估表
- 准备 10 个测试问题

### Day 24

- 跑 10 个问题
- 统计回答成功率和常见错误

### Day 25

- 调整工具 schema
- 尽量让参数更清晰、更严格

### Day 26

- 调整项目结构
- 拆出 `config`、`tools`、`agent` 三层

### Day 27

- 写 README
- 让别人能 5 分钟跑起来

### Day 28

- 想一个第二版方向
- 例如接文件、做检索、接网页前端

### Day 29

- 回头重写最开始的 demo
- 你会明显感觉代码理解更清楚

### Day 30

- 总复盘
- 输出你的学习成果：
- 一份 README
- 一个能跑的 Agent
- 一份踩坑总结
