# Render 公网部署指南

这份指南对应当前项目已经准备好的这些文件：

- `Dockerfile`
- `render.yaml`
- `app_server.py`

目标是把现在这个手机 Web 版 Agent 部署成一个真正的公网地址。

## 为什么选 Render

这条路线适合现在这个项目，因为：

- 支持直接从 `Dockerfile` 部署
- Web Service 会自动分配一个 `onrender.com` 公网地址
- 可以用 `render.yaml` 保存部署配置
- 对个人项目和学习项目比较友好

## 部署前准备

你需要先有：

1. 一个 GitHub 仓库
2. 一个 Render 账号
3. 你的 `OPENAI_API_KEY`

## 第一步：把项目推到 GitHub

如果你准备单独把这个 Agent 项目作为一个仓库，建议直接把 `agent_learning_template` 这个目录作为仓库根目录。

如果你准备把整个工作区一起推上去，也可以，但到 Render 里要把 Blueprint 文件路径指向：

```text
agent_learning_template/render.yaml
```

## 第二步：在 Render 创建服务

你有两种方式。

### 方式 A：用 Blueprint

1. 登录 Render
2. 选择 `New -> Blueprint`
3. 连接你的 GitHub 仓库
4. 如果仓库根目录就是这个项目，直接使用默认的 `render.yaml`
5. 如果是整个工作区仓库，把 Blueprint 文件路径设成：

```text
agent_learning_template/render.yaml
```

6. Render 会读取配置并创建服务

### 方式 B：手动创建 Web Service

1. 登录 Render
2. 选择 `New -> Web Service`
3. 选择你的 GitHub 仓库
4. Runtime 选 `Docker`
5. 如果仓库根目录就是这个项目：
   - Dockerfile Path: `./Dockerfile`
   - Docker Context: `.`
6. 如果仓库根目录是整个工作区：
   - Dockerfile Path: `./agent_learning_template/Dockerfile`
   - Docker Context: `./agent_learning_template`
7. Health Check Path 填：

```text
/api/health
```

## 第三步：设置环境变量

至少要设置：

```text
OPENAI_API_KEY=你的key
```

可选：

```text
OPENAI_MODEL=gpt-5.4-mini
```

如果这是一个真正的公网地址，我强烈建议再设置：

```text
APP_ACCESS_PASSWORD=你的共享访问密码
APP_SESSION_SECRET=一段足够长的随机字符串
APP_COOKIE_SECURE=1
```

`OPENAI_API_KEY` 不要写进代码仓库，只在 Render 的环境变量面板里填。

## 第四步：等待部署完成

部署成功后，Render 会给你一个类似这样的地址：

```text
https://pocket-agent-lab.onrender.com
```

打开后你就可以直接在手机浏览器里访问。

## 第五步：手机使用

公网部署后，你就不再需要和电脑处于同一 Wi-Fi。

手机上直接打开你的 Render 地址即可，比如：

```text
https://你的服务名.onrender.com
```

## 部署失败时先查这几项

### 1. 页面打不开

- 看 Render 的部署日志
- 看服务是不是已经启动成功
- 看 health check 是否通过

### 2. 页面能打开，但聊天失败

- 检查 `OPENAI_API_KEY`
- 如果你开启了访问保护，检查 `APP_ACCESS_PASSWORD` 是否正确配置
- 检查 OpenAI 账户额度和权限
- 查看 Render 日志里 `/api/chat` 的报错

### 3. Blueprint 没找到文件

如果你的仓库根目录不是 `agent_learning_template`，要把 Blueprint 路径设置成：

```text
agent_learning_template/render.yaml
```

## 你部署成功后最建议做的 3 件事

1. 先自己用手机真测几轮
2. 把服务名改成你更喜欢的名字
3. 后续再加登录、数据库和长期记忆
