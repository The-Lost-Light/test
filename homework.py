import wx
from mysql.connector import Error
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

import mysql.connector

class DatabaseApp(wx.Frame):
  def __init__(self):
    super().__init__(parent=None, title='學生選課系統', size=(800, 600))
    
    # 建立資料庫連線
    self.connect_db()
    
    # 建立 Trigger
    self.create_trigger()
    
    # 建立 Notebook (Tab容器)
    panel = wx.Panel(self)
    notebook = wx.Notebook(panel)
    
    # 建立各個分頁
    self.student_tab = StudentTab(notebook, self)
    self.course_tab = CourseTab(notebook, self)
    self.enroll_tab = EnrollTab(notebook, self)
    self.score_tab = ScoreTab(notebook, self)
    self.query_tab = QueryTab(notebook, self)
    
    # 加入分頁
    notebook.AddPage(self.student_tab, "學生管理")
    notebook.AddPage(self.course_tab, "課程管理")
    notebook.AddPage(self.enroll_tab, "選課管理")
    notebook.AddPage(self.score_tab, "成績管理")
    notebook.AddPage(self.query_tab, "查詢")
    
    # 綁定分頁切換事件
    notebook.Bind(wx.EVT_NOTEBOOK_PAGE_CHANGED, self.on_page_changed)
    
    sizer = wx.BoxSizer()
    sizer.Add(notebook, 1, wx.EXPAND)
    panel.SetSizer(sizer)
    
    self.Centre()
    self.Show()
  
  def on_page_changed(self, event):
    # 當切換分頁時更新下拉選單
    page = event.GetSelection()
    if page == 2:  # 選課管理
      self.enroll_tab.refresh_dropdowns()
    elif page == 3:  # 成績管理
      self.score_tab.refresh_dropdowns()
    elif page == 4:  # 查詢
      self.query_tab.refresh_course_dropdown()
    event.Skip()
  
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
  
  def create_trigger(self):
    try:
      self.cursor.execute("DROP TRIGGER IF EXISTS check_mid_score")
      
      trigger_sql = """
      CREATE TRIGGER check_mid_score
      AFTER UPDATE ON Enrollment
      FOR EACH ROW
      BEGIN
        IF NEW.MidScore < 60 THEN
          INSERT IGNORE INTO Reminder (SID, CID)
          VALUES (NEW.SID, NEW.CID);
        END IF;
      END
      """
      self.cursor.execute(trigger_sql)
      self.conn.commit()
    except Error as e:
      print(f'Trigger 建立失敗: {e}')
  
  def get_students(self):
    """取得所有學生列表"""
    try:
      self.cursor.execute("SELECT SID, CONCAT(Fname, ' ', Lname) FROM STUDENT ORDER BY SID")
      return self.cursor.fetchall()
    except Error as e:
      print(f'取得學生列表失敗: {e}')
      return []
  
  def get_courses(self):
    """取得所有課程列表"""
    try:
      self.cursor.execute("SELECT CID, Cname FROM COURSE ORDER BY CID")
      return self.cursor.fetchall()
    except Error as e:
      print(f'取得課程列表失敗: {e}')
      return []
  
  def get_enrolled_courses(self, sid):
    """取得學生已選課程列表"""
    try:
      self.cursor.execute("""
        SELECT e.CID, c.Cname 
        FROM Enrollment e
        JOIN COURSE c ON e.CID = c.CID
        WHERE e.SID = %s
        ORDER BY e.CID
      """, (sid,))
      return self.cursor.fetchall()
    except Error as e:
      print(f'取得已選課程失敗: {e}')
      return []

