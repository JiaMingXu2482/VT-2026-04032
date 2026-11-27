/*
 * main.c (PMPC-HIL S32K144 112 MHz HSRUN, CAN-Burst-Synced 100 Hz)
 *
 * 1. Switch system clock to HSRUN 112 MHz (SPLL = 8MHz * 28 / 2 = 112MHz)
 *    - FlexCAN1 uses SOSC 8 MHz, LPIT0 uses FIRC 48 MHz, LPUART1 uses SIRC 8 MHz.
 * 2. Hard-synced trigger: fires APP_Step10ms() immediately when all 9 PXI CAN frames
 *    (0x100..0x108) arrive (guard >= 5 ms), with 12 ms fallback timer when CAN is idle.
 * 3. 1 s slow task -> APP_SlowTask1s()
 */
#include "Cpu.h"
#include "uart.h"
#include "delay.h"
#include "app.h"
#include "wdog.h"
#include "hil_timer.h"
#include "can_hil.h"

/* Switch S32K144 from default RUN (48 MHz FIRC) to HSRUN (112 MHz SPLL) */
static void switch_to_hsrun_112mhz(void)
{
    SMC->PMPROT |= SMC_PMPROT_AHSRUN_MASK;
    SMC->PMCTRL = (SMC->PMCTRL & ~SMC_PMCTRL_RUNM_MASK) | SMC_PMCTRL_RUNM(3u);
    while ((SMC->PMSTAT & SMC_PMSTAT_PMSTAT_MASK) != 0x80u)
    {
    }
}

int main(void)
{
  /*** Processor Expert internal initialization. DON'T REMOVE THIS CODE!!! ***/
  #ifdef PEX_RTOS_INIT
    PEX_RTOS_INIT();
  #endif
  /*** End of Processor Expert internal initialization.                    ***/
    int exit_code = 0;
    uint32_t last_slow_tick = 0u;
    uint32_t last_step_t48;

    /* 1. Initialize clocks (8MHz SOSC -> 112MHz SPLL & HCCR) */
    CLOCK_SYS_Init(g_clockManConfigsArr, CLOCK_MANAGER_CONFIG_CNT,
                   g_clockManCallbacksArr, CLOCK_MANAGER_CALLBACK_CNT);
    CLOCK_SYS_UpdateConfiguration(0U, CLOCK_MANAGER_POLICY_AGREEMENT);

    /* 2. Switch to 112 MHz HSRUN mode */
    switch_to_hsrun_112mhz();

    (void)delay_init();
    PINS_DRV_Init(NUM_OF_CONFIGURED_PINS, g_pin_mux_InitConfigArr);
    LPUART_DRV_Init(INST_LPUART1, &lpuart1_State, &lpuart1_InitConfig0);

    if (WDOG_WasWdogReset() != 0u)
    {
        u1_printf("\r\n[BOOT] last reset: WDOG timeout\r\n");
    }
    else
    {
        u1_printf("\r\n[BOOT] power-on / debugger reset\r\n");
    }

    APP_Init();
    HIL_TimerInit();   /* LPIT0 Ch0 10ms slow tick + Ch1 48MHz free-running us timer */
    last_step_t48 = HIL_TimerNow48M();

    u1_printf("[BOOT] PMPC-HIL ready (CAN-synced): PXI->0x100..0x108, S32->0x200..0x203 @100Hz\r\n");

    for (;;)
    {
        uint32_t dt_us = HIL_TimerElapsedUs(last_step_t48);
        if ((CANHIL_BurstReady() && (dt_us >= 5000u)) || (dt_us >= 12000u))
        {
            last_step_t48 = HIL_TimerNow48M();
            g_hil_tick = 0u;
            APP_Step10ms();
        }

        if ((g_hil_tick_cnt - last_slow_tick) >= 100u)
        {
            last_slow_tick = g_hil_tick_cnt;
            APP_SlowTask1s();
        }
    }

    #ifdef PEX_RTOS_START
      PEX_RTOS_START();
    #endif
    for (;;)
    {
        if (exit_code != 0)
        {
            break;
        }
    }
    return exit_code;
}
