import serial
import struct
import binascii

def openport():
    global ser,file
    # 定义串口参数
    port = 'COM4'  # 串口号，根据实际情况修改
    baudrate = 9600  # 波特率，根据实际情况修改
    bytesize=serial.SEVENBITS #数据位7
    parity=serial.PARITY_NONE #无校验位
    stopbits=serial.STOPBITS_TWO #停止位2
    #timeout=0.5 #超时间设置0.5s
    # 打开串口
    #ser = serial.Serial(port, baudrate, bytesize, parity, stopbits, timeout)
    ser = serial.Serial(port, baudrate, bytesize, parity, stopbits)
    if ser.isOpen():                        # 判断串口是否成功打开
        print("打开串口成功。")
    else:
        print("打开串口失败。")
    file = open('serial_data_test.txt', 'w')# 打开保存数据的文件

def getsuasage_1(data_list:list):
    #print("get sausage begin")
    global file, ser
    #check = 0
    data_listadd=''
    try:
        while True:
            file = open('serial_data_test.txt', 'a')# 打开保存数据的文件
            #data = ser.readline(1)
            #data_get = binascii.hexlify(data).decode()
            data = ser.readline(1).decode('ascii').strip()
            data_listadd=data_listadd + data
            '''
            if(check<=2 ):
                data_get='0'
                check += 1
            '''
            if(data == '.'):
                data1 = ser.readline(1).decode('ascii').strip()
                data2 = ser.readline(1).decode('ascii').strip()
                data_listadd = data_listadd + data1 +data2
                #file.write(data_listadd + '\n')
                data_list.append(float(data_listadd))
                # 将数据写入文件
                file.write(data_listadd + '\n')
                data_listadd=''
                file.close()
            
                    
            #if data:
                # 在控制台打印数据
                #print(data_get)
            #if(len(data_list)==30):
                #data_list_send = data_list
                #data_list = data_list[1:]
                #return(data_list_send)
            if(len(data_list)==200):
                return(data_list)
            
    except KeyboardInterrupt:
        pass

def getsuasage_2():
    global file,ser
    data_listadd=''
    file = open('serial_data_test.txt', 'a')# 打开保存数据的文件
    try:
        while True:
            data = ser.readline(1).decode('ascii').strip()
            data_listadd=data_listadd + data
            if(data == '.'):
                data1 = ser.readline(1).decode('ascii').strip()
                data2 = ser.readline(1).decode('ascii').strip()
                data_listadd = data_listadd + data1 +data2
                # 将数据写入文件
                file.write(data_listadd + '\n')
                file.close()
                return(float(data_listadd))
            '''
            data = ser.read(1)
            data_get = binascii.hexlify(data).decode()
            #data_list.append(data_get)
            # 将数据写入文件
            file.write(data_get + '\n')
            '''
                
    except KeyboardInterrupt:
        pass

def closeport():
    ser.close()# 关闭文件和串口
    if ser.isOpen():                        # 判断串口是否关闭
        print("串口未关闭。")
    else:
        print("串口已关闭。")
        
def savesausage():
    global file
    file.close()
    print("save sausage")
'''
data_list=[]
file=0
openport()
data_test=getsuasage_1()
closeport()
savesausage()
'''
