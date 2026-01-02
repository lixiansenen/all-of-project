from PyQt5.QtWidgets import QApplication,QMainWindow
import pyqtgraph as pg
import sys
from LCOM import Ui_MainWindow
import serial.tools.list_ports
import serial
import time
import datetime
from PyQt5.QtWidgets import QMessageBox
from PyQt5.QtCore import QTimer,Qt,QDateTime
import numpy as np

class MyWindow(QMainWindow,Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        # 设置禁止拉伸窗口大小
        self.setFixedSize(self.width(), self.height())
        self.port_check()
        self.setconnect()
        self.state_begin()
        #self.state_check()
        #串口初始化
        self.ser1 = serial.Serial()
        self.ser2 = serial.Serial()
        self.textEdit_display1.setReadOnly(True)
        self.textEdit_display2.setReadOnly(True)
        self.textEdit_display1.setText("")
        self.textEdit_display2.setText("")
        # 发送数据和接收数据数目置零
        self.data_num_sended_1 = 0
        self.data_num_sended_2 = 0
        #self.Lineedit2.setText(str(self.data_num_sended))
        self.data_num_received_1 = 0
        self.data_num_received_2 = 0
        #self.Lineedit3.setText(str(self.data_num_received))
        self.send_timer1 = QTimer()
        self.send_timer2 = QTimer()
        #绘图显示与日志储存缓存
        self.save_plotdata1 = {}
        self.save_plotdatalist1=[0]
        self.plot_displaynum1 = 0
        self.save_plotdata2 = {}
        self.save_plotdatalist2=[0]
        self.plot_displaynum2 = 0
        #self.x_range = np.arange(128)
        self.X_Minset1 = 0
        self.X_Minset2 = 0

    def setconnect(self):#槽绑定函数
        #self.comboBox_select1.clicked.connect()
        #self.pushButton.clicked.connect()
        self.pushbotton_power_1.clicked.connect(self.state_check_1)
        self.pushbotton_power_2.clicked.connect(self.state_check_2)
        self.comboBox_select1.currentIndexChanged.connect(self.modle_choose_1)
        self.comboBox_select2.currentIndexChanged.connect(self.modle_choose_2)
        self.pushButton_del1.clicked.connect(self.data_clear_1)
        self.pushButton_del2.clicked.connect(self.data_clear_2)
        self.pushButton_senddata2.clicked.connect(self.send_data2)
        self.pushButton_senddata_1.clicked.connect(self.send_data1)
        self.checkBox_sendtimeset1.stateChanged.connect(self.timer_send_data1)
        self.checkBox_sendtimeset2.stateChanged.connect(self.timer_send_data2)
        #self.pushbotton_power_1.toggle.connect(self.state_check)


    def modle_choose_1(self):#显示模式选择
        Index = self.comboBox_select1.currentIndex()
        self.stackedWidget_1.setCurrentIndex(Index)

    def modle_choose_2(self):#显示模式选择
        Index = self.comboBox_select2.currentIndex()
        self.stackedWidget_2.setCurrentIndex(Index)

    def state_begin(self):#状态初始化
        self.textEdit_state1.clear()
        self.textEdit_state2.clear()

    def state_check_2(self):#开关2状态判断
        #self.pushbotton_power_2.toggle() # 切换按钮的选中状态
        if self.pushbotton_power_2.isChecked():
            self.pushbotton_power_2.setStyleSheet("")
        else:
            click_count = self.pushbotton_power_2.property("clickCount")
            self.textEdit_state2.setText(str(click_count))
            if(click_count %2 == 1):
                self.pushbotton_power_2.setStyleSheet("QPushButton{background-color:rgb(255, 255, 255); border:none; height:35px; border-radius:15px;}QPushButton::hover{background-color:rgb(255, 0, 0);}")
                self.pushbotton_power_2.setText("串口关闭")
                self.comboBox_select2.setEnabled(True)
                self.comboBox_baudrate2.setEnabled(True)
                self.comboBox_COM_2.setEnabled(True)
                self.port_close_2()
                self.pushbotton_power_2.setProperty("clickCount", 0)
            else:
                self.pushbotton_power_2.setStyleSheet("QPushButton{background-color:rgb(255,0,0);border:none;height:35px;border-radius:15px;}")
                self.pushbotton_power_2.setText("串口开启")
                self.comboBox_select2.setEnabled(False)
                self.comboBox_baudrate2.setEnabled(False)
                self.comboBox_COM_2.setEnabled(False)
                self.port_open_2()
                # 增加计数器值
                #click_count += 1
                # 设置按钮的计数器属性值
                self.pushbotton_power_2.setProperty("clickCount", 1)


    def state_check_1(self):
        if self.pushbotton_power_1.isChecked():
            
            self.pushbotton_power_1.setStyleSheet("")
        else:
            click_count = self.pushbotton_power_1.property("clickCount")
            self.textEdit_state1.setText(str(click_count))
            if(click_count %2 == 1):
                self.pushbotton_power_1.setStyleSheet("QPushButton{background-color:rgb(255, 255, 255); border:none; height:35px; border-radius:15px;}QPushButton::hover{background-color:rgb(255, 0, 0);}")
                self.pushbotton_power_1.setText("串口关闭")
                self.comboBox_select1.setEnabled(True)
                self.comboBox_baudrate1.setEnabled(True)
                self.comboBox_COM_1.setEnabled(True)
                self.port_close_1()
                self.pushbotton_power_1.setProperty("clickCount", 0)
            else:
                self.pushbotton_power_1.setStyleSheet("QPushButton{background-color:rgb(255,0,0);border:none;height:35px;border-radius:15px;}")
                self.pushbotton_power_1.setText("串口开启")
                self.comboBox_select1.setEnabled(False)
                self.comboBox_baudrate1.setEnabled(False)
                self.comboBox_COM_1.setEnabled(False)
                self.port_open_1()
                # 增加计数器值
                #click_count += 1
                # 设置按钮的计数器属性值
                self.pushbotton_power_1.setProperty("clickCount", 1)
            

    def port_check(self):#串口检测程序，扫描PC所有串口并储存在字典中
        self.Com_Dict = {}
        port_list = list(serial.tools.list_ports.comports())
        
        self.comboBox_COM_1.clear()
        self.comboBox_COM_2.clear()
        for port in port_list:
            self.Com_Dict["%s" % port[0]] = "%s" % port[1]
            self.comboBox_COM_1.addItem(port[0])
            self.comboBox_COM_2.addItem(port[0])
        # 无串口判断
        if len(self.Com_Dict) == 0:
            self.comboBox_COM_1.addItem("未检测到串口")
            self.comboBox_COM_2.addItem("未检测到串口")

    def port_open_1(self):#plot1的串口选择以及打开
        self.ser1.port = self.comboBox_COM_1.currentText()#选择comboBox1选择的串口
        self.ser1.baudrate = self.comboBox_baudrate1.currentText()#选则波特率
        #数据位设置
        flag_data = int(self.comboBox_dataget.currentText())
        if flag_data == 5:
            self.ser1.bytesize = serial.FIVEBITS
        elif flag_data == 6:
            self.ser1.bytesize = serial.SIXBITS
        elif flag_data == 7:
            self.ser1.bytesize = serial.SEVENBITS
        else:
            self.ser1.bytesize = serial.EIGHTBITS
        #校验位设置
        flag_data = self.comboBox_parityget.currentText()
        if flag_data == "None":
            self.ser1.parity = serial.PARITY_NONE
        if flag_data == "Odd":
            self.ser1.parity = serial.PARITY_ODD
        if flag_data == "Even":
            self.ser1.parity = serial.PARITY_EVEN
        #停止位设置
        flag_data = int(self.comboBox_stopget.currentText())
        if flag_data == 1:
            self.ser1.stopbits = serial.STOPBITS_ONE
        if flag_data == 2:
            self.ser1.stopbits = serial.STOPBITS_TWO

        try:
            time.sleep(0.1)
            self.ser1.open()
        except:
            QMessageBox.critical(self, "串口异常", "此串口不能被打开！")
            #self.port_close_1()
            return None
        
        if self.ser1.is_open:
            self.textEdit_state1.setText("串口开启成功")

        if self.comboBox_select1.currentIndex() ==0:
            #设置定时器接收数据运行周期
            # 定时器接收数据
            self.timer1 = QTimer()
            self.timer1.timeout.connect(self.get_suasage_1)
            # 打开串口接收定时器，周期为1ms
            self.timer1.start(1)
        elif self.comboBox_select1.currentIndex() == 1 :
            self.plot_init1()
            #设置定时器接收数据运行周期
            # 定时器接收数据
            self.timer1 = QTimer()
            self.timer1.timeout.connect(self.plot_dsiplay1)
            # 打开串口接收定时器，周期为1ms
            self.timer1.start(1)

    def port_close_1(self):
        try:
            try:
                self.timer1.stop()
            except:pass
            #self.timer_send1.stop()
            self.ser1.close()
        except:
            QMessageBox.critical(self, '串口异常', '关闭串口失败，请重启程序！或联系开发者处理')
            return None
        

    def port_open_2(self):#plot2的串口选择以及打开
        self.ser2.port = self.comboBox_COM_2.currentText()#选择comboBox2选择的串口
        self.ser2.baudrate = self.comboBox_baudrate2.currentText()#选则波特率
        #数据位设置
        flag_data = int(self.comboBox_dataget.currentText())
        if flag_data == 5:
            self.ser2.bytesize = serial.FIVEBITS
        elif flag_data == 6:
            self.ser2.bytesize = serial.SIXBITS
        elif flag_data == 7:
            self.ser2.bytesize = serial.SEVENBITS
        else:
            self.ser2.bytesize = serial.EIGHTBITS
        #校验位设置
        flag_data = self.comboBox_parityget.currentText()
        if flag_data == "None":
            self.ser2.parity = serial.PARITY_NONE
        if flag_data == "Odd":
            self.ser2.parity = serial.PARITY_ODD
        if flag_data == "Even":
            self.ser2.parity = serial.PARITY_EVEN
        #停止位设置
        flag_data = int(self.comboBox_stopget.currentText())
        if flag_data == 1:
            self.ser2.stopbits = serial.STOPBITS_ONE
        if flag_data == 2:
            self.ser2.stopbits = serial.STOPBITS_TWO

        try:
            time.sleep(0.1)
            self.ser2.open()
        except:
            QMessageBox.critical(self, "串口异常", "此串口不能被打开！")
            return None
        
        if self.ser2.is_open:
            self.textEdit_state2.setText("串口开启成功")

        if  self.comboBox_select2.currentIndex() ==0:
            #设置定时器接收数据运行周期
            # 定时器接收数据
            self.timer2 = QTimer()
            self.timer2.timeout.connect(self.get_suasage_2)
            # 打开串口接收定时器，周期为1ms
            self.timer2.start(1)
        elif self.comboBox_select2.currentIndex() == 1:
            self.plot_init2()
            self.timer2 = QTimer()
            self.timer2.timeout.connect(self.plot_dsiplay2)
            self.timer2.start(1)

    def port_close_2(self):
        try:
            try:
                self.timer2.stop()
            except:pass
            #self.timer_send2.stop()
            self.ser2.close()
        except:
            QMessageBox.critical(self, '串口异常', '关闭串口失败，请重启程序！')
            #self.ser2.close()
            return None

    def get_suasage_2(self):#数据接收函数
        try:
            num = self.ser2.inWaiting()
            if num > 0:
                #time.sleep(0.1)
                num = self.ser2.inWaiting()#延时第二次读取数据避免数据不完整

        except:
            QMessageBox.critical(self,"串口异常","串口接收数据异常请重试，或检查设备连接")
            self.ser2.close()
            self.pushbotton_power_2.setProperty("clickCount", 0)
            self.pushbotton_power_2.setStyleSheet("QPushButton{background-color:rgb(255, 255, 255); border:none; height:35px; border-radius:15px;}QPushButton::hover{background-color:rgb(255, 0, 0);}")
            return None
        
        if num > 0 :
            data = self.ser2.read(num)
            num = len(data)

            #时间显示
            #if self.Checkbox5.isChecked():
            self.textEdit_state2.insertPlainText((time.strftime("%Y-%m-%d %H:%M:%S", 
            time.localtime())) + " ")
                
        # HEX显示数据
            if self.checkBox_16S.checkState():
                out_s = ''
                for i in range(0, len(data)):
                    out_s = out_s + '{:02X}'.format(data[i]) + ' '
                    
                self.textEdit_display2.insertPlainText(out_s)
            # ASCII显示数据
            else:
                #self.textEdit_state2.setText(data.decode('utf-8'))
                self.textEdit_display2.insertPlainText(data.decode('utf-8'))
 
            # 接收换行              
            #if self.Checkbox6.isChecked():
                #self.textEdit_display1.insertPlainText('\r\n')
                    
            #获取到text光标
            textCursor = self.textEdit_display2.textCursor()
            # 滚动到底部
            textCursor.movePosition(textCursor.End)
            # 设置光标到text中去
            self.textEdit_display2.setTextCursor(textCursor)
 
            # 统计接收字符的数量
            #self.data_num_received += num
            #self.Lineedit3.setText(str(self.data_num_received))
        #else:
            #pass
    def get_suasage_1(self):#数据接收函数
        try:
            num = self.ser1.inWaiting()
            if num > 0:
                #time.sleep(0.1)
                num = self.ser1.inWaiting()#延时第二次读取数据避免数据不完整

        except:
            QMessageBox.critical(self,"串口异常","串口接收数据异常请重试，或检查设备连接")
            self.ser1.close()
            self.pushbotton_power_1.setProperty("clickCount", 0)
            self.pushbotton_power_1.setStyleSheet("QPushButton{background-color:rgb(255, 255, 255); border:none; height:35px; border-radius:15px;}QPushButton::hover{background-color:rgb(255, 0, 0);}")
            return None
        
        if num > 0 :
            data = self.ser1.read(num)
            num = len(data)

            #时间显示
            #if self.Checkbox5.isChecked():
            self.textEdit_state1.insertPlainText((time.strftime("%Y-%m-%d %H:%M:%S", 
            time.localtime())) + " ")
                
        # HEX显示数据
            if self.checkBox_16S.checkState():
                out_s = ''
                for i in range(0, len(data)):
                    out_s = out_s + '{:02X}'.format(data[i]) + ' '
                    
                self.textEdit_display1.insertPlainText(out_s)
            # ASCII显示数据
            else:
                #self.textEdit_state2.setText(data.decode('utf-8'))
                self.textEdit_display1.insertPlainText(data.decode('utf-8'))
 
            # 接收换行              
            #if self.Checkbox6.isChecked():
                #self.textEdit_display1.insertPlainText('\r\n')
                    
            #获取到text光标
            textCursor = self.textEdit_display1.textCursor()
            # 滚动到底部
            textCursor.movePosition(textCursor.End)
            # 设置光标到text中去
            self.textEdit_display1.setTextCursor(textCursor)
 
            # 统计接收字符的数量
            #self.data_num_received += num
            #self.Lineedit3.setText(str(self.data_num_received))
        #else:
            #pass

    def send_data1(self):
        if self.ser1.is_open:
            input_data = self.textEdit_getsenddata1.toPlainText()

            #判断input_data是否为空
            if input_data != "":
                #时间显示
                self.textEdit_state1.insertPlainText((time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())) + " ")
                #发送模式选择
                #HEX模式发送
                if self.checkBox_HEX.isChecked():
                    input_data = input_data.strip()
                    send_list = []

                    while input_data != "":
                        try :
                            num = int(input_data[0:2], 16)
                        except ValueError:
                            QMessageBox.critical(self, '串口发送异常', '请输入规范十六进制数据，以空格分开！')
                            return None
                        input_data = input_data[2:].strip()
                        send_list.append(num)

                    input_data = bytes(send_list)
                #ASCII发送
                else:
                    input_data = (input_data).encode('utf-8')

                # HEX接收显示
                if self.checkBox_HEX.isChecked():  
                    out_s = ''
                    for i in range(0, len(input_data)):
                        out_s = out_s + '{:02X}'.format(input_data[i]) + ' '
                        
                    self.textEdit_displaysend1.insertPlainText(out_s)
                #ASCII接收显示
                else:  
                    self.textEdit_displaysend1.insertPlainText(input_data.decode('utf-8'))
                # 接收换行              
                #if self.Checkbox6.isChecked():

                #self.Text1.insertPlainText('\r\n')

                # 获取到Text光标
                textCursor = self.textEdit_displaysend1.textCursor()
                # 滚动到底部
                textCursor.movePosition(textCursor.End)
                # 设置光标到Text中去
                self.textEdit_displaysend1.setTextCursor(textCursor)

                # 统计发送字符数量
                num = self.ser1.write(input_data)
                self.data_num_sended_1 += num
                self.lineEdit_status_display.setText(str(self.data_num_sended_1))
            else:
                pass
    def timer_send_data1(self):
        if self.checkBox_sendtimeset1.isChecked():
            try:
                delay_time = int(self.lineEdit_getms1.text())
                self.send_timer1.timeout.connect(self.send_data1)
                self.send_timer1.start(delay_time)
            except:
                QMessageBox.critical(self, '串口发送异常', '请检查输入的时间是否正确')
                self.checkBox_sendtimeset1.setChecked(False)
            
        else:
            try:
                self.send_timer1.stop()
            except:
                QMessageBox.critical(self,"时钟异常请重启程序")
    
    def timer_send_data2(self):
        if self.checkBox_sendtimeset2.isChecked():
            try:
                delay_time = int(self.lineEdit_getms2.text())
                self.send_timer2.timeout.connect(self.send_data2)
                self.send_timer2.start(delay_time)
            except:
                QMessageBox.critical(self, '串口发送异常', '请检查输入的时间是否正确')
                self.checkBox_sendtimeset2.setChecked(False)
            
        else:
            try:
                self.send_timer2.stop()
            except:
                QMessageBox.critical(self,"时钟异常请重启程序")

    def send_data2(self):
        if self.ser2.is_open:
            input_data = self.textEdit_getsenddata2.toPlainText()

            #判断input_data是否为空
            if input_data != "":
                #时间显示
                self.textEdit_state2.insertPlainText((time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())) + " ")
                #发送模式选择
                #HEX模式发送
                if self.checkBox_HEX.isChecked():
                    input_data = input_data.strip()
                    send_list = []

                    while input_data != "":
                        try :
                            num = int(input_data[0:2], 16)
                        except ValueError:
                            QMessageBox.critical(self, '串口发送异常', '请输入规范十六进制数据，以空格分开！')
                            return None
                        input_data = input_data[2:].strip()
                        send_list.append(num)

                    input_data = bytes(send_list)
                #ASCII发送
                else:
                    input_data = (input_data).encode('utf-8')

                # HEX接收显示
                if self.checkBox_HEX.isChecked():  
                    out_s = ''
                    for i in range(0, len(input_data)):
                        out_s = out_s + '{:02X}'.format(input_data[i]) + ' '
                        
                    self.textEdit_displaysend2.insertPlainText(out_s)
                #ASCII接收显示
                else:  
                    self.textEdit_displaysend2.insertPlainText(input_data.decode('utf-8'))
                # 接收换行              
                #if self.Checkbox6.isChecked():

                #self.Text2.insertPlainText('\r\n')

                # 获取到Text光标
                textCursor = self.textEdit_displaysend2.textCursor()
                # 滚动到底部
                textCursor.movePosition(textCursor.End)
                # 设置光标到Text中去
                self.textEdit_displaysend2.setTextCursor(textCursor)

                # 统计发送字符数量
                num = self.ser2.write(input_data)
                self.data_num_sended_2 += num
                self.lineEdit_status_display.setText(str(self.data_num_sended_2))
            else:
                pass
        
    def plot_dsiplay1(self):
        try:
            num = self.ser1.inWaiting()
            if num > 0:
                #time.sleep(0.1)
                num = self.ser1.inWaiting()#延时第二次读取数据避免数据不完整

        except:
            QMessageBox.critical(self,"串口异常","串口接收数据异常请重试，或检查设备连接")
            self.port_close_1()
            self.pushbotton_power_1.setProperty("clickCount", 0)
            self.pushbotton_power_1.setStyleSheet("QPushButton{background-color:rgb(255, 255, 255); border:none; height:35px; border-radius:15px;}QPushButton::hover{background-color:rgb(255, 0, 0);}")
            return None
        
        if num > 0 :
            data = self.ser1.readline().strip()
            #num = len(data)
            num = self.ser1.inWaiting()

            #timestamp = QDateTime.currentMSecsSinceEpoch()  # 获取当前时间戳
            #dt = QDateTime.fromMSecsSinceEpoch(timestamp)
            #dt_str = str(dt)
            #save_time = dt_str[11:]

            #self.plot_displaynum1 =
             
            #self.save_plotdata1[save_time] = data
            if data != '':
                self.save_plotdatalist1.append(float(data))
            else :
                data = 0
                self.save_plotdatalist1.append(float(data))

            if len(self.save_plotdatalist1) >= 1000 :
                
                y_data = np.array(self.save_plotdatalist1[self.plot_displaynum1 : self.plot_displaynum1 + 1000])
                self.x_range = np.arange(self.plot_displaynum1,self.plot_displaynum1 + len(y_data)+1)
                self.dym_plot_view1.setLimits(xMin=self.plot_displaynum1, xMax=1024+self.plot_displaynum1, yMin=-20, yMax=20)
                self.dym_plot_view1.plot(self.x_range[:-1], y_data, pen='b', name='动态波形', clear=True)  # pen画笔颜色为蓝色

                self.plot_displaynum1 +=1
            else:
            #try:
                
                self.x_range = np.arange(int(len(self.save_plotdatalist1)))
                y_data = np.array(self.save_plotdatalist1)
                #self.graphicsView_plotdisplay1.setData(y=self.save_plotdatalist1,x=self.plot_displaynum1)
                self.dym_plot_view1.plot(self.x_range, y_data, pen='b', name='动态波形', clear=True)  # pen画笔颜色为蓝色
            #except:
                #QMessageBox.critical(self,"串口异常","图形显示异常，请检查串口数据格式")

    def plot_dsiplay2(self):
        try:
            num = self.ser2.inWaiting()
            if num > 0:
                #time.sleep(0.1)
                num = self.ser2.inWaiting()#延时第二次读取数据避免数据不完整

        except:
            QMessageBox.critical(self,"串口异常","串口接收数据异常请重试，或检查设备连接")
            self.port_close_2()
            self.pushbotton_power_2.setProperty("clickCount", 0)
            self.pushbotton_power_2.setStyleSheet("QPushButton{background-color:rgb(255, 255, 255); border:none; height:35px; border-radius:15px;}QPushButton::hover{background-color:rgb(255, 0, 0);}")
            return None
        
        if num > 0 :
            data = self.ser2.readline().strip()
            #num = len(data)
            num = self.ser2.inWaiting()

            #timestamp = QDateTime.currentMSecsSinceEpoch()  # 获取当前时间戳
            #dt = QDateTime.fromMSecsSinceEpoch(timestamp)
            #dt_str = str(dt)
            #save_time = dt_str[11:]

            #self.plot_displaynum2 =
             
            #self.save_plotdata2[save_time] = data
            if data != '':
                self.save_plotdatalist2.append(float(data))
            else :
                data = 0
                self.save_plotdatalist2.append(float(data))

            if len(self.save_plotdatalist2) >= 1000 :
                
                y_data = np.array(self.save_plotdatalist2[self.plot_displaynum1 : self.plot_displaynum2 + 1000])
                self.x_range = np.arange(self.plot_displaynum2,self.plot_displaynum2 + len(y_data)+1)
                self.dym_plot_view2.setLimits(xMin=self.plot_displaynum2, xMax=1024+self.plot_displaynum2, yMin=-20, yMax=20)
                self.dym_plot_view2.plot(self.x_range[:-1], y_data, pen='b', name='动态波形', clear=True)  # pen画笔颜色为蓝色

                self.plot_displaynum2 +=1
            else:
            #try:
                
                self.x_range = np.arange(int(len(self.save_plotdatalist2)))
                y_data = np.array(self.save_plotdatalist1)
                #self.graphicsView_plotdisplay2.setData(y=self.save_plotdatalist2,x=self.plot_displaynum1)
                self.dym_plot_view2.plot(self.x_range, y_data, pen='b', name='动态波形', clear=True)  # pen画笔颜色为蓝色
            #except:
                #QMessageBox.critical(self,"串口异常","图形显示异常，请检查串口数据格式")

            
        
    def plot_init1(self):
        pg.setConfigOptions(antialias=True, background='w')  # pyqtgraph全局变量设置函数，antialias=True开启曲线抗锯齿
        win1 = pg.GraphicsLayoutWidget()  # 创建pg layout，可实现数据界面布局自动管理
        # pg绘图窗口可以作为一个widget添加到GUI中的graph_layout，当然也可以添加到Qt其他所有的容器中
        self.plot_view1.addWidget(win1)
        self.dym_plot_view1 = win1.addPlot(title="动态波形")  # 添加第一个绘图窗口
        self.dym_plot_view1.setLabel('left', text='强度', color='#000000')  # y轴设置函数
        self.dym_plot_view1.showGrid(x=True, y=True)  # 栅格设置函数
        self.dym_plot_view1.setLogMode(x=False, y=False)  # False代表线性坐标轴，True代表对数坐标轴
        self.dym_plot_view1.setLabel('bottom', text='时间', units='s')  # x轴设置函数
        # p1.addLegend()  # 可选择是否添加legend
        # self.dym_plot_view.setYRange(0, 20)
        self.dym_plot_view1.setLimits(xMin=0, xMax=1024, yMin=-20, yMax=20)
        # ax = self.dym_plot_view.getAxis('bottom')  # 设置x轴间隔
        # dx = [(value, str(value)) for value in range(128)]
        # ax.setTicks([dx, []])
        
    def plot_init2(self):
        pg.setConfigOptions(antialias=True, background='w')  # pyqtgraph全局变量设置函数，antialias=True开启曲线抗锯齿
        win2 = pg.GraphicsLayoutWidget()  # 创建pg layout，可实现数据界面布局自动管理
        # pg绘图窗口可以作为一个widget添加到GUI中的graph_layout，当然也可以添加到Qt其他所有的容器中
        self.plot_view2.addWidget(win2)
        self.dym_plot_view2 = win2.addPlot(title="动态波形")  # 添加第一个绘图窗口
        self.dym_plot_view2.setLabel('left', text='强度', color='#000000')  # y轴设置函数
        self.dym_plot_view2.showGrid(x=True, y=True)  # 栅格设置函数
        self.dym_plot_view2.setLogMode(x=False, y=False)  # False代表线性坐标轴，True代表对数坐标轴
        self.dym_plot_view2.setLabel('bottom', text='时间', units='s')  # x轴设置函数
        # p2.addLegend()  # 可选择是否添加legend
        # self.dym_plot_view.setYRange(0, 20)
        self.dym_plot_view2.setLimits(xMin=0, xMax=1024, yMin=-20, yMax=20)
        # ax = self.dym_plot_view.getAxis('bottom')  # 设置x轴间隔
        # dx = [(value, str(value)) for value in range(128)]
        # ax.setTicks([dx, []])


    def data_clear_1(self):#清除按钮设置
        self.textEdit_display1.clear()
        self.textEdit_getsenddata1.clear()
        self.textEdit_displaysend1.clear()

        #self.textEdit_display1.setText(str(self.data_num_sended))

    def data_clear_2(self):#清除按钮设置
        self.textEdit_display2.clear()
        self.textEdit_getsenddata2.clear()
        self.textEdit_displaysend2.clear()




if __name__ == "__main__":
    app = QApplication(sys.argv)
    myWindow = MyWindow()
    myWindow.show()
    sys.exit(app.exec_())