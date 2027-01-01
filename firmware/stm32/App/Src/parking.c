/**
 * @file  parking.c
 * @brief Auto-parking state machine.
 */
#include "parking.h"
#include "app_config.h"
#include "comm.h"
#include "drive.h"
#include "main.h"

typedef enum
{
    IDLE,
    ALIGNING_LEFT,
    ALIGNING_RIGHT,
    BACKWARD_LEFT,
    BACKWARD_RIGHT,
    FINAL_FORWARD,
    PARKED
} ParkingState;

void My_Auto_Parking_FSM(void)
{
    static ParkingState state = IDLE;

    float Right_Distance = HCSR04_Read(HCSR04_SENSOR1);
    float Left_Distance = HCSR04_Read(HCSR04_SENSOR3);
    float Backward_Distance = HCSR04_Read(HCSR04_SENSOR6);
    float BlindSpot_Right = HCSR04_Read(HCSR04_SENSOR4);
    float BlindSpot_Left = HCSR04_Read(HCSR04_SENSOR5);

    switch (state)
    {
        case IDLE:
            if ((Left_Distance < THRESHOLD_DISTANCE) && (BlindSpot_Left > SAFE_DISTANCE))
            {
                UART_SendString("Left space detected. Aligning...\r\n");
                state = ALIGNING_LEFT;
            }
            else if ((Right_Distance < THRESHOLD_DISTANCE) && (BlindSpot_Right > SAFE_DISTANCE))
            {
                UART_SendString("Right space detected. Aligning...\r\n");
                state = ALIGNING_RIGHT;
            }
            break;

        case ALIGNING_LEFT:
            move_right();
            HAL_Delay(2000);
            stop();
            state = BACKWARD_LEFT;
            break;

        case ALIGNING_RIGHT:
            move_left();
            HAL_Delay(2000);
            stop();
            state = BACKWARD_RIGHT;
            break;

        case BACKWARD_LEFT:
            move_backward_left();
            HAL_Delay(3000);
            stop();
            Backward_Distance = HCSR04_Read(HCSR04_SENSOR6);

            if (Backward_Distance < SAFE_DISTANCE)
                state = BACKWARD_RIGHT;
            else
                state = FINAL_FORWARD;
            break;

        case BACKWARD_RIGHT:
            move_backward_right();
            HAL_Delay(3000);
            stop();
            Backward_Distance = HCSR04_Read(HCSR04_SENSOR6);

            if (Backward_Distance < THRESHOLD_DISTANCE)
                state = FINAL_FORWARD;
            else
                state = PARKED;
            break;

        case FINAL_FORWARD:
            move_forward();
            HAL_Delay(300);
            stop();
            state = PARKED;
            break;

        case PARKED:
            UART_SendString("Parking Completed Successfully\r\n");
            stop();
            // Reset to IDLE if you want to allow re-parking later
            // state = IDLE;
            break;
    }
}
