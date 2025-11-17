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

1. 将本仓库克隆到本地：
2. 安装必要依赖：
   ```
   pip install fastapi uvicorn httpx pydantic pydantic-settings
   ```
3. 设置LLM API。我采用的是Deepseek，可以点击前往[Deepseek API开放平台](https://platform.deepseek.com/api_keys)
4. 启动服务
   ```
   uvicorn main:app --reload
   ```

### 配置

打开config.py，修改配置：

1. 最简便使用：前往[Deepseek API开放平台](https://platform.deepseek.com/api_keys)申请API密钥，并填写到config.py得api_key变量的两个引号中，即设置完成。

2. 使用硅基流动： 你可以通过我的邀请[注册硅基流动](https://cloud.siliconflow.cn/i/vUEq4CJu)，将`api_url: str = "https://api.deepseek.com"`修改为`api_url: str = "https://api.siliconflow.cn/v1/chat/completions"` 再将`model: str = "deepseek-chat"`修改为`model: str = "deepseek-ai/DeepSeek-V3"`或其他硅基流动支持的模型。最后填入你的硅基流动API密钥即可。

3. 使用其他模型：请自行阅读config.py中的注释，以修改API URL,默认模型等配置。兼容OPENAI格式的API。

### 运行题库
在终端运行`python -m uvicorn main:app --reload `，启动题库系统，该系统必须保持持续运行。在刷课结束后，可以使用Ctrl+C停止系统。


### OCS网课助手

复制下面的配置：
```
{
        "name": "ai题库",
        "homepage": "http://127.0.0.1:8000/",
        "url": "http://127.0.0.1:8000/api/answer",
        "method": "post",
        "type": "GM_xmlhttpRequest",
        "data": {
            "question": "${title}",
            "type": "${type}",
            "options": "${options}"
        },
        "handler": "return  (res)=> res.code === 1 ? [undefined,res.answer] : [res.msg,undefined]"
    }
```

打开OCS网课助手，在全局设置-题库配置中，点击读取剪贴版，即可将配置导入。 如果你想保留前面的题库配置，在倒数第二个大括号后添加一个逗号，然后粘贴即可。

此时，OCS网课助手应当提示该题库可以使用连接正常。

