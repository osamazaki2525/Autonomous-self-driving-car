# Changes from the original prototype

## Firmware
- Application code moved out of `main.c` into `App/`. A host-side comparison of the original and
  refactored logic with mocked hardware (500 randomized runs) produced identical action traces.
  One unused sensor read in the parking code was removed from both sides for that comparison.
- Added `util/util.h` (the original file was missing) with a cycle-counter microsecond delay.
- Ultrasonic trigger pulse set to 10 µs (was 2 in the source).
- Removed code that was never executed: `My_Auto_Parking`, the UART receive and EXTI callbacks,
  and the `shouldStop` flag.
- Added a Makefile.

## Laptop
- Notebooks and `tcp_communication.py` became the `selfdrive` package.
- **Steering color fix:** training converted RGB to YUV but inference passed BGR frames to the
  same conversion, swapping color channels. Both now use one BGR preprocessing function.
- Commands are sent directly from the frame loop; old predictions no longer queue up.
- Depth mode decides once per frame using the nearest object (previously one command per object).
- Manual resume uses video-window keys instead of the `keyboard` library; the test console is
  line based.
- Augmentation rewritten with OpenCV (`imgaug` is unmaintained). Training now saves the model.
