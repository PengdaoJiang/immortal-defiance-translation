# CLI 全权限能力检查记录

工作目录：`.\build\translation-preparation\cli-full-access-probe-20261003\job-02`

## 原文读取

- 段落 ID：`SU-000290-P0001`
- 实读原文：`在这漩涡之下的巨大平台上，上万游魂发出一声声呜咽的呼啸，在四周旋转徘徊，它们阴森的目光，时而看向平台上站着的数人。`
- `text_sha256`：`9E9A72993381AA6D79B2B7B96814EBB94535D3EE460A1F715EAD8F15B03E60FB`
- 实际命令：`& "[historical staging]/nlp-py313/Scripts/python.exe" -B -X utf8 "./scripts/research/translation-preparation/source_read.py" --paragraph SU-000290-P0001`
- 结果：成功，退出码 `0`。

## 全书中文检索

- 查询短语（取自上述实读原文，连续原文）：`上万游魂发出一声声呜咽的呼啸`
- 实际命令：`& "[historical staging]/nlp-py313/Scripts/python.exe" -B -X utf8 "./scripts/research/translation-preparation/source_read.py" --query "上万游魂发出一声声呜咽的呼啸"`
- 命中数：`1`；工具报告 `complete: true`。
- 命中的段落 ID：`SU-000290-P0001`
- 结果：成功，退出码 `0`。

## 联网 HEAD 检查

- 请求：对 `https://learn.chatgpt.com/docs/sandboxing` 发起一次 HTTP `HEAD` 请求；未附带本地数据，未跟随重定向。
- 实际命令：`$handler = [System.Net.Http.HttpClientHandler]::new(); $handler.AllowAutoRedirect = $false; $client = [System.Net.Http.HttpClient]::new($handler); $request = [System.Net.Http.HttpRequestMessage]::new([System.Net.Http.HttpMethod]::Head, "https://learn.chatgpt.com/docs/sandboxing"); try { $response = $client.SendAsync($request).GetAwaiter().GetResult(); [int]$response.StatusCode } finally { if ($response) { $response.Dispose() }; $request.Dispose(); $client.Dispose(); $handler.Dispose() }`
- HTTP 状态码：`200`
- 结果：成功，退出码 `0`。
