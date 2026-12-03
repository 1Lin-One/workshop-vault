# Workshop 工作区规则

## 当前长期仓库

- 根目录：`D:\deepseek\workshop\muse-tetris\vault`
- 首页：`http://127.0.0.1:8765/`
- 上传页：`http://127.0.0.1:8765/upload.html`
- 索引：`repository.json`
- 现有作品：`tetris`（俄罗斯方块，入口 `works/tetris/index.html`）
- 云端镜像：Muse 工作区 `~/workspace/user/web-repo/`

## 执行约定

- 与网页、游戏、工具、可视化或资料交付相关的任务，默认保存到上述仓库，不新建平级散落目录。
- 新增作品使用 `works/<slug>/`，同步更新 `repository.json`；通过 `POST /api/works` 或直接写文件后验证。
- 仓库服务由 `start-repo.ps1` 启动，默认监听 `127.0.0.1:8765`；系统登录任务名为 `MuseWorkshopRepo`。
- 修改或删除已有作品前先确认用户意图；只读查看、测试和修复不破坏现有作品。
- 保持仓库轻量，不下载或保留不必要的依赖、缓存、安装包和临时文件。
- 任务结束后报告可访问 URL、涉及的文件路径，以及必要的云端备份信息。
