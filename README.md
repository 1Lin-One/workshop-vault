# 个人网页作品仓库

一个可以长期使用、持续追加的个人网页仓库。

- 公网网址：<https://1lin-one.github.io/workshop-vault/>
- GitHub 仓库：<https://github.com/1Lin-One/workshop-vault>
- 俄罗斯方块：<https://1lin-one.github.io/workshop-vault/works/tetris/index.html>
- 本机完整仓库：<http://localhost:8765/>
- 本机上传页：<http://localhost:8765/upload.html>
- 本地目录：`D:\deepseek\workshop\muse-tetris\vault`
- Muse 云端初始副本：`~/workspace/user/web-repo/`

## 两种使用模式

### 1. GitHub Pages 公网镜像

适合在任何设备上打开、展示和分享。公网页面是静态站点，不能在网页里直接写入新文件。
新增或更新作品有两种方式：

1. 打开 GitHub 仓库，使用 `Add file -> Upload files` 上传作品文件；
2. 让 AI 通过 GitHub API 或 Git 推送到 `main` 分支。

推送后 GitHub Pages 会自动重新构建，公网网址通常在一分钟内更新。

### 2. 本机完整仓库

本机服务额外提供真实的上传和索引 API：

- 首页：<http://localhost:8765/>
- 上传页：<http://localhost:8765/upload.html>
- 单作品下载：`/api/download/<slug>.zip`
- 本机服务默认只监听 `127.0.0.1`，不会暴露到公网。

## 目录结构

```text
vault/
├─ index.html           首页作品索引
├─ upload.html          本机添加作品页面
├─ assets/style.css     仓库通用样式
├─ repository.json      作品清单
├─ server.py            本机仓库服务
├─ start-repo.ps1       启动脚本
├─ stop-repo.ps1        停止脚本
├─ AGENTS.md            新对话使用的仓库规则
└─ works/
   └─ tetris/           作品：俄罗斯方块
      ├─ index.html
      ├─ tetris.css
      └─ tetris.js
```

## 新增作品约定

1. 一个作品一个目录：`works/<slug>/`。
2. 入口文件统一命名为 `index.html`。
3. 作品内部只用相对路径，保证在 GitHub Pages 和本机都能打开。
4. 更新 `repository.json` 的 `works` 列表和 `updatedAt`。
5. 不提交 `node_modules`、缓存、日志、临时压缩包和无关大文件。
6. 提交后验证：首页、作品入口、公网 URL 都能打开。

## 本机 API

```text
GET    /api/health
GET    /api/works
POST   /api/works
DELETE /api/works/<slug>
GET    /api/download/<slug>.zip
```

上传示例：

```python
import base64, json, urllib.request

with open("index.html", "rb") as fh:
    encoded = base64.b64encode(fh.read()).decode()

payload = {
    "title": "作品名",
    "slug": "my-work",
    "description": "一句话说明",
    "type": "page",
    "tags": ["网页"],
    "overwrite": False,
    "files": [{"path": "index.html", "contentBase64": encoded}],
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

## 启动与停止

```powershell
# 启动本机仓库
powershell -NoProfile -ExecutionPolicy Bypass -File .\start-repo.ps1

# 手机同一 Wi-Fi 临时访问（会监听 0.0.0.0）
powershell -NoProfile -ExecutionPolicy Bypass -File .\start-repo.ps1 -Lan

# 停止
powershell -NoProfile -ExecutionPolicy Bypass -File .\stop-repo.ps1
```

已注册 Windows 登录自启动任务 `MuseWorkshopRepo`。如果本机端口 8765 被占用，
先运行 `stop-repo.ps1`。

## GitHub 更新方法

### 网页上传

打开 <https://github.com/1Lin-One/workshop-vault/upload/main>，上传文件并提交。
适合新增少量文件；如果作品有很多子目录，保留目录结构会更方便用 Git 推送。

### AI / Git 推送

```powershell
git clone https://github.com/1Lin-One/workshop-vault.git
cd workshop-vault
# 修改或新增 works/<slug>/ 文件
# 更新 repository.json
git add .
git commit -m "Add new work"
git push
```

AI 后续需要自动更新时，可以在用户已登录 GitHub 的浏览器会话中临时生成有 `repo`
权限的 Token，用 API 推送；Token 不写入仓库、不写入 Git 配置，用完立即删除。

## 新对话如何继续使用

本机全局规则文件：`C:\Users\lin\.dsh\AGENTS.md`，DeepSeek Harness 新会话会自动加载。
规则要求：先检查本仓库和 `repository.json`，优先复用已有作品；需要交付网页、游戏或
资料时，保存到 `works/<slug>/`，更新索引，并同步推送到 GitHub，让公网 Pages 保持最新。

## 维护记录

- 2026-12-03：Muse 生成初始版本；本地增加上传 API、索引页、上传页、启动脚本和
  全局规则；发布到 GitHub Pages。
