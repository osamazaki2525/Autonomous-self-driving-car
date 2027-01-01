/**
 * @file  assist.h
 * @brief Driver-assistance features: obstacle avoidance and blind spot warning.
 */
#ifndef ASSIST_H_
#define ASSIST_H_

void Obstacle_Avoidance(float Front_Distance, float Right_Distance, float Left_Distance);
void BlindSpot_Detection(float BlindSpot_Right, float BlindSpot_Left);

#endif /* ASSIST_H_ */