class StudentTab(wx.Panel):
  def __init__(self, parent, db_app):
    super().__init__(parent)
    self.db_app = db_app
    
    vbox = wx.BoxSizer(wx.VERTICAL)
    
    # 學號
    hbox1 = wx.BoxSizer(wx.HORIZONTAL)
    label1 = wx.StaticText(self, label='學號:')
    hbox1.Add(label1, flag=wx.RIGHT|wx.ALIGN_CENTER_VERTICAL, border=8)
    self.sid_text = wx.TextCtrl(self)
    hbox1.Add(self.sid_text, proportion=1)
    vbox.Add(hbox1, flag=wx.EXPAND|wx.ALL, border=10)
    
    # 名字
    hbox2 = wx.BoxSizer(wx.HORIZONTAL)
    label2 = wx.StaticText(self, label='名字:')
    hbox2.Add(label2, flag=wx.RIGHT|wx.ALIGN_CENTER_VERTICAL, border=8)
    self.fname_text = wx.TextCtrl(self)
    hbox2.Add(self.fname_text, proportion=1)
    vbox.Add(hbox2, flag=wx.EXPAND|wx.ALL, border=10)
    
    # 姓氏
    hbox3 = wx.BoxSizer(wx.HORIZONTAL)
    label3 = wx.StaticText(self, label='姓氏:')
    hbox3.Add(label3, flag=wx.RIGHT|wx.ALIGN_CENTER_VERTICAL, border=8)
    self.lname_text = wx.TextCtrl(self)
    hbox3.Add(self.lname_text, proportion=1)
    vbox.Add(hbox3, flag=wx.EXPAND|wx.ALL, border=10)
    
    # 年級
    hbox4 = wx.BoxSizer(wx.HORIZONTAL)
    label4 = wx.StaticText(self, label='年級:')
    hbox4.Add(label4, flag=wx.RIGHT|wx.ALIGN_CENTER_VERTICAL, border=8)
    self.grade_text = wx.TextCtrl(self)
    hbox4.Add(self.grade_text, proportion=1)
    vbox.Add(hbox4, flag=wx.EXPAND|wx.ALL, border=10)
    
    # 性別
    hbox5 = wx.BoxSizer(wx.HORIZONTAL)
    label5 = wx.StaticText(self, label='性別:')
    hbox5.Add(label5, flag=wx.RIGHT|wx.ALIGN_CENTER_VERTICAL, border=8)
    self.sex_choice = wx.Choice(self, choices=['M', 'F'])
    hbox5.Add(self.sex_choice, proportion=1)
    vbox.Add(hbox5, flag=wx.EXPAND|wx.ALL, border=10)
    
    # Email
    hbox6 = wx.BoxSizer(wx.HORIZONTAL)
    label6 = wx.StaticText(self, label='Email:')
    hbox6.Add(label6, flag=wx.RIGHT|wx.ALIGN_CENTER_VERTICAL, border=8)
    self.email_text = wx.TextCtrl(self)
    hbox6.Add(self.email_text, proportion=1)
    vbox.Add(hbox6, flag=wx.EXPAND|wx.ALL, border=10)
    
    # 按鈕
    add_button = wx.Button(self, label='新增學生')
    add_button.Bind(wx.EVT_BUTTON, self.on_add_student)
    vbox.Add(add_button, flag=wx.ALIGN_CENTER|wx.ALL, border=10)
    
    self.SetSizer(vbox)
  
  def on_add_student(self, event):
    try:
      data = (
        self.sid_text.GetValue(),
        self.fname_text.GetValue(),
        self.lname_text.GetValue(),
        int(self.grade_text.GetValue()),
        self.sex_choice.GetStringSelection(),
        self.email_text.GetValue()
      )
      sql = "INSERT INTO STUDENT (SID, Fname, Lname, Grade, Sex, Email) VALUES (%s, %s, %s, %s, %s, %s)"
      self.db_app.cursor.execute(sql, data)
      self.db_app.conn.commit()
      wx.MessageBox('學生新增成功！', '成功', wx.OK | wx.ICON_INFORMATION)
      
      # 清空欄位
      self.sid_text.Clear()
      self.fname_text.Clear()
      self.lname_text.Clear()
      self.grade_text.Clear()
      self.email_text.Clear()
    except Error as e:
      wx.MessageBox(f'新增失敗: {e}', '錯誤', wx.OK | wx.ICON_ERROR)

