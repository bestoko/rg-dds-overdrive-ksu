# DDS Overdrive V1.0

简体中文 · [English](README_EN.md) · [下载 KernelSU 模块](https://github.com/bestoko/rg-dds-overdrive-ksu/releases/download/V1.0/rg-dds-overdrive-V1.0.zip)

为 **ANBERNIC RG DDS** 的两块 60 Hz LCD 提供系统级拖影补偿。上、下屏独立调节，支持实时预览、手柄操作和开机恢复。当前安装包仅接受 **V1.6.27、arm64、匹配的原厂 SurfaceFlinger**。作者 **Toko**。

## 边看边调

默认上屏测试，下屏设置。左右拖动测试图，或让它自动往返。**按 Y 或点「换屏」**，即可在上屏调节、下屏预览。交换界面不会互换两块屏的强度。

<img src="docs/media/zh.png" width="600" alt="DDS Shot 冰川白双屏实机截图，上屏运动测试，下屏中文调节面板">

### 上屏对比

左边关闭补偿（原厂画面），右边极速 115%。点击动图下载[无壳拼接 MP4](https://github.com/bestoko/rg-dds-overdrive-ksu/releases/download/V1.0/stock-vs-max.mp4)。

[![两次上屏录制，左侧关闭，右侧极速](docs/media/comparison.gif)](https://github.com/bestoko/rg-dds-overdrive-ksu/releases/download/V1.0/stock-vs-max.mp4)

录屏记录的是数字画面，无法拍到液晶实际拖影。两段按图案位置对齐，仅演示相同速度下的测试场景。请在掌机上切换档位观察尾迹，测量响应时间需外部高速相机。

## 安装

1. 先确认 KernelSU 可用，并准备好安全模式或恢复手段。实测环境为 KernelSU Next 和 Hybrid Mount 6.2.6。
2. 在管理器的模块页安装 [Hybrid Mount](https://github.com/Hybrid-Mount/meta-hybrid_mount/releases) 元模块，重启后确认已启用。已有其他挂载元模块时先处理冲突。
3. 从本项目 [Release](https://github.com/bestoko/rg-dds-overdrive-ksu/releases/tag/V1.0) 选择模块 ZIP（不要选 Source code），在模块页从本地安装，然后重启。
4. 展开 **DDS Overdrive → 打开**。首次启动自动安装随包的双屏面板。打开总开关，选择档位。点「保存配置」保存总开关、上下屏强度和语言，下次打开及开机后自动读取。正常退出会撤销未保存的预览。初始为中文、总开关关闭、两屏 75%。

| 档位 | 建议用途 |
|---|---|
| 关闭 0% | 对照原厂画面，或单独停用一块屏 |
| 柔和 50% | 阅读、菜单和日常滚动 |
| 标准 75% | RPG、模拟器，推荐从这里开始 |
| 快速 100% | 动作和横版卷轴游戏 |
| 极速 115% | 快速仍有明显拖尾时试用，出现亮边或暗边就降档 |

方向键上下选择、左右微调，A 确认或切档，L/R 调速，START 查看说明。X 弹出退出确认，或在主界面两秒内连按两次 B 退出。点 EN 切换英文。

## 工作原理与限制

模块在 SurfaceFlinger 合成画面时比较前后两帧。像素需要变亮就短暂给出更亮的颜色，变暗则反向补偿，随后回到目标颜色。两屏共用上屏标定表，独立缩放力度。纯黑和纯白之间几乎没有补偿余量。模块不改屏幕电压或刷新率。

**实验性系统模块**。挂载会替换合成器启动入口，存在黑屏风险。模块加载时禁用合成缓存，补偿开启后强制 GPU 合成，可能增加耗电和帧耗时。升级固件前卸载并重启。若无法正常显示，使用 KernelSU 安全模式，或在可用的 root shell 中执行 `touch /data/adb/modules/ddsod/disable` 后重启。

## 致谢

感谢原作者 [ctyldsley/rg-dds-overdrive](https://github.com/ctyldsley/rg-dds-overdrive) 的算法、标定表和合成器实现，以及 [Shigarui 的分支](https://github.com/Shigarui/rg-dds-overdrive-Shig) 的通道修正。带壳截图与逐帧采集使用 [DDS Shot](https://github.com/bestoko/DDS-Shot)。保留上游 [MIT 许可](LICENSE)。
