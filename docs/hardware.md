# Hardware

STM32F103C8T6 ("Blue Pill", 8 MHz crystal, 72 MHz system clock), ESP32-CAM, 6 × HC-SR04,
L298N motor driver, DC drive motor, steering servo, 3 LEDs, buzzer.

> **Voltage warning:** HC-SR04 Echo outputs 5 V. Use a divider or level shifter. This is
> essential on **PA0** (Echo 4), which is not 5 V tolerant.

## Pin map

| Signal | Pin | Signal | Pin |
|---|---|---|---|
| L298 IN1 / IN2 | PA2 / PA3 | L298 ENA (TIM3 CH2) | PB5 |
| Steering servo (TIM3 CH1) | PB4 | Buzzer | PA7 |
| LED green / yellow / red | PA4 / PA5 / PA6 | USART1 TX / RX | PA9 / PA10 |

| Sensor | Role in the application | Trigger | Echo | Timer channel |
|---|---|---|---|---|
| 1 | right (see known issues) | PB15 | PB9 | TIM4 CH4 |
| 2 | front | PB13 | PB7 | TIM4 CH2 |
| 3 | left (see known issues) | PB14 | PB8 | TIM4 CH3 |
| 4 | right blind spot | PB11 | PA0 | TIM2 CH1 |
| 5 | left blind spot | PB1 | PB6 | TIM4 CH1 |
| 6 | rear | PB0 | PB10 | TIM2 CH3 |

Distance thresholds (`App/Inc/app_config.h`): 20 cm danger, 30 cm safe, 40 cm adaptive.
Steering: 10° left, 62° center, 115° right.
