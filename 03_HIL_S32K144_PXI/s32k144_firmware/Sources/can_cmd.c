/*
 * can_cmd.c
 * CAN远程命令接收实现。
 *
 * 做法照抄你原来 CAN 例程的套路: 接收邮箱 + 中断回调。
 * 中断里只做两件事: 把帧拷走、立标志、重新挂接收。
 * 真正的解包放在 CANCMD_Poll() 里 (主循环 10ms 调一次, 不在中断里干重活)。
 *
 * HIL 最小系统改动: MB0 本来就是掩码 0 全收, 中断里按 ID 分流:
 *   0x10  -> 远程调试命令 (原有功能)
 *   0x100 -> 转交 CANHIL_OnFrame() (plant 发来的 y / psi)
 */
#include "Cpu.h"
#include "can_cmd.h"
#include "can_hil.h"

#define CANCMD_RX_MB      (13u)  /* 0x10 远程调试命令专用邮箱 */
#define CANHIL_RX_MB_BASE (0u)   /* MB0..MB8 分别对应 0x100..0x108，一 ID 一硬件邮箱 */

/* MUST be static const: CAN_ConfigRxBuff() stores the raw pointer in s_hwObjConfigs[]! */
static const can_buff_config_t s_rx_cfg =
{
    .enableFD  = false,
    .enableBRS = false,
    .fdPadding = 0u,
    .idType    = CAN_MSG_ID_STD,
    .isRemote  = false
};

static volatile uint8_t       s_new_frame = 0u;
static volatile uint8_t       s_cmd_d0    = 0u;
static can_message_t          s_cmd_msg;
static can_message_t          s_hil_msgs[CANHIL_RX_COUNT];
static uint8_t                s_wdog_hold     = 0u;  /* 跟随最新一帧的bit1 */
static uint8_t                s_leds_off      = 0u;  /* 跟随最新一帧的bit2 */
static uint8_t                s_ctrl_mode_ovr = 0u;  /* bits4..5: 0=不覆盖, 1=A, 2=B, 3=C */

/* CAN1接收中断回调: 仅处理 RX_COMPLETE，先拷贝数据再重新挂该邮箱接收，杜绝覆盖与串帧 */
static void cancmd_rx_callback(uint32_t instance, can_event_t event,
                               uint32_t buffIdx, void *flexcanState)
{
    (void)instance;
    (void)flexcanState;

    if (event != CAN_EVENT_RX_COMPLETE)
    {
        return;
    }

    if (buffIdx < CANHIL_RX_COUNT)
    {
        CANHIL_OnFrame(&s_hil_msgs[buffIdx]);
        (void)CAN_Receive(&can_pal1_instance, buffIdx, &s_hil_msgs[buffIdx]);
    }
    else if (buffIdx == CANCMD_RX_MB)
    {
        if (s_cmd_msg.id == CANCMD_ID)
        {
            s_cmd_d0    = s_cmd_msg.data[0];
            s_new_frame = 1u;
        }
        (void)CAN_Receive(&can_pal1_instance, CANCMD_RX_MB, &s_cmd_msg);
    }
}

void CANCMD_Init(void)
{
    uint32_t i;

    CAN_Init(&can_pal1_instance, &can_pal1_Config0);

    /* MB0..MB7 分别精确绑定 0x100..0x107 (掩码 0x7FF), 8 帧连发零丢帧、零串帧 */
    for (i = 0u; i < CANHIL_RX_COUNT; i++)
    {
        (void)CAN_ConfigRxBuff(&can_pal1_instance, CANHIL_RX_MB_BASE + i,
                               &s_rx_cfg, CANHIL_ID_RX_BASE + i);
        (void)CAN_SetRxFilter(&can_pal1_instance, CAN_MSG_ID_STD,
                              CANHIL_RX_MB_BASE + i, 0x7FFu);
    }

    /* MB12 精确绑定 0x10 调试命令 */
    (void)CAN_ConfigRxBuff(&can_pal1_instance, CANCMD_RX_MB, &s_rx_cfg, CANCMD_ID);
    (void)CAN_SetRxFilter(&can_pal1_instance, CAN_MSG_ID_STD, CANCMD_RX_MB, 0x7FFu);

    CAN_InstallEventCallback(&can_pal1_instance, &cancmd_rx_callback, (void *)0);

    for (i = 0u; i < CANHIL_RX_COUNT; i++)
    {
        (void)CAN_Receive(&can_pal1_instance, CANHIL_RX_MB_BASE + i, &s_hil_msgs[i]);
    }
    (void)CAN_Receive(&can_pal1_instance, CANCMD_RX_MB, &s_cmd_msg);
}

void CANCMD_Poll(can_cmd_t *cmd)
{
    cmd->toggle_led2 = 0u;

    if (s_new_frame != 0u)
    {
        uint8_t d0 = s_cmd_d0;
        s_new_frame = 0u;

        /* 每收到一帧bit0=1, 就算"按了一次": 单次发送=翻转一次 */
        if ((d0 & 0x01u) != 0u)
        {
            cmd->toggle_led2 = 1u;
        }
        /* bit1是电平语义: 1=停喂, 0=恢复。复位后RAM清零, 自动恢复喂狗。 */
        s_wdog_hold = ((d0 & 0x02u) != 0u) ? 1u : 0u;
        /* bit2是电平语义: 1=4个用户LED全灭(一键关灯), 0=恢复正常。 */
        s_leds_off = ((d0 & 0x04u) != 0u) ? 1u : 0u;
        /* bits4..5: 0=不覆盖(跟随0x107), 1=强制A, 2=强制B, 3=强制C */
        s_ctrl_mode_ovr = (uint8_t)((d0 >> 4) & 0x03u);
    }

    cmd->wdog_hold     = s_wdog_hold;
    cmd->leds_off      = s_leds_off;
    cmd->ctrl_mode_ovr = s_ctrl_mode_ovr;
}
