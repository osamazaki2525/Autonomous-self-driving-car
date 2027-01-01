/**
 * @file  util.h
 * @brief Microsecond busy-wait based on the Cortex-M3 DWT cycle counter.
 */
#ifndef UTIL_H_
#define UTIL_H_

#include "stm32f1xx_hal.h"

static inline void DELAY_US(uint32_t us)
{
    CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
    DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;

    const uint32_t start = DWT->CYCCNT;
    const uint32_t cycles = us * (SystemCoreClock / 1000000U);
    while ((DWT->CYCCNT - start) < cycles)
    {
    }
}

#endif /* UTIL_H_ */
