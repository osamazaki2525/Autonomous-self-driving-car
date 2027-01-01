/**
 * @file  comm.h
 * @brief Text output over USART1.
 */
#ifndef COMM_H_
#define COMM_H_

void UART_SendString(char *string);
void UART_SendFloat(float num);

#endif /* COMM_H_ */