class CourseTab(wx.Panel):
  def __init__(self, parent, db_app):
    super().__init__(parent)
    self.db_app = db_app
    
    vbox = wx.BoxSizer(wx.VERTICAL)
    
    # 課程代碼
    hbox1 = wx.BoxSizer(wx.HORIZONTAL)
    label1 = wx.StaticText(self, label='課程代碼:')
    hbox1.Add(label1, flag=wx.RIGHT|wx.ALIGN_CENTER_VERTICAL, border=8)
    self.cid_text = wx.TextCtrl(self)
    hbox1.Add(self.cid_text, proportion=1)
    vbox.Add(hbox1, flag=wx.EXPAND|wx.ALL, border=10)
    
    # 課程名稱
    hbox2 = wx.BoxSizer(wx.HORIZONTAL)
    label2 = wx.StaticText(self, label='課程名稱:')
    hbox2.Add(label2, flag=wx.RIGHT|wx.ALIGN_CENTER_VERTICAL, border=8)
    self.cname_text = wx.TextCtrl(self)
    hbox2.Add(self.cname_text, proportion=1)
    vbox.Add(hbox2, flag=wx.EXPAND|wx.ALL, border=10)
    
    # 按鈕
    add_button = wx.Button(self, label='新增課程')
    add_button.Bind(wx.EVT_BUTTON, self.on_add_course)
    vbox.Add(add_button, flag=wx.ALIGN_CENTER|wx.ALL, border=10)
    
    self.SetSizer(vbox)
  
  def on_add_course(self, event):
    try:
      data = (self.cid_text.GetValue(), self.cname_text.GetValue())
      sql = "INSERT INTO COURSE (CID, Cname) VALUES (%s, %s)"
      self.db_app.cursor.execute(sql, data)
      self.db_app.conn.commit()
      wx.MessageBox('課程新增成功！', '成功', wx.OK | wx.ICON_INFORMATION)
      
      # 清空欄位
      self.cid_text.Clear()
      self.cname_text.Clear()
    except Error as e:
      wx.MessageBox(f'新增失敗: {e}', '錯誤', wx.OK | wx.ICON_ERROR)

class EnrollTab(wx.Panel):
  def __init__(self, parent, db_app):
    super().__init__(parent)
    self.db_app = db_app
    
    vbox = wx.BoxSizer(wx.VERTICAL)
    
    # 學號下拉選單
    hbox1 = wx.BoxSizer(wx.HORIZONTAL)
    label1 = wx.StaticText(self, label='學號:')
    hbox1.Add(label1, flag=wx.RIGHT|wx.ALIGN_CENTER_VERTICAL, border=8)
    self.sid_choice = wx.Choice(self)
    hbox1.Add(self.sid_choice, proportion=1)
    vbox.Add(hbox1, flag=wx.EXPAND|wx.ALL, border=10)
    
    # 課程代碼下拉選單
    hbox2 = wx.BoxSizer(wx.HORIZONTAL)
    label2 = wx.StaticText(self, label='課程代碼:')
    hbox2.Add(label2, flag=wx.RIGHT|wx.ALIGN_CENTER_VERTICAL, border=8)
    self.cid_choice = wx.Choice(self)
    hbox2.Add(self.cid_choice, proportion=1)
    vbox.Add(hbox2, flag=wx.EXPAND|wx.ALL, border=10)
    
    # 按鈕
    enroll_button = wx.Button(self, label='選課')
    enroll_button.Bind(wx.EVT_BUTTON, self.on_enroll)
    vbox.Add(enroll_button, flag=wx.ALIGN_CENTER|wx.ALL, border=10)
    
    self.SetSizer(vbox)
    
    # 初始化下拉選單
    self.refresh_dropdowns()
  
  def refresh_dropdowns(self):
    """更新下拉選單內容"""
    # 更新學生列表
    self.sid_choice.Clear()
    students = self.db_app.get_students()
    self.student_data = {}
    for sid, name in students:
      display = f"{sid} - {name}"
      self.sid_choice.Append(display)
      self.student_data[display] = sid
    
    # 更新課程列表
    self.cid_choice.Clear()
    courses = self.db_app.get_courses()
    self.course_data = {}
    for cid, cname in courses:
      display = f"{cid} - {cname}"
      self.cid_choice.Append(display)
      self.course_data[display] = cid
  
  def on_enroll(self, event):
    try:
      sid_display = self.sid_choice.GetStringSelection()
      cid_display = self.cid_choice.GetStringSelection()
      
      if not sid_display or not cid_display:
        wx.MessageBox('請選擇學號和課程代碼', '提示', wx.OK | wx.ICON_WARNING)
        return
      
      sid = self.student_data[sid_display]
      cid = self.course_data[cid_display]
      
      data = (sid, cid)
      sql = "INSERT INTO Enrollment (SID, CID) VALUES (%s, %s)"
      self.db_app.cursor.execute(sql, data)
      self.db_app.conn.commit()
      wx.MessageBox('選課成功！', '成功', wx.OK | wx.ICON_INFORMATION)
    except Error as e:
      wx.MessageBox(f'選課失敗: {e}', '錯誤', wx.OK | wx.ICON_ERROR)

