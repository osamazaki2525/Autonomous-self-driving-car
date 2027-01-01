/**
 * @file  alarm.c
 * @brief LED and buzzer warning levels.
 */
#include "alarm.h"
#include "app_config.h"
#include "main.h"

void Alarm_Subsystem(uint8_t alarmLevel)
{
    if (ALARM_OFF == alarmLevel)
    {
        Buzzer_OFF();
        LED_OFF(GREEN_LED);
        LED_OFF(YELLOW_LED);
        LED_OFF(RED_LED);
    }
    else if (ALARM_LOW_LEVEL == alarmLevel)
    {
        Buzzer_OFF();
        LED_ON(GREEN_LED);
        LED_OFF(YELLOW_LED);
        LED_OFF(RED_LED);
    }
    else if (ALARM_MEDIUM_LEVEL == alarmLevel)
    {
        Buzzer_OFF();
        LED_OFF(GREEN_LED);
        LED_ON(YELLOW_LED);
        LED_OFF(RED_LED);
    }
    else if (ALARM_HIGH_LEVEL == alarmLevel)
    {
        Buzzer_ON();
        LED_OFF(GREEN_LED);
        LED_OFF(YELLOW_LED);
        LED_ON(RED_LED);
    }
    else
    {
        /* Nothing */
    }
}
