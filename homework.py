import wx
from mysql.connector import Error

import mysql.connector

class DatabaseApp(wx.Frame):
  def __init__(self):
    super().__init__(parent=None, title='學生選課系統', size=(800, 600))
    
    # 建立資料庫連線
    self.connect_db()
    
    # 建立 Notebook (Tab容器)
    panel = wx.Panel(self)
    notebook = wx.Notebook(panel)
    
    sizer = wx.BoxSizer()
    sizer.Add(notebook, 1, wx.EXPAND)
    panel.SetSizer(sizer)
    
    self.Centre()
    self.Show()
  
  def connect_db(self):
    try:
      self.conn = mysql.connector.connect(
        host='localhost',
        port=3306,
        user='root',
        password='test1234',
        database='hw4_db'
      )
      self.cursor = self.conn.cursor()
    except Error as e:
      wx.MessageBox(f'資料庫連線失敗: {e}', '錯誤', wx.OK | wx.ICON_ERROR)

if __name__ == '__main__':
  app = wx.App()
  frame = DatabaseApp()
  app.MainLoop()