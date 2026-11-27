# s32k144_HIL_PID_CAN1

HIL PID 固件的 CAN1 版本。与原版 `s32k144_HIL_PID` (CAN0) 功能完全一致，
只是把 CAN 控制器从 FlexCAN0 换到了 FlexCAN1。

## 为什么有这个版本

板载 DB9 接的是 CAN1 (原理图 V2.1: U37 的 2 脚=CAN1LO, 7 脚=CAN1HO)，
而原版固件用 CAN0 (蓝色 H6 端子)。用这个版本可以直接拿标准 DB9 线
(公对母直通) 连 PXI-8513，不用做转接板。

## 硬件连接

  S32 板载 DB9 (公头) --DB9 线--> PXI-8513 PORTx (公头)
  
  用公对母 DB9 直通线。板载 DB9 引脚 (V2.1 原理图):
    Pin 2 = CAN_L, Pin 7 = CAN_H, Pin 3 = GND (标准定义)

  CAN1 的 120 欧终端: 原理图 R50 已固定接在 CAN1HO/CAN1LO 之间，
  S32 这头不用再加。8513 那头按 NI 要求加 120 欧 (总线末端)。

## 相对原版的改动 (共 3 处)

  1. Sources/can_cmd.c : can_pal0_instance -> can_pal1_instance (6 处)
                         can_pal0_Config0 -> can_pal1_Config0 (1 处)
  2. Sources/can_hil.c : can_pal0_instance -> can_pal1_instance (2 处)
  3. 引脚复用: 不用改！原工程 pin_mux.c 里 PTA12/PTA13 已经配成 ALT3
     (CAN1_RX/TX)，和原理图一致。

can_pal1 的波特率配置和 can_pal0 完全相同 (500kbps, 16 个 MB)。
0x10 控灯协议也一起搬到了 CAN1 (同一条总线)。

## 使用

S32DS 直接导入本工程，编译，J-Link 烧录 Debug_FLASH 下的 elf。
如果 CAN1 不通，把原版 s32k144_HIL_PID (CAN0) 烧回去即可，互不影响。
