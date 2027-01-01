/**
 * @file  alarm.h
 * @brief LED and buzzer warning levels.
 */
#ifndef ALARM_H_
#define ALARM_H_

#include <stdint.h>

#define ALARM_OFF            0
#define ALARM_LOW_LEVEL      1
#define ALARM_MEDIUM_LEVEL   2
#define ALARM_HIGH_LEVEL     3

void Alarm_Subsystem(uint8_t alarmLevel);

#endif /* ALARM_H_ */
