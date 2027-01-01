/**
 * @file  app_config.h
 * @brief Application-level constants: device indices, distances and commands.
 */
#ifndef APP_CONFIG_H_
#define APP_CONFIG_H_

/* Actuators */
#define DC_MOTOR               0
#define SERVO_MOTOR            0

/* Ultrasonic sensors (driver instance index) */
#define HCSR04_SENSOR1         0   /* read as "right" by the application, see docs/known-issues.md */
#define HCSR04_SENSOR2         1   /* front */
#define HCSR04_SENSOR3         2   /* read as "left" by the application, see docs/known-issues.md */
#define HCSR04_SENSOR4         3   /* right blind spot */
#define HCSR04_SENSOR5         4   /* left blind spot */
#define HCSR04_SENSOR6         5   /* rear */

/* Status LEDs */
#define GREEN_LED              0
#define YELLOW_LED             1
#define RED_LED                2

/* Distances in centimetres */
#define THRESHOLD_DISTANCE     20.0
#define SAFE_DISTANCE          30.0
#define ADAPTIVE_DISTANCE      40.0

/* Steering servo positions in degrees */
#define STEER_LEFT_DEG         10
#define STEER_CENTER_DEG       62
#define STEER_RIGHT_DEG        115

/* UART commands */
#define CMD_FORWARD            'F'
#define CMD_BACKWARD           'B'
#define CMD_BACKWARD_RIGHT     'G'
#define CMD_BACKWARD_LEFT      'H'
#define CMD_RIGHT              'R'
#define CMD_LEFT               'L'
#define CMD_STOP               'S'
#define CMD_OBSTACLE_AVOIDANCE 'O'
#define CMD_BLIND_SPOT         'D'
#define CMD_AUTO_PARKING       'P'

#endif /* APP_CONFIG_H_ */
