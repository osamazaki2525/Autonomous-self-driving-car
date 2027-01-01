/**
 * @file  app.c
 * @brief Command dispatcher: receives a mode over UART and repeats it until changed.
 */
#include <string.h>

#include "app.h"
#include "alarm.h"
#include "app_config.h"
#include "assist.h"
#include "comm.h"
#include "drive.h"
#include "main.h"
#include "manual_drive.h"
#include "parking.h"

#define TRIGGER_PERIOD_ITERATIONS 10

extern UART_HandleTypeDef huart1;
extern TIM_HandleTypeDef htim2;
extern TIM_HandleTypeDef htim4;

static uint8_t current_state = 0;
static uint8_t send_flag = 0;
static uint16_t trigger_ticks = 0;

void App_Init(void)
{
    DC_MOTOR_Init(DC_MOTOR);
    SERVO_Init(SERVO_MOTOR);
    HCSR04_Init(HCSR04_SENSOR1, &htim4);
    HCSR04_Init(HCSR04_SENSOR2, &htim4);
    HCSR04_Init(HCSR04_SENSOR3, &htim4);
    HCSR04_Init(HCSR04_SENSOR4, &htim2);
    HCSR04_Init(HCSR04_SENSOR5, &htim4);
    HCSR04_Init(HCSR04_SENSOR6, &htim2);
    Buzzer_Init();
    LED_Init();
    UART_SendString("Welcome To ADAS!!\r\n");
}

void HAL_TIM_IC_CaptureCallback(TIM_HandleTypeDef *htim)
{
    HCSR04_TMR_IC_ISR(htim);
}

void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim)
{
    HCSR04_TMR_OVF_ISR(htim);
}

/* Counts main-loop iterations (not milliseconds), see docs/known-issues.md */
static void trigger_sensors(void)
{
    if (++trigger_ticks < TRIGGER_PERIOD_ITERATIONS)
    {
        return;
    }
    for (uint8_t sensor = HCSR04_SENSOR1; sensor <= HCSR04_SENSOR6; sensor++)
    {
        HCSR04_Trigger(sensor);
    }
    trigger_ticks = 0;
}

static void receive_command(void)
{
    uint8_t received = 0;

    if (HAL_UART_Receive(&huart1, &received, sizeof(received), 10) != HAL_OK)
    {
        return;
    }
    if (received != '\0' && strchr("FBGHRLOPDS", received) != NULL)
    {
        current_state = received;
        send_flag = 1;
    }
    HAL_UART_Transmit(&huart1, &received, sizeof(received), 10); /* echo */
}

static void run_current_mode(void)
{
    switch (current_state)
    {
        case CMD_FORWARD:
            ManualDrive_Forward();
            break;
        case CMD_BACKWARD:
            ManualDrive_Backward();
            break;
        case CMD_BACKWARD_RIGHT:
            move_backward_right();
            UART_SendString("Moving backward in right direction\r\n");
            break;
        case CMD_BACKWARD_LEFT:
            move_backward_left();
            UART_SendString("Moving backward in left direction\r\n");
            break;
        case CMD_RIGHT:
            ManualDrive_Right();
            break;
        case CMD_LEFT:
            ManualDrive_Left();
            break;
        case CMD_STOP:
            UART_SendString("Stopped\r\n");
            stop();
            Alarm_Subsystem(ALARM_OFF);
            break;
        case CMD_OBSTACLE_AVOIDANCE:
        {
            const float right = HCSR04_Read(HCSR04_SENSOR1);
            const float left = HCSR04_Read(HCSR04_SENSOR3);
            const float front = HCSR04_Read(HCSR04_SENSOR2);
            Obstacle_Avoidance(front, right, left);
            HAL_Delay(50);
            break;
        }
        case CMD_BLIND_SPOT:
        {
            const float right = HCSR04_Read(HCSR04_SENSOR4);
            const float left = HCSR04_Read(HCSR04_SENSOR5);
            BlindSpot_Detection(right, left);
            HAL_Delay(50);
            break;
        }
        case CMD_AUTO_PARKING:
            My_Auto_Parking_FSM();
            HAL_Delay(50);
            break;
        default:
            break;
    }
}

void App_Run(void)
{
    trigger_sensors();
    receive_command();

    if (send_flag)
    {
        run_current_mode();
        HAL_Delay(100); /* avoid flooding the UART */
    }
}
