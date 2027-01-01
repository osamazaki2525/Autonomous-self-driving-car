/**
 * @file  comm.c
 * @brief Text output over USART1.
 */
#include "comm.h"
#include "main.h"

extern UART_HandleTypeDef huart1;

void UART_SendString(char *string)
{
    uint16_t length = 0;
    while (string[length] != '\0')
    {
        length++;
    }

    HAL_UART_Transmit(&huart1, (uint8_t *)string, length, HAL_MAX_DELAY);
}

void UART_SendFloat(float num)
{
    char buffer[20];              // Buffer to hold the string representation of the float
    sprintf(buffer, "%.2f", num); // Convert float to string with 2 decimal places
    UART_SendString(buffer);      // Send the string via UART
}
