# Known issues

Found by reading the code. None of these has been changed, because each needs testing on the car.

## High priority

1. **Stale distance readings.** Sensors are triggered every 10 main-loop iterations, not every
   10 ms. While a mode is active that is roughly 1.5 s or more. Fix: trigger from a timer.
2. **Blocking parking maneuvers.** `HAL_Delay` stops the loop for seconds, so no new triggers
   are sent and the reading taken after a maneuver is from before or during it.
3. **No link-loss failsafe.** The car keeps its last command if Wi-Fi or the laptop drops.
4. **Command mismatch** between laptop and STM32, see [protocol.md](protocol.md).

## Medium

5. Sensors 1 and 3 were originally commented as left and right, but the code reads sensor 1 as
   right and sensor 3 as left. Check against the physical mounting.
6. The motor and servo share TIM3. Servo setup runs last and sets it to 50 Hz, so the motor is
   effectively on/off and `DC_MOTOR_PWM_RES` / `DC_MOTOR_F_PWM` have no effect.
7. `DC_MOTOR_Init` and `SERVO_Init` use uninitialised local timer handles (`= {0}` fixes it).
8. All six sensors are triggered together, which allows crosstalk.
9. A sensor reads 0 cm before its first echo, which counts as an obstacle.
10. A reading of exactly 20 cm matches no branch in the manual driving modes.
11. Auto parking runs once per power cycle (the state never returns to `IDLE`).

## Laptop side

12. Depth mode sends commands only when a car, red light or stop sign is visible. After a stop,
    if the object disappears, press a key in the video window to resume.
13. The depth threshold and the focal length depend on the camera and need calibration.
