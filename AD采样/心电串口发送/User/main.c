#include "stm32f10x.h"
#include "stdio.h"
#include "Delay.h"

void USART_Config(void);
void ADC_Config(void);

void USART_Config(void) {
   USART_InitTypeDef USART_InitStruct;
   GPIO_InitTypeDef GPIO_InitStruct;

   // 使能USART1和GPIOA的时钟
   RCC_APB2PeriphClockCmd(RCC_APB2Periph_USART1 | RCC_APB2Periph_GPIOA, ENABLE);

   // 配置USART1的引脚
   GPIO_InitStruct.GPIO_Pin = GPIO_Pin_9;
   GPIO_InitStruct.GPIO_Mode = GPIO_Mode_AF_PP;
   GPIO_InitStruct.GPIO_Speed = GPIO_Speed_50MHz;
   GPIO_Init(GPIOA, &GPIO_InitStruct);

   GPIO_InitStruct.GPIO_Pin = GPIO_Pin_10;
   GPIO_InitStruct.GPIO_Mode = GPIO_Mode_IN_FLOATING;
   GPIO_Init(GPIOA, &GPIO_InitStruct);

   // 配置USART1
   USART_InitStruct.USART_BaudRate = 9600;
   USART_InitStruct.USART_WordLength = USART_WordLength_8b;
   USART_InitStruct.USART_StopBits = USART_StopBits_1;
   USART_InitStruct.USART_Parity = USART_Parity_No;
   USART_InitStruct.USART_HardwareFlowControl = USART_HardwareFlowControl_None;
   USART_InitStruct.USART_Mode = USART_Mode_Tx;
   USART_Init(USART1, &USART_InitStruct);

   // 使能USART1
   USART_Cmd(USART1, ENABLE);
}

void ADC_Config(void) {
   ADC_InitTypeDef ADC_InitStruct;
   GPIO_InitTypeDef GPIO_InitStruct;

   // 使能ADC1和GPIOA的时钟
   RCC_APB2PeriphClockCmd(RCC_APB2Periph_ADC1 | RCC_APB2Periph_GPIOA, ENABLE);

   // 配置GPIOA0为模拟输入模式
   GPIO_InitStruct.GPIO_Pin = GPIO_Pin_0;
   GPIO_InitStruct.GPIO_Mode = GPIO_Mode_AIN;
   GPIO_Init(GPIOA, &GPIO_InitStruct);

   // 配置ADC1
   ADC_InitStruct.ADC_Mode = ADC_Mode_Independent;
   ADC_InitStruct.ADC_ScanConvMode = DISABLE;
   ADC_InitStruct.ADC_ContinuousConvMode = DISABLE;
   ADC_InitStruct.ADC_ExternalTrigConv = ADC_ExternalTrigConv_None;
   ADC_InitStruct.ADC_DataAlign = ADC_DataAlign_Right;
   ADC_InitStruct.ADC_NbrOfChannel = 1;
   ADC_Init(ADC1, &ADC_InitStruct);

   // 使能ADC1
   ADC_Cmd(ADC1, ENABLE);

   // 配置ADC1的通道0
   ADC_RegularChannelConfig(ADC1, ADC_Channel_0, 1, ADC_SampleTime_239Cycles5);

   // 校准ADC1
   ADC_ResetCalibration(ADC1);
   while (ADC_GetResetCalibrationStatus(ADC1));
   ADC_StartCalibration(ADC1);
   while (ADC_GetCalibrationStatus(ADC1));
}

int main(void){
	USART_Config();
	ADC_Config();

   while (1) {
	   //读取PA0转换结果
	   ADC_RegularChannelConfig( ADC1, ADC_Channel_0, 1, ADC_SampleTime_239Cycles5);
	   ADC_SoftwareStartConvCmd(ADC1,ENABLE);
	   while(ADC_GetConversionValue (ADC1)==RESET);
	   uint16_t adcValue = ADC_GetConversionValue(ADC1);
	   
	   // 将ADC值转换为电压值
	   float voltage = (float)adcValue * 3.3 / 4096;
	   printf("%.2f\r\n",voltage);
	   Delay_ms(10);
   }
}
