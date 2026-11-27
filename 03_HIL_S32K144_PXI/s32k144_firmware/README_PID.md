# s32k144_HIL_PID: PID 车速控制 HIL

S32K144 运行 PID 车速控制器 (10ms 一拍), 经 CAN 与车辆模型闭环。
PC 端用 `plant_long.py` (纵向模型, 1ms) 先验证; NI 端用 LabVIEW + PXI-8513
按下面字节布局对接 CarSim。

## CAN 矩阵 (500kbps, 标准帧, 小端)

### 0x100: PXI/PC -> S32, 1ms
| 字节 | 内容 | 类型 | 单位 |
|---|---|---|---|
| 0..1 | Vx | int16 | 0.01 km/h/LSB |
| 2..3 | frame_cnt | uint16 | 每 1ms 帧加 1, 丢帧检测用 |
| 4..7 | 保留 | - | 填 0 |

### 0x200: S32 -> PXI/PC, 10ms
| 字节 | 内容 | 类型 | 单位 |
|---|---|---|---|
| 0..1 | throttle | uint16 | 0.01 %/LSB (0..10000 = 0..100%) |
| 2..3 | pcon | uint16 | 0.001 MPa/LSB |
| 4 | heartbeat | uint8 | 每秒加 1 |
| 5 | fault | uint8 | 1 = CAN 超时故障 |
| 6..7 | 保留 | - | 填 0 |

## 控制器

`Sources/controller.c`: PID, e = Vset - Vx, u 限幅 [-1,1],
u>=0 -> 油门=u, 制动=0; u<0 -> 油门=0, 制动=-u*8MPa。
条件积分抗饱和 + 积分限幅 1/Ki。

- 目标车速: `include/controller.h` 的 `CTRL_VSET_KMH` (默认 60.0f), 改一行即可
- 参数: Kp=0.12, Ki=0.045, Kd=0.006 (PC 纵向模型整定, 2000kg, 含 int16 量化)
  - 0->60km/h: 超调 +1.1km/h, 约 10.8s 进入 ±0.5km/h
  - 80->40km/h: 下冲 -1.3km/h, 制动正常介入

## 安全策略

50ms 收不到 0x100 -> fault=1, throttle=0, pcon=0 (滑行), LED4 亮,
0x200 字节 5 置 1; 恢复收帧后自动解除。

## LED

- LED1: 1Hz 心跳
- LED2: 油门激活 (throttle > 1%)
- LED3: 制动激活 (pcon > 0.05MPa)
- LED4: CAN 超时故障

## 串口 (115200/8/1, PTC7-TX/PTC6-RX)

每秒一行:
`[HIL] tick=.. vx=.. vset=.. thr=.. pcon=.. err=.. lost=.. age=.. fault=.. max=..us ov=.. feed=..`

## 与 Min 版的区别

`s32k144_HIL_Min` (预瞄横向控制, y/psi->delta) 保留不动;
本工程由 Min 版复制改名而来, 只替换了 controller.c/.h、can_hil.c/.h、
app.c/.h, 其余 (CAN 驱动、看门狗、定时器、串口、0x10 远程命令) 完全相同。
以后换 MPC: 只替换 controller.c/.h 即可。
