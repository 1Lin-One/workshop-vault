# 个人网页作品仓库

一个可持续追加的个人网页仓库，而不是一次性游戏页面。

- 本地访问地址：<http://127.0.0.1:8765/>
- 添加作品：<http://127.0.0.1:8765/upload.html>
- 本地目录：`D:\deepseek\workshop\muse-tetris\vault`
- Muse 云端工作区：`~/workspace/user/web-repo/`
- 作品索引：`repository.json`
- 当前作品：俄罗斯方块（`works/tetris/index.html`）

## 这个仓库解决什么

1. 所有网页、小游戏、工具和资料统一放在一个固定目录，避免文件散落。
2. 首页自动读取 `repository.json`，不需要每次手写作品列表。
3. 新作品可以直接通过网页上传文件或整个文件夹，服务端自动更新索引。
4. 每个作品都能单独下载 ZIP，方便迁移、备份或在新对话中复用。
5. 小产物本地保存；大型文件仍建议留在 Muse 云端或外部网盘，只把入口写入仓库。

## 目录结构

```text
vault/
├─ index.html           首页作品索引
├─ upload.html          添加作品页面
├─ assets/style.css     仓库通用样式
├─ repository.json      作品清单
├─ server.py            本地仓库服务
├─ start-repo.ps1       启动脚本
├─ stop-repo.ps1        停止脚本
└─ works/
   └─ tetris/           作品：俄罗斯方块
      ├─ index.html
      ├─ tetris.css
      └─ tetris.js
```

## 日常使用

1. 浏览器打开 <http://127.0.0.1:8765/>。
2. 点击「添加作品」。
3. 选择作品文件夹，确认入口文件是 `index.html`。
4. 填写标题、slug、说明和标签，保存。
5. 首页会自动出现新作品；也可以点击「下载 ZIP」取回整包。

上传限制：单次合计 20 MB，单文件 10 MB，文件数不超过 300。请勿上传
`node_modules`、缓存、临时包或与作品无关的大文件。

## API 用法

供未来新对话中的 AI 或其他脚本直接调用。

### 读取索引

```powershell
Invoke-RestMethod http://127.0.0.1:8765/api/works
```

### 上传作品

```python
import base64, json, urllib.request

files = {}
for name in ["index.html", "style.css", "app.js"]:
    with open(name, "rb") as fh:
        files[name] = base64.b64encode(fh.read()).decode()

payload = {
    "title": "我的新作品",
    "slug": "my-new-work",
    "description": "一句话说明",
    "type": "page",
    "tags": ["网页", "工具"],
    "overwrite": False,
    "files": [
        {"path": name, "contentBase64": content}
        for name, content in files.items()
    ],
}

req = urllib.request.Request(
    "http://127.0.0.1:8765/api/works",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST",
)
with urllib.request.urlopen(req) as resp:
    print(resp.read().decode("utf-8"))
```

### 其他接口

- `GET /api/health`：服务健康检查
- `GET /api/works`：读取作品清单
- `POST /api/works`：新增或覆盖作品
- `DELETE /api/works/<slug>`：删除作品
- `GET /api/download/<slug>.zip`：下载作品压缩包

## 启动与停止

```powershell
# 启动（默认只允许本机访问）
powershell -NoProfile -ExecutionPolicy Bypass -File .\start-repo.ps1

# 手机同一 Wi-Fi 临时访问，可用局域网模式启动
powershell -NoProfile -ExecutionPolicy Bypass -File .\start-repo.ps1 -Lan

# 停止
powershell -NoProfile -ExecutionPolicy Bypass -File .\stop-repo.ps1
```

已注册登录自启动任务 `MuseWorkshopRepo`，重启电脑后会自动拉起本地仓库服务。
如果端口 8765 被占用，先运行 `stop-repo.ps1` 再启动。

安全说明：默认绑定 `127.0.0.1`，仅本机可访问。使用 `-Lan` 后，同一局域网设备
也能访问和上传，请只在可信网络中使用。

## 与 Muse 云端配合

Muse 账号已经登录，云端持久工作区为 `~/workspace/user/web-repo/`。
需要外部资料整理、代码协作或云端备份时，可以让 Muse 在该目录继续工作；
本仓库作为本地可访问的镜像与快速预览。

本次由 Muse 生成的第一版下载链接（临时，2026-12-05 09:28 CST 到期）：

<https://muse.ai/files/1450384674827510/1460003632341501/wmly1o5t7g1om63al4jpjv4m/web-repo.zip>

长期使用时优先访问本地 URL，并依赖本地目录或 Muse 云端目录，不要把临时下载链接
当作永久地址。

## 新对话如何继续使用

本机全局规则文件：`C:\Users\lin\.dsh\AGENTS.md`，DeepSeek Harness 会在新会话
自动加载。规则要求：

1. 生成网页、游戏、工具或资料后，优先保存到本仓库 `works/<slug>/`。
2. 先检查 `repository.json` 和已有作品，避免重复生成。
3. 不把 `node_modules`、缓存、临时下载包放入仓库。
4. 完成后更新 `repository.json`，验证首页、作品页和下载接口。
5. 需要 Muse 协助时，让它把持久文件放在 `~/workspace/user/web-repo/`。

## 维护记录

- 2026-12-03：Muse 创建初始版本；随后增加可上传的作品仓库 API、索引页、
  上传页、启动脚本和全局长效规则。
