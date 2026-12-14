"""主窗口最小骨架；业务页面逐步接入。"""
from PySide6.QtWidgets import QLabel,QMainWindow

class MainWindow(QMainWindow):
    def __init__(self)->None:
        super().__init__()
        self.setWindowTitle("企业工资核算管理系统")
        self.resize(1100,720)
        self.setCentralWidget(QLabel("系统基础框架已启动。社保与公积金模块将在后续阶段接入。"))
