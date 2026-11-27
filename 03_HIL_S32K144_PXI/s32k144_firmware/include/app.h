/*
 * app.h
 * PMPC-HIL 应用层接口 (10ms 快任务 + 1s 慢任务)。
 */
#ifndef APP_H
#define APP_H

#include <stdint.h>

typedef struct
{
    uint32_t tick;
    uint32_t exec_max_us;
    uint32_t exec_last_us;
    uint32_t overrun_cnt;
    uint32_t feed_cnt;
} app_stat_t;

void APP_Init(void);
void APP_Step10ms(void);
void APP_SlowTask1s(void);

#endif /* APP_H */
