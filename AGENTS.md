# Workshop 工作区规则

## 当前长期仓库

- 本地根目录：`D:\deepseek\workshop\muse-tetris\vault`
- 本机首页：`http://localhost:8765/`
- 本机上传页：`http://localhost:8765/upload.html`
- GitHub 仓库：`https://github.com/1Lin-One/workshop-vault`
- GitHub Pages：`https://1lin-one.github.io/workshop-vault/`
- 现有作品：`tetris`（俄罗斯方块，入口 `works/tetris/index.html`）
- 云端副本：Muse 工作区 `~/workspace/user/web-repo/`

## 执行约定

- 与网页、游戏、工具、可视化或资料交付相关的任务，默认保存到上述仓库，不新建平级散落目录。
- 新增作品使用 `works/<slug>/`，同步更新 `repository.json` 与 `updatedAt`，验证本机页面后推送 GitHub `main`。
- GitHub Pages 是静态镜像，只读；真实上传 API 只在 `http://localhost:8765/` 可用。
- 需要更新公网内容时，使用 GitHub 网页上传或临时 Token/API；不要把 Token 写入仓库、Git 配置或回复正文。
- 本机服务由 `start-repo.ps1` 启动，默认监听 `127.0.0.1:8765`；Windows 登录自启动任务名为 `MuseWorkshopRepo`。
- 修改或删除已有作品前确认用户意图；保持仓库轻量，不保留依赖、缓存、安装包和临时文件。
- 任务结束后报告公网 URL、本机 URL、涉及文件路径和同步状态。
