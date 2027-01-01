/**
 * @file  drive.h
 * @brief High-level motion primitives (DC motor + steering servo).
 */
#ifndef DRIVE_H_
#define DRIVE_H_

void move_forward(void);
void move_backward(void);
void move_backward_right(void);
void move_backward_left(void);
void move_right(void);
void move_left(void);
void stop(void);

#endif /* DRIVE_H_ */