class ScoreTab(wx.Panel):
  def __init__(self, parent, db_app):
    super().__init__(parent)
    self.db_app = db_app
    
    vbox = wx.BoxSizer(wx.VERTICAL)
    
    # 學號下拉選單
    hbox1 = wx.BoxSizer(wx.HORIZONTAL)
    label1 = wx.StaticText(self, label='學號:')
    hbox1.Add(label1, flag=wx.RIGHT|wx.ALIGN_CENTER_VERTICAL, border=8)
    self.sid_choice = wx.Choice(self)
    self.sid_choice.Bind(wx.EVT_CHOICE, self.on_student_selected)
    hbox1.Add(self.sid_choice, proportion=1)
    vbox.Add(hbox1, flag=wx.EXPAND|wx.ALL, border=10)
    
    # 課程代碼下拉選單
    hbox2 = wx.BoxSizer(wx.HORIZONTAL)
    label2 = wx.StaticText(self, label='課程代碼:')
    hbox2.Add(label2, flag=wx.RIGHT|wx.ALIGN_CENTER_VERTICAL, border=8)
    self.cid_choice = wx.Choice(self)
    hbox2.Add(self.cid_choice, proportion=1)
    vbox.Add(hbox2, flag=wx.EXPAND|wx.ALL, border=10)
    
    # 期中成績
    hbox3 = wx.BoxSizer(wx.HORIZONTAL)
    label3 = wx.StaticText(self, label='期中成績:')
    hbox3.Add(label3, flag=wx.RIGHT|wx.ALIGN_CENTER_VERTICAL, border=8)
    self.mid_score_text = wx.TextCtrl(self)
    hbox3.Add(self.mid_score_text, proportion=1)
    vbox.Add(hbox3, flag=wx.EXPAND|wx.ALL, border=10)
    
    # 期末成績
    hbox4 = wx.BoxSizer(wx.HORIZONTAL)
    label4 = wx.StaticText(self, label='期末成績:')
    hbox4.Add(label4, flag=wx.RIGHT|wx.ALIGN_CENTER_VERTICAL, border=8)
    self.final_score_text = wx.TextCtrl(self)
    hbox4.Add(self.final_score_text, proportion=1)
    vbox.Add(hbox4, flag=wx.EXPAND|wx.ALL, border=10)
    
    # 按鈕
    btn_box = wx.BoxSizer(wx.HORIZONTAL)
    mid_button = wx.Button(self, label='輸入期中成績')
    mid_button.Bind(wx.EVT_BUTTON, self.on_mid_score)
    btn_box.Add(mid_button, flag=wx.ALL, border=5)
    
    final_button = wx.Button(self, label='輸入期末成績')
    final_button.Bind(wx.EVT_BUTTON, self.on_final_score)
    btn_box.Add(final_button, flag=wx.ALL, border=5)
    
    vbox.Add(btn_box, flag=wx.ALIGN_CENTER|wx.ALL, border=10)
    
    self.SetSizer(vbox)
    
    # 初始化下拉選單
    self.refresh_dropdowns()
  
  def refresh_dropdowns(self):
    """更新下拉選單內容"""
    # 更新學生列表
    self.sid_choice.Clear()
    students = self.db_app.get_students()
    self.student_data = {}
    for sid, name in students:
      display = f"{sid} - {name}"
      self.sid_choice.Append(display)
      self.student_data[display] = sid
  
  def on_student_selected(self, event):
    """當選擇學生時，更新課程列表為該學生已選的課程"""
    sid_display = self.sid_choice.GetStringSelection()
    if not sid_display:
      return
    
    sid = self.student_data[sid_display]
    
    # 取得該學生已選課程
    self.cid_choice.Clear()
    courses = self.db_app.get_enrolled_courses(sid)
    self.course_data = {}
    for cid, cname in courses:
      display = f"{cid} - {cname}"
      self.cid_choice.Append(display)
      self.course_data[display] = cid
  
  def on_mid_score(self, event):
    try:
      sid_display = self.sid_choice.GetStringSelection()
      cid_display = self.cid_choice.GetStringSelection()
      
      if not sid_display or not cid_display:
        wx.MessageBox('請選擇學號和課程代碼', '提示', wx.OK | wx.ICON_WARNING)
        return
      
      sid = self.student_data[sid_display]
      cid = self.course_data[cid_display]
      score = int(self.mid_score_text.GetValue())
      
      sql = "UPDATE Enrollment SET MidScore = %s WHERE SID = %s AND CID = %s"
      self.db_app.cursor.execute(sql, (score, sid, cid))
      self.db_app.conn.commit()
      wx.MessageBox('期中成績輸入成功！', '成功', wx.OK | wx.ICON_INFORMATION)
    except Error as e:
      wx.MessageBox(f'輸入失敗: {e}', '錯誤', wx.OK | wx.ICON_ERROR)
  
  def on_final_score(self, event):
    try:
      sid_display = self.sid_choice.GetStringSelection()
      cid_display = self.cid_choice.GetStringSelection()
      
      if not sid_display or not cid_display:
        wx.MessageBox('請選擇學號和課程代碼', '提示', wx.OK | wx.ICON_WARNING)
        return
      
      sid = self.student_data[sid_display]
      cid = self.course_data[cid_display]
      score = int(self.final_score_text.GetValue())
      
      sql = "UPDATE Enrollment SET FinalScore = %s WHERE SID = %s AND CID = %s"
      self.db_app.cursor.execute(sql, (score, sid, cid))
      self.db_app.conn.commit()
      
      # 計算總成績
      sql_total = """
      SELECT MidScore, FinalScore 
      FROM Enrollment 
      WHERE SID = %s AND CID = %s
      """
      self.db_app.cursor.execute(sql_total, (sid, cid))
      result = self.db_app.cursor.fetchone()
      if result:
        total = result[0] * 0.4 + result[1] * 0.6
        wx.MessageBox(f'期末成績輸入成功！\n總成績: {total:.2f}', '成功', wx.OK | wx.ICON_INFORMATION)
    except Error as e:
      wx.MessageBox(f'輸入失敗: {e}', '錯誤', wx.OK | wx.ICON_ERROR)

