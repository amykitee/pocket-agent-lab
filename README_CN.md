# Pocket Agent Lab

[![CI](https://github.com/amykitee/pocket-agent-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/amykitee/pocket-agent-lab/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-后端-009688?logo=fastapi&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-black)

`Pocket Agent Lab` 是一个面向移动端访问的 OpenAI Agent 项目骨架。它不只是一个教学脚本集合，而是一个可以本地运行、公开部署、继续迭代的起点项目。

它的定位很明确：

- 比纯教程更完整
- 比正式产品更轻量
- 既适合学习，也适合做成自己的第一个 Agent 项目

## 这个项目为什么存在

很多 Agent 示例只能告诉你“怎么调一下模型”。  
这个项目想解决的是更完整的落地问题：

- 怎么把 `Responses API` 和工具调用真正串起来
- 怎么给 Agent 一个可以直接体验的界面
- 怎么把项目整理成可部署、可测试、可继续扩展的结构
- 怎么在公开部署时先加最基础的访问保护

## 它现在能做什么

- 跑最小 OpenAI 对话示例
- 演示工具调用 Agent 流程
- 提供手机优先的 Web 聊天界面
- 提供桌面学习界面
- 通过 FastAPI 暴露聊天接口
- 用 Docker 和 Render 部署到公网
- 给公网版本加共享密码保护
- 提供基础自动化测试

## 适合谁

- 想系统学习 Agent 开发的人
- 想快速搭一个 AI 原型的人
- 想把学习项目逐步做成产品的人
- 想要一个“足够简单但不太玩具”的起步项目的人

## 架构图

```mermaid
flowchart LR
    U[浏览器或手机网页] --> W[FastAPI Web 服务]
    W --> A[Agent Runtime]
    A --> T[本地 Python 工具]
    A --> O[OpenAI Responses API]
```

## 快速开始

### 1. 安装依赖

```powershell
cd agent_learning_template
python -m pip install -r requirements.txt
```

### 2. 创建环境变量文件

```powershell
Copy-Item .env.example .env
```

至少要填：

```text
OPENAI_API_KEY=你的OpenAI密钥
```

常用可选项：

```text
OPENAI_MODEL=gpt-5.4-mini
APP_ACCESS_PASSWORD=
APP_SESSION_SECRET=
APP_COOKIE_SECURE=0
```

### 3. 启动 Web 项目

```powershell
python run_web.py
```

然后打开：

```text
http://127.0.0.1:8000
```

## 常用入口

### Web 版主入口

```powershell
python run_web.py
```

### 最小聊天示例

```powershell
python run_basic_chat.py
```

### 工具调用示例

```powershell
python run_tool_agent.py
```

### 桌面学习界面

```powershell
python run_desktop.py
```

## 仓库结构

```text
agent_learning_template/
├─ app_server.py          # FastAPI 入口
├─ run_web.py             # 本地启动 Web 项目
├─ run_basic_chat.py      # 最小聊天示例
├─ run_tool_agent.py      # 工具调用示例
├─ run_desktop.py         # 桌面学习界面
├─ src/                   # Agent 运行层、配置、工具
├─ static/                # 手机优先前端资源
├─ tests/                 # 基础测试
└─ docs/                  # 项目说明、部署、路线图
```

## 公网部署

这个仓库已经自带：

- `Dockerfile`
- `render.yaml`

如果你准备公开部署，建议至少设置这几个环境变量：

```text
APP_ACCESS_PASSWORD=你的共享访问密码
APP_SESSION_SECRET=一段足够长的随机字符串
APP_COOKIE_SECURE=1
```

这样会开启一层共享密码登录，并用服务端会话 cookie 保护聊天接口，避免匿名访问直接消耗你的 OpenAI 额度。

## 测试

```powershell
python -m unittest discover -s tests -v
```

## 文档导航

- [项目概览](docs/project_overview.md)
- [API 参考](docs/api_reference.md)
- [30 天学习计划](docs/30_day_plan.md)
- [聊天界面学习指南](docs/chat_ui_guide.md)
- [手机 Web 版说明](docs/mobile_web_guide.md)
- [Render 公网部署指南](docs/public_render_deploy.md)
- [路线图](docs/roadmap.md)

## 路线图

近期适合继续做的方向：

- 接数据库保存会话
- 做真正的用户登录
- 加文件上传和文档问答
- 优化工具轨迹可视化

中长期可以往这些方向扩展：

- 多 Agent 协作
- 语音输入输出
- 团队协作空间
- 原生移动端封装

## 这个项目的最佳定位

如果你把它当成一个标签，它最像：

`可部署的 Agent 学习项目 + AI 产品原型骨架`
