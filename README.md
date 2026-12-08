# OCS网课助手AI回答题库

基于FastAIP创建的基于大语言模型（LLM）AI的题库API，使用AI回答[OCS网课助手](https://github.com/ocsjs/ocsjs)获取的题目。



## 警告

本项目仅为一种中间件，不提供AI服务，不提供问答服务。

所有AI服务均由您在config.py中指定，本项目仅仅提到数据转发的作用。故本项目在《生成式人工智能服务管理暂行办法》管理范围外。

## 特点

- 使用API进行问答，OpenAI格式
- 支持自定义题目格式提示。
- 配置LLM设置（API URL、密钥、模型等）

## 使用方法


### 安装

在项目使用的 Python 环境里安装依赖。已有 `OCSAIQuestionBank` Conda 环境并已安装依赖时，可以直接启动。

```powershell
python -m pip install fastapi uvicorn httpx pydantic pydantic-settings openai
```

### 配置模型

在 `config.py` 中填写 `api_key`，将 `api_url` 设置为 OpenAI 兼容接口的基础地址，并将 `model` 设置为文本题使用的模型。SDK 会在基础地址后拼接 `/chat/completions`。

图片题与文字题共用 API 地址和密钥。`vision_model` 可以指定图片题使用的模型。留空时，DeepSeek 官方接口使用支持图片的 `deepseek-flash`，其他接口使用 `model`。请在提供商的模型文档里确认它支持 Chat Completions 的 `image_url` 输入。 [DeepSeek 视觉文档](https://api-docs.deepseek.com/guides/vision/)

### 启动题库

Windows 下双击 [`start.cmd`](start.cmd)。启动脚本会从项目目录运行，依次查找项目 `.venv`、常见安装位置里的 `OCSAIQuestionBank` Conda 环境和 `PATH` 中的 `python`。服务启动后监听 `127.0.0.1:8001`。保持窗口开启，按 `Ctrl+C` 停止。

也可以在项目目录的已激活 Python 环境里运行。

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8001
```

### OCS 网课助手

在 **全局设置 → 题库配置** 里导入下面的完整 JSON 数组。如果已有旧的 `ai题库`，请替换那一条配置。其他题库对象可以放在同一个数组内，用逗号分隔。图片题需要支持图片题优化的 OCS 版本，并在 **通用 → 全局设置 → 高级设置** 开启 **图片题优化**。脚本管理器要求跨域授权时，为 `127.0.0.1` 配置 `@connect`。 [OCS 题库开发文档](https://docs.ocsjs.com/docs/other/api)

```json
[
  {
    "name": "ai题库",
    "homepage": "http://127.0.0.1:8001/",
    "url": "http://127.0.0.1:8001/api/answer",
    "method": "post",
    "type": "GM_xmlhttpRequest",
    "contentType": "json",
    "headers": { "Content-Type": "application/json" },
    "data": {
      "question": "${title}",
      "type": "${type}",
      "options": "${options}",
      "images": { "handler": "return (env) => env.images ?? []" },
      "suggestion_title": { "handler": "return (env) => env.suggestion_title ?? ''" },
      "suggestion_options": { "handler": "return (env) => env.suggestion_options ?? ''" }
    },
    "handler": "return (res) => res.code === 1 ? [res.question, res.answer] : [res.msg, undefined]"
  }
]
```

`POST /api/answer` 继续接受 `question`、`type`、`options`，以及 `application/json` 和以 JSON 为正文的 `text/plain`。返回字段为 `code`、`question` 和 `answer`。

OCS 会把题干、选项里的图片和渲染成图片的公式送到 `images`，数组按 `[图片1]`、`[图片2]` 的顺序排列。图片使用 PNG、JPEG、GIF 或 WebP 的 Base64 Data URL。`suggestion_title` 和 `suggestion_options` 是含图片编号的文本，缺少某项时使用对应原文。答案会保留选项中的图片编号，供 OCS 对照原选项。

### 本地验证

```powershell
python -m unittest discover -s tests -v
```
