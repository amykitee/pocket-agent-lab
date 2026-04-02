# 手机 Web 版部署说明

这个版本适合先在手机浏览器里跑起来，再决定要不要做成原生 App。

## 架构

```mermaid
flowchart LR
    A[手机浏览器] --> B[FastAPI 后端]
    B --> C[OpenAI Responses API]
    B --> D[本地 Python 工具]
```

关键点：

- 手机端只负责界面
- `OPENAI_API_KEY` 保留在服务器
- 更安全，也更容易后续部署
- 如果已经公开访问，建议开启共享访问密码

## 本机启动

在项目目录里运行：

```powershell
cd agent_learning_template
Copy-Item .env.example .env
```

把 `.env` 里的 `OPENAI_API_KEY` 填好后：

```powershell
python -m pip install -r requirements.txt
python -m uvicorn app_server:app --host 0.0.0.0 --port 8000
```

如果你也想顺手打开访问保护，可以一起填：

```text
APP_ACCESS_PASSWORD=你的共享访问密码
APP_SESSION_SECRET=一段随机字符串
APP_COOKIE_SECURE=0
```

## 电脑本机访问

浏览器打开：

```text
http://127.0.0.1:8000
```

## 手机访问

1. 让手机和电脑连接同一个 Wi-Fi
2. 在电脑上查看局域网 IP

```powershell
ipconfig
```

找到类似 `192.168.x.x` 的 IPv4 地址后，在手机浏览器打开：

```text
http://你的电脑IP:8000
```

例如：

```text
http://192.168.1.25:8000
```

## 常见问题

### 手机打不开页面

- 确认手机和电脑在同一网络
- 确认 Windows 防火墙没有拦截 `8000` 端口
- 确认 `python -m uvicorn` 正在运行

### 页面能开，但聊天失败

- 检查 `.env` 里的 `OPENAI_API_KEY`
- 如果开启了访问保护，先确认密码输入正确
- 检查电脑是否能联网
- 看终端里的 FastAPI 报错信息

## 下一步怎么升级

- 部署到云服务器，变成公网可访问地址
- 加登录系统和用户会话
- 接数据库保存对话
- 接语音输入输出
- 后续再封装成 PWA 或原生 App
