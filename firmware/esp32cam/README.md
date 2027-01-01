# ESP32-CAM firmware

The sketch used on the prototype is not in this repository yet. To work with the laptop
software it must:

1. Join the same Wi-Fi network as the laptop.
2. Connect to the laptop on port 12346 and stream JPEG frames.
3. Listen on port 12345 for newline-terminated commands.
4. Translate those commands for the car.

Formats are specified in [../../docs/protocol.md](../../docs/protocol.md).
Keep Wi-Fi credentials in an untracked header such as `secrets.h`, and add it to `.gitignore`.
