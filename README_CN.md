# Pocket Agent Lab

`Pocket Agent Lab` 是一个面向移动端访问的 OpenAI Agent 项目骨架。它保留了学习示例，但现在已经被整理成一个更像正式项目的结构，可以继续开发、测试、部署到公网。

## 这个项目现在能做什么

- 跑最基础的 `Responses API` 示例
- 运行带工具调用的 Agent
- 打开桌面学习界面
- 打开手机优先的 Web 界面
- 通过 FastAPI 提供聊天接口
- 用 Docker 和 Render 部署到公网
- 跑基础自动化测试

## 项目结构

```text
agent_learning_template/
├─ app_server.py
├─ run_basic_chat.py
├─ run_desktop.py
├─ run_tool_agent.py
├─ run_web.py
├─ pyproject.toml
├─ requirements.txt
├─ Dockerfile
├─ render.yaml
├─ static/
├─ src/
├─ tests/
└─ docs/
```

## 快速开始

### 1. 安装依赖

```powershell
cd agent_learning_template
python -m pip install -r requirements.txt
```

### 2. 配置环境变量

```powershell
Copy-Item .env.example .env
```

把 `.env` 里的 `OPENAI_API_KEY` 改成你的 key。

### 3. 启动 Web 项目

```powershell
python run_web.py
```

然后打开：

```text
http://127.0.0.1:8000
```

## 常用入口

### Web 项目入口

```powershell
python run_web.py
```

### 基础聊天示例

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

## 测试

```powershell
python -m unittest discover -s tests -v
```

## 重要文档

- [项目概览](docs/project_overview.md)
- [API 参考](docs/api_reference.md)
- [30 天学习计划](docs/30_day_plan.md)
- [聊天界面学习指南](docs/chat_ui_guide.md)
- [手机 Web 版说明](docs/mobile_web_guide.md)
- [Render 公网部署指南](docs/public_render_deploy.md)
- [路线图](docs/roadmap.md)

## 公网部署

这个项目已经带上了：

- `Dockerfile`
- `render.yaml`

你可以按 [Render 公网部署指南](docs/public_render_deploy.md) 发布到公网。

## 访问保护

如果你已经部署到公网，建议至少设置这 3 个环境变量：

```text
APP_ACCESS_PASSWORD=你的共享访问密码
APP_SESSION_SECRET=一段足够长的随机字符串
APP_COOKIE_SECURE=1
```

这样会开启一层共享密码登录，并使用服务端会话 cookie 保护聊天接口，避免匿名访问直接消耗你的 OpenAI 额度。

## 下一步最适合做什么

- 接数据库保存会话
- 做登录系统
- 加文件上传和文档问答
- 把它从学习项目继续长成产品项目