class QueryTab(wx.Panel):
  def __init__(self, parent, db_app):
    super().__init__(parent)
    self.db_app = db_app
    
    vbox = wx.BoxSizer(wx.VERTICAL)
    
    # 查詢課程成績 - 使用下拉選單
    hbox1 = wx.BoxSizer(wx.HORIZONTAL)
    label1 = wx.StaticText(self, label='課程代碼:')
    hbox1.Add(label1, flag=wx.RIGHT|wx.ALIGN_CENTER_VERTICAL, border=8)
    self.cid_choice = wx.Choice(self)
    hbox1.Add(self.cid_choice, proportion=1)
    vbox.Add(hbox1, flag=wx.EXPAND|wx.ALL, border=10)
    
    grades_button = wx.Button(self, label='查詢課程成績')
    grades_button.Bind(wx.EVT_BUTTON, self.on_show_grades)
    vbox.Add(grades_button, flag=wx.ALIGN_CENTER|wx.ALL, border=10)
    
    # 分隔線
    vbox.Add(wx.StaticLine(self), flag=wx.EXPAND|wx.ALL, border=10)
    
    # 預警資料
    reminder_button = wx.Button(self, label='列出預警資料')
    reminder_button.Bind(wx.EVT_BUTTON, self.on_show_reminder)
    vbox.Add(reminder_button, flag=wx.ALIGN_CENTER|wx.ALL, border=10)
    
    # 結果顯示區
    self.result_text = wx.TextCtrl(self, style=wx.TE_MULTILINE|wx.TE_READONLY)
    vbox.Add(self.result_text, proportion=1, flag=wx.EXPAND|wx.ALL, border=10)
    
    self.SetSizer(vbox)
    
    # 初始化下拉選單
    self.refresh_course_dropdown()
  
  def refresh_course_dropdown(self):
    """更新課程下拉選單"""
    self.cid_choice.Clear()
    courses = self.db_app.get_courses()
    self.course_data = {}
    for cid, cname in courses:
      display = f"{cid} - {cname}"
      self.cid_choice.Append(display)
      self.course_data[display] = cid
  
  def on_show_grades(self, event):
    try:
      cid_display = self.cid_choice.GetStringSelection()
      
      if not cid_display:
        wx.MessageBox('請選擇課程代碼', '提示', wx.OK | wx.ICON_WARNING)
        return
      
      cid = self.course_data[cid_display]
      
      sql = """
      SELECT CONCAT(s.Fname, ' ', s.Lname) AS 姓名, 
           e.MidScore, e.FinalScore,
           (e.MidScore * 0.4 + e.FinalScore * 0.6) AS 總成績
      FROM Enrollment e
      JOIN STUDENT s ON e.SID = s.SID
      WHERE e.CID = %s
      """
      self.db_app.cursor.execute(sql, (cid,))
      results = self.db_app.cursor.fetchall()
      
      message = f"課程 {cid} 成績:\n\n"
      for row in results:
        mid = row[1] if row[1] is not None else '未輸入'
        final = row[2] if row[2] is not None else '未輸入'
        total = f"{row[3]:.2f}" if row[3] is not None else '未計算'
        message += f"姓名: {row[0]}, 期中: {mid}, 期末: {final}, 總成績: {total}\n"
      
      if not results:
        message = "查無資料"
      
      self.result_text.SetValue(message)
    except Error as e:
      wx.MessageBox(f'查詢失敗: {e}', '錯誤', wx.OK | wx.ICON_ERROR)
  
  def on_show_reminder(self, event):
    try:
      sql = """
      SELECT CONCAT(s.Fname, ' ', s.Lname) AS 姓名, c.Cname AS 科目, 
           e.MidScore AS 分數, s.Email
      FROM Reminder r
      JOIN STUDENT s ON r.SID = s.SID
      JOIN COURSE c ON r.CID = c.CID
      JOIN Enrollment e ON r.SID = e.SID AND r.CID = e.CID
      """
      self.db_app.cursor.execute(sql)
      results = self.db_app.cursor.fetchall()
      
      message = "預警資料:\n\n"
      for row in results:
        message += f"姓名: {row[0]}, 科目: {row[1]}, 分數: {row[2]}, Email: {row[3]}\n"
      
      if not results:
        message = "目前沒有預警資料"
      
      self.result_text.SetValue(message)
    except Error as e:
      wx.MessageBox(f'查詢失敗: {e}', '錯誤', wx.OK | wx.ICON_ERROR)

if __name__ == '__main__':
  app = wx.App()
  frame = DatabaseApp()
  app.MainLoop()