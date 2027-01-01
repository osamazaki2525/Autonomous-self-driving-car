/**
 * @file  drive.c
 * @brief High-level motion primitives (DC motor + steering servo).
 */
#include "drive.h"
#include "app_config.h"
#include "main.h"

void move_forward(void)
{
    DC_MOTOR_Start(DC_MOTOR, DIR_CCW, 0XFFFF);
    SERVO_MoveTo(SERVO_MOTOR, STEER_CENTER_DEG);
}

void move_backward(void)
{
    DC_MOTOR_Start(DC_MOTOR, DIR_CW, 0XFFFF);
    SERVO_MoveTo(SERVO_MOTOR, STEER_CENTER_DEG);
}

void move_backward_right(void)
{
    DC_MOTOR_Start(DC_MOTOR, DIR_CW, 0XFFFF);
    SERVO_MoveTo(SERVO_MOTOR, STEER_RIGHT_DEG);
}

void move_backward_left(void)
{
    DC_MOTOR_Start(DC_MOTOR, DIR_CW, 0XFFFF);
    SERVO_MoveTo(SERVO_MOTOR, STEER_LEFT_DEG);
}

void move_right(void)
{
    DC_MOTOR_Start(DC_MOTOR, DIR_CCW, 0XFFFF);
    SERVO_MoveTo(SERVO_MOTOR, STEER_RIGHT_DEG);
}

void move_left(void)
{
    DC_MOTOR_Start(DC_MOTOR, DIR_CCW, 0XFFFF);
    SERVO_MoveTo(SERVO_MOTOR, STEER_LEFT_DEG);
}

void stop(void)
{
    DC_MOTOR_Start(DC_MOTOR, DIR_CW, 0);
    SERVO_MoveTo(SERVO_MOTOR, STEER_CENTER_DEG);
}
