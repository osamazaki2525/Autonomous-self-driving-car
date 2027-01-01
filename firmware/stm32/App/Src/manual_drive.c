/**
 * @file  manual_drive.c
 * @brief Manual driving commands with ultrasonic distance guarding.
 */
#include "manual_drive.h"
#include "alarm.h"
#include "app_config.h"
#include "comm.h"
#include "drive.h"
#include "main.h"

void ManualDrive_Forward(void)
{
    const float Front_Distance = HCSR04_Read(HCSR04_SENSOR2);
    if (Front_Distance > SAFE_DISTANCE)
    {
        Alarm_Subsystem(ALARM_LOW_LEVEL);
        UART_SendString("Moving Forward \r\n");
        UART_SendString("Distance = ");
        UART_SendFloat(Front_Distance + 1);
        UART_SendString("\r\n");
        move_forward();
    }
    else if ((Front_Distance > THRESHOLD_DISTANCE) && (Front_Distance <= SAFE_DISTANCE))
    {
        Alarm_Subsystem(ALARM_MEDIUM_LEVEL);
        UART_SendString("Moving Forward \r\n");
        UART_SendString("Distance = ");
        UART_SendFloat(Front_Distance + 1);
        UART_SendString("\r\n");
        move_forward();
    }
    else if (Front_Distance < THRESHOLD_DISTANCE)
    {
        Alarm_Subsystem(ALARM_HIGH_LEVEL);
        UART_SendString("Stopped \r\n");
        UART_SendString("Distance = ");
        UART_SendFloat(Front_Distance + 1);
        UART_SendString("\r\n");
        stop();
    }
}

void ManualDrive_Backward(void)
{
    const float Backward_Distance = HCSR04_Read(HCSR04_SENSOR6);
    if (Backward_Distance > SAFE_DISTANCE)
    {
        Alarm_Subsystem(ALARM_LOW_LEVEL);
        UART_SendString("Moving Forward \r\n");
        UART_SendString("Distance = ");
        UART_SendFloat(Backward_Distance + 1);
        UART_SendString("\r\n");
        move_backward();
    }
    else if ((Backward_Distance > THRESHOLD_DISTANCE) && (Backward_Distance <= SAFE_DISTANCE))
    {
        Alarm_Subsystem(ALARM_MEDIUM_LEVEL);
        UART_SendString("Moving Forward \r\n");
        UART_SendString("Distance = ");
        UART_SendFloat(Backward_Distance + 1);
        UART_SendString("\r\n");
        move_backward();
    }
    else if (Backward_Distance < THRESHOLD_DISTANCE)
    {
        Alarm_Subsystem(ALARM_HIGH_LEVEL);
        UART_SendString("Stopped \r\n");
        UART_SendString("Distance = ");
        UART_SendFloat(Backward_Distance + 1);
        UART_SendString("\r\n");
        stop();
    }
}

void ManualDrive_Right(void)
{
    const float Right_Distance = HCSR04_Read(HCSR04_SENSOR1);
    if (Right_Distance > ADAPTIVE_DISTANCE)
    {
        Alarm_Subsystem(ALARM_LOW_LEVEL);
        UART_SendString("Moving Right\r\n");
        UART_SendString("Distance = ");
        UART_SendFloat(Right_Distance + 1);
        UART_SendString("\r\n");
        move_right();
    }
    else if ((Right_Distance > SAFE_DISTANCE) && (Right_Distance <= ADAPTIVE_DISTANCE))
    {
        Alarm_Subsystem(ALARM_MEDIUM_LEVEL);
        UART_SendString("Moving Right\r\n");
        UART_SendString("Distance = ");
        UART_SendFloat(Right_Distance + 1);
        UART_SendString("\r\n");
        move_right();
    }
    else if (Right_Distance < SAFE_DISTANCE)
    {
        Alarm_Subsystem(ALARM_HIGH_LEVEL);
        UART_SendString("Moving Right\r\n");
        UART_SendString("Distance = ");
        UART_SendFloat(Right_Distance + 1);
        UART_SendString("\r\n");
        stop();
    }
}

void ManualDrive_Left(void)
{
    const float Left_Distance = HCSR04_Read(HCSR04_SENSOR3);
    if (Left_Distance > ADAPTIVE_DISTANCE)
    {
        Alarm_Subsystem(ALARM_LOW_LEVEL);
        UART_SendString("Moving Left\r\n");
        UART_SendString("Distance = ");
        UART_SendFloat(Left_Distance + 1);
        UART_SendString("\r\n");
        move_left();
    }
    else if ((Left_Distance > SAFE_DISTANCE) && (Left_Distance <= ADAPTIVE_DISTANCE))
    {
        Alarm_Subsystem(ALARM_MEDIUM_LEVEL);
        UART_SendString("Moving Left\r\n");
        UART_SendString("Distance = ");
        UART_SendFloat(Left_Distance + 1);
        UART_SendString("\r\n");
        move_left();
    }
    else if (Left_Distance < SAFE_DISTANCE)
    {
        Alarm_Subsystem(ALARM_HIGH_LEVEL);
        UART_SendString("Moving Left\r\n");
        UART_SendString("Distance = ");
        UART_SendFloat(Left_Distance + 1);
        UART_SendString("\r\n");
        stop();
    }
}
