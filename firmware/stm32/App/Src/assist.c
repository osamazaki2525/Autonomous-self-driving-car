/**
 * @file  assist.c
 * @brief Driver-assistance features: obstacle avoidance and blind spot
 * warning.
 */
#include "assist.h"
#include "alarm.h"
#include "app_config.h"
#include "comm.h"
#include "drive.h"
#include "main.h"

void Obstacle_Avoidance(float Front_Distance, float Right_Distance, float Left_Distance)
{
    static uint8_t avoidanceState = 0; // 0=normal, 1=backing up, 2=turning
    static uint32_t maneuverEndTime = 0;

    // Check if we're in the middle of a maneuver
    if (avoidanceState > 0)
    {
        if (HAL_GetTick() < maneuverEndTime)
        {
            return; // Still executing maneuver
        }
        else
        {
            // Maneuver complete, return to normal state
            avoidanceState = 0;
            stop();
            HAL_Delay(100); // Small delay to get fresh sensor readings
            return;
        }
    }

    // Perform obstacle avoidance logic
    if (Front_Distance < SAFE_DISTANCE)
    {
        // Front obstacle detected - start avoidance maneuver
        UART_SendString("Front obstacle - moving backward\r\n");
        stop();
        move_backward();
        avoidanceState = 1;
        maneuverEndTime = HAL_GetTick() + 3000; // Back up for 3 seconds
    }
    else if (Right_Distance < SAFE_DISTANCE || Left_Distance < SAFE_DISTANCE)
    {
        // Side obstacle detected - choose best direction
        if (Right_Distance < Left_Distance)
        {
            UART_SendString("Right closer - moving left\r\n");
            move_left();
        }
        else
        {
            UART_SendString("Left closer - moving right\r\n");
            move_right();
        }
        avoidanceState = 2;
        maneuverEndTime = HAL_GetTick() + 3000; // Turn for 3 seconds
    }
    else
    {
        // No obstacle detected - move forward
        UART_SendString("Moving forward\r\n");
        UART_SendString("Distance = ");
        UART_SendFloat(Front_Distance);
        UART_SendString("\r\n");
        move_forward();
    }
}

void BlindSpot_Detection(float BlindSpot_Right, float BlindSpot_Left)
{
    // For blind spot detection
    if ((BlindSpot_Right > THRESHOLD_DISTANCE) && (BlindSpot_Right < SAFE_DISTANCE))
    {
        Alarm_Subsystem(ALARM_MEDIUM_LEVEL);
        UART_SendString("Take care of your right!! \r\n");
        UART_SendString("Your blind spot is not safe\r\n");
    }
    else if (BlindSpot_Right < THRESHOLD_DISTANCE)
    {
        Alarm_Subsystem(ALARM_HIGH_LEVEL);
        UART_SendString("Danger on your right!!!\r\n");
    }
    else if ((BlindSpot_Left > THRESHOLD_DISTANCE) && (BlindSpot_Left < SAFE_DISTANCE))
    {
        Alarm_Subsystem(ALARM_MEDIUM_LEVEL);
        UART_SendString("Take care of your left!! \r\n");
        UART_SendString("Your blind spot is not safe\r\n");
    }
    else if (BlindSpot_Left < THRESHOLD_DISTANCE)
    {
        Alarm_Subsystem(ALARM_HIGH_LEVEL);
        UART_SendString("Danger on your left!!!\r\n");
    }
    else
    {
        UART_SendString("Your blind spots are safe\r\n");
        Alarm_Subsystem(ALARM_LOW_LEVEL);
    }
}
