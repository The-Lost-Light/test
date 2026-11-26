import mysql.connector

# Connect to MySQL database
conn = mysql.connector.connect(
  host='localhost',
  port=3306,
  user='root',  # Change to your MySQL username
  password='test1234',  # Change to your MySQL password
  database='hw4_db'  # Change to your database name
)

cursor = conn.cursor()

# Create STUDENT table
cursor.execute('''
CREATE TABLE IF NOT EXISTS STUDENT (
  SID VARCHAR(20) PRIMARY KEY,
  Fname VARCHAR(50),
  Lname VARCHAR(50),
  Grade INT,
  Sex CHAR(1),
  Email VARCHAR(100)
)
''')

# Create COURSE table
cursor.execute('''
CREATE TABLE IF NOT EXISTS COURSE (
  CID VARCHAR(20) PRIMARY KEY,
  Cname VARCHAR(100)
)
''')

# Create Reminder table
cursor.execute('''
CREATE TABLE IF NOT EXISTS Reminder (
  SID VARCHAR(20),
  CID VARCHAR(20),
  PRIMARY KEY (SID, CID),
  FOREIGN KEY (SID) REFERENCES STUDENT(SID),
  FOREIGN KEY (CID) REFERENCES COURSE(CID)
)
''')

# Create Enrollment table
cursor.execute('''
CREATE TABLE IF NOT EXISTS Enrollment (
  SID VARCHAR(20),
  CID VARCHAR(20),
  MidScore INT DEFAULT 0,
  FinalScore INT DEFAULT 0,
  PRIMARY KEY (SID, CID),
  FOREIGN KEY (SID) REFERENCES STUDENT(SID),
  FOREIGN KEY (CID) REFERENCES COURSE(CID)
)
''')

# Commit changes and close connection
conn.commit()
cursor.close()
conn.close()

print("Tables created successfully!")