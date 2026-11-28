# 团团 · 桌面小宠物

用 Python 和 Tkinter 编写的 Windows 桌面小猫。透明背景、始终置顶，角色由代码绘制，不需要图片素材或第三方依赖。

## 启动

安装包含 Tkinter 的 Python 3（开发时使用 Python 3.14），双击 `启动团团.bat`，或者在本目录运行：

```powershell
python desktop_pet.py
```

希望启动时不显示终端窗口，可以运行 `pythonw desktop_pet.py`。

## 操作

- 按住小猫拖动：调整位置。
- 单击小猫：摸摸它，显示一句互动话语。
- 右键小猫：切换自由散步、睡觉，回到右下角，或退出。
- 窗口获得焦点时按 Esc：退出。

小猫会自动眨眼和轻轻起伏。散步默认关闭，睡觉时停止散步；不读写你的文档，不连接网络。当前版本为单屏桌面设计，没有开机自启和位置保存。

## 项目文件

- `desktop_pet.py`：程序源码，外观、动作和交互都在这里修改。
- `启动团团.bat`：Windows 双击启动入口。
- `.git`：Git 管理的版本记录，请不要手动修改。
- `.gitignore`：忽略 Python 缓存与构建产物。

检查程序：`python desktop_pet.py --smoke-test`。

这是可运行的源码版本，尚未打包成独立 exe；使用时需要安装 Python。

## 说明

- 分支：`main`
- 远程：`origin` → https://github.com/396041263-debug/GIT.git
