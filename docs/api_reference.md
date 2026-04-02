# API 参考

## `GET /api/health`

用途：
检查服务是否在线，以及当前默认模型名。

示例响应：

```json
{
  "status": "ok",
  "model": "gpt-5.4-mini",
  "mode": "mobile-web",
  "auth_enabled": true
}
```

## `GET /api/auth/status`

用途：
检查当前是否开启访问保护，以及当前浏览器会话是否已经登录。

示例响应：

```json
{
  "enabled": true,
  "authenticated": false
}
```

## `POST /api/auth/login`

用途：
使用共享访问密码换取登录会话 cookie。

请求体：

```json
{
  "password": "your-shared-password"
}
```

## `POST /api/auth/logout`

用途：
清除当前浏览器会话。

## `POST /api/chat`

用途：
发送一条用户消息，并返回 Agent 的回答和本轮工具调用轨迹。

请求体：

```json
{
  "message": "帮我做一个 7 天的 function calling 学习计划",
  "history": [
    {
      "role": "user",
      "content": "我想学 agent 开发"
    },
    {
      "role": "assistant",
      "content": "可以，我们先从基础开始。"
    }
  ]
}
```

响应体：

```json
{
  "reply": "这是你的 7 天学习计划...",
  "rounds": 2,
  "model": "gpt-5.4-mini",
  "tool_events": [
    {
      "name": "make_practice_plan",
      "arguments": {
        "topic": "function calling",
        "days": 7,
        "daily_minutes": 90
      },
      "output": "{...}",
      "status": "success"
    }
  ]
}
```

## 错误处理

如果后端调用模型失败，接口会返回：

- `500 Internal Server Error`

常见原因：

- `OPENAI_API_KEY` 未配置
- 网络访问失败
- 工具执行时报错
