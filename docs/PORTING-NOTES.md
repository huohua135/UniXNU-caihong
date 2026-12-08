# caihong 移植笔记（从 sweet/shim 路线带过来）

## 前一条路线做到了什么（2026-12-08）

在 sweet 内核 + shim 载入 + 单 HFS 根镜像上：

```
mount: /dev/ufsroot0 on / (hfs)      ✔
Early boot complete                 ✔ 首次达成
launchd / SpringBoard / backboardd  ✔ 起来并画了 8 帧（logo）
SWEET AMFI 服务（lsd sel 6）        ✔ 被调用
```

镜像侧修好的两件事（对 UniXNU 也有参考价值）：

1. **符号链接**：从 HFS 镜像提取必须保留 symlink；Windows 上要先开开发者模式，
   否则 2328 个链接变成 0 字节文件，`mount-phase-1` 直接失败（exit 72）。
2. **launchd.plist 格式**：用 plistlib 重存会改格式；如果必须改，保持原格式
   （二进制还是二进制、XML 还是 XML）。

## 为什么停在 logo（结构性问题）

- 我们的镜像只有**一个 HFS 根卷**，没有独立 **APFS Data 卷**（日志 `mount: data volume missing`）
- iOS 16 的 `SystemAppMigrator` → `appstored` → `DMPerformMigration` 链路需要可写 Data 容器
- SpringBoard 的 `BKSSystemShellService._checkIn` 等 `checkInAndWaitForDataMigration:` 的回复，一直等不到
- sweet 内核没有 APFS，补不了这个洞 → 必须换到 UniXNU（自带 APFS + Data seed）

## 已知硬件参数（写代码时直接用）

| 项 | 值 |
|---|---|
| 面板 | 3000×2120，stride 12000，帧缓冲物理地址 `0xd5100000` |
| 逻辑分辨率 | 1125×2436（CoreAnimation 只按这个尺寸渲染） |
| UFS 控制器 | 物理地址 `0x1d84000`，UFS 4.0 |
| 分区 | `unixnu`，4K LBA 90231552..123785983（128 GiB） |
| ADT | 必须高地址：dram-base `0x8C0000000` |
| 显示心跳 | `sweetfb_hz` 控制拷贝频率，单核下 5Hz 可用 |

## 调试设施（已验证可用）

- **USB 实时日志**：内核把 console 打成 UDP → `192.168.7.2` → 主机 `192.168.7.1:5140`；
  Windows 侧用 Zadig 把 `1209:0001` 绑 WinUSB，`tools/usb_livelog2.py` 走 libusb
  （claim interface 1 + alt setting 1），应答 ARP、解析 UDP、落盘。
- **ring 日志**：内核 console 写在根分区最后 1025×4KiB；recovery 下 `dd` 读取。
- **panic 打印**：0095/0098 补丁让早期 panic 支持 `%s/%d/%x/%llx`。

## 同 SoC 参考

- `tycykp/UniXNU-OnePlus-Ace5`（SM8650）：到 Hello/Setup，卡在安装/迁移与 GPU
- `UniXNU/UniXNU-sheng`（SM8550）：到桌面，NativeAdreno 740 + NativeUFS + Novatek touch
- Ace5 的 `--startup-compat --migration-baseline --skip-setup` 配方与 SETUP_SWITCH.md
