# DDS Overdrive 1.0 · Toko
RG DDS V1.6.27 + KernelSU Next + Hybrid Mount。模块列表点「打开」启动双屏面板。首次打开安装随包签名的 io.toko.ddsod，无需给面板应用 root 权限。
上屏默认测试，手指左右拖动，松开后继续运动。可暂停后手动拖动。下屏默认设置。Y 互换界面，参数始终按物理屏幕区分。方向键上下选择，左右调节，A 确认或切档，L/R 调速，X 确认退出，B 两秒内连按两次退出。
初次默认中文、总开关关、两屏 75%。实时预览，保存配置后总开关、两屏强度和语言写入 /data/adb/ddsod/profile。正常退出撤销未保存的更改。再次进入或系统启动完成后恢复配置。恢复默认保留当前语言，需再保存。0% 旁路，100% 对应上游 rise 100、fall 115。
Open from KernelSU Next. Tap EN and Save profile for English. Y swaps views. Swipe to test motion. Up/down selects, left/right adjusts, A confirms, L/R changes speed, X asks to exit, double B quits. Unsaved changes revert on exit.
使用 SurfaceFlinger 启动器，存在黑屏风险。升级固件前卸载并重启。模块加载时禁用合成缓存，打开补偿时强制 GPU 合成，关闭解除强制。同步查询可能增加帧时间。两屏共用上屏标定表。
恢复时用 KernelSU 安全模式或 root shell 执行 touch /data/adb/modules/ddsod/disable 后重启。构建时先执行 pwsh -File panel/build.ps1，再设置 NDK 并执行 bash build.sh。
