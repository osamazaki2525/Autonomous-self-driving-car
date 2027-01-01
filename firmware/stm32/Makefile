# Build:  make            Flash (ST-Link): make flash
TARGET  := adas_firmware
BUILD   := build
PREFIX  := arm-none-eabi-
CC      := $(PREFIX)gcc
OBJCOPY := $(PREFIX)objcopy
SIZE    := $(PREFIX)size

SRCS := $(wildcard Core/Src/*.c App/Src/*.c ECUAL/Src/*.c Drivers/STM32F1xx_HAL_Driver/Src/*.c)
ASM  := Core/Startup/startup_stm32f103c8tx.s

INCLUDES := -ICore/Inc -IApp/Inc -IECUAL/Inc \
            -IDrivers/STM32F1xx_HAL_Driver/Inc -IDrivers/STM32F1xx_HAL_Driver/Inc/Legacy \
            -IDrivers/CMSIS/Device/ST/STM32F1xx/Include -IDrivers/CMSIS/Include

MCU     := -mcpu=cortex-m3 -mthumb
CFLAGS  := $(MCU) -DUSE_HAL_DRIVER -DSTM32F103xB $(INCLUDES) -Os -g -Wall \
           -ffunction-sections -fdata-sections -MMD -MP
# _printf_float: UART_SendFloat() needs float support in newlib-nano
LDFLAGS := $(MCU) -TSTM32F103C8TX_FLASH.ld --specs=nano.specs --specs=nosys.specs \
           -u _printf_float -Wl,--gc-sections -Wl,-Map=$(BUILD)/$(TARGET).map

OBJS := $(SRCS:%.c=$(BUILD)/%.o) $(ASM:%.s=$(BUILD)/%.o)

all: $(BUILD)/$(TARGET).bin

$(BUILD)/%.o: %.c
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -c $< -o $@

$(BUILD)/%.o: %.s
	@mkdir -p $(dir $@)
	$(CC) $(MCU) -c $< -o $@

$(BUILD)/$(TARGET).elf: $(OBJS)
	$(CC) $(OBJS) $(LDFLAGS) -o $@
	$(SIZE) $@

$(BUILD)/$(TARGET).bin: $(BUILD)/$(TARGET).elf
	$(OBJCOPY) -O binary $< $@

flash: $(BUILD)/$(TARGET).bin
	st-flash write $< 0x08000000

clean:
	rm -rf $(BUILD)

-include $(OBJS:.o=.d)

.PHONY: all flash clean
