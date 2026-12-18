import socket
import time
import sqlite3
import datetime 

class processing():
  def performmergesort(self,unsortedlist,index):
    self.mergesort(unsortedlist,index)
    return (unsortedlist,index)
  def mergesort(self,unsortedlist, index):
      if len(unsortedlist) <= 1:
          return

      mid = len(unsortedlist) // 2
      leftlist = unsortedlist[:mid]
      rightlist = unsortedlist[mid:]

      leftindex = index[:mid]
      rightindex = index[mid:]

      self.mergesort(leftlist, leftindex)
      self.mergesort(rightlist, rightindex)

      i = 0 
      j = 0
      k = 0
      while i < len(leftlist) and j < len(rightlist):
        if leftlist[i] <= rightlist[j]:
            unsortedlist[k] = leftlist[i]
            index[k] = leftindex[i]
            i += 1
        else:
            unsortedlist[k] = rightlist[j]
            index[k] = rightindex[j]
            j += 1
        k += 1

      # Copy remaining elements
      while i < len(leftlist):
          unsortedlist[k] = leftlist[i]
          index[k] = leftindex[i]
          i += 1
          k += 1

      while j < len(rightlist):
          unsortedlist[k] = rightlist[j]
          index[k] = rightindex[j]
          j += 1
          k += 1


  def encrypt(self,values,msg):
    n = int(values[0])
    e = int(values[1])
    msglist = list(msg)
    encryptedmsg = []
    print(n)
    print(e)
    for i in msglist:
      print(ord(i))
      c = (ord(i)**e) % n
      encryptedmsg.append(c)
    return encryptedmsg
  def decrypt(self,data):
    with open ("primes.txt", "r") as p:
      self.info = p.read()
    self.info_list = self.info.split(" ")
    self.n = int(self.info_list[2]) 
    self.decryption_exponent = int(self.info_list[5])
    self.private_key = [self.n,self.decryption_exponent]
    return chr((int(data)**self.decryption_exponent)% self.n)
class Ssocketmanager:
  def __init__(self):
    self.con = sqlite3.connect("NEA.db")
    self.cur = self.con.cursor() 

    self.cur.execute("CREATE TABLE IF NOT EXISTS finalallusers(userid INTEGER PRIMARY KEY AUTOINCREMENT, username , hashedpassword )")
    self.cur.execute("CREATE TABLE IF NOT EXISTS finaltokenusers(tokenid INTEGER PRIMARY KEY AUTOINCREMENT, userid)")
    self.cur.execute("CREATE TABLE IF NOT EXISTS finaltokens(tokenid,n,e,year,month,day)")
    self.cur.execute("CREATE TABLE IF NOT EXISTS finalquestions(questionid INTEGER PRIMARY KEY AUTOINCREMENT, questioncontent, topic, correct, score, year, month)")
    self.cur.execute("CREATE TABLE IF NOT EXISTS finaluserquestions(userid, questionid)")

    self.serv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    self.serv.bind(('0.0.0.0', 33323))
    self.serv.listen(5)
    self.conn, self.addr = self.serv.accept()

    while True:
      self.truemsg = self.msgchecker()
      self.parts = self.truemsg.split(",")
      self.functionname = self.parts[0]
      self.parameters = self.parts[1:]

      exec(f"self.y = self.{self.functionname}")
      self.answer = self.y()

  def msgchecker(self):
    while True:
      self.from_client = ''
      self.msg = []
      while True:
        data = self.conn.recv(4096)
        if not data: break
        self.from_client = data.decode('utf8')
        if self.from_client != "start" and self.from_client != "end":
          self.from_client = data.decode('utf8')
          print(self.from_client)
          self.x = processor.decrypt(self.from_client)
          print ("from client: " + self.x)
          self.msg.append(self.x)
        self.conn.send("I am SERVER\n".encode())
        print(self.msg)
        self.stringmsg = "".join(self.msg)
        print(self.stringmsg)
        if self.from_client == "end":
            return self.stringmsg
        
  def getdoencryptsend(self,msg): #add ,msg
    token = self.parameters[0]
    print(str(token[0]) + "pw9o0idapoidw")
    self.query = "SELECT n,e FROM finaltokens WHERE tokenid = ?"#
    y = self.cur.execute(self.query,[token]).fetchone()
    print("sdkjasdlkj" + str(y))
    x = processor.encrypt(y,msg)
    self.conn.send("start".encode())
    self.conn.recv(4096)
    print("bye")
    for i in x:
      print(i)
      self.conn.send(str(i).encode())
      self.conn.recv(4096)
    self.conn.send("end".encode())
    self.conn.recv(4096)

  def username(self):
    self.usernamepassword = self.parameters
    print(self.usernamepassword)

    return "done1"
  def password(self):
    try:
      self.usernamepassword.append(str(self.parameters[0]))
      self.query = "INSERT INTO finalallusers VALUES (NULL,?,?)"
      self.cur.execute(self.query,self.usernamepassword)
      self.con.commit()
      self.gettoken()
    except:
      pass

    return 
  
  def getallusernames(self):
    self.allusernames = []
    self.query = "SELECT username FROM finalallusers"
    allusernamesbadformat = self.cur.execute(self.query).fetchall()

    print(allusernamesbadformat)
    for i in allusernamesbadformat:
      self.allusernames.append(i[0])
    print(self.allusernames)
    self.conn.send(str(self.allusernames).encode())

  def gettoken(self):
    self.query = "SELECT userid FROM finalallusers WHERE hashedpassword = ?"
    self.temp = self.cur.execute(self.query,tuple(self.parameters)).fetchone()
    self.query = "INSERT INTO finaltokenusers VALUES (NULL,?)" 
    self.cur.execute(self.query, self.temp)
    self.con.commit()

    self.query = "SELECT tokenid FROM finaltokenusers ORDER BY tokenid DESC LIMIT 1"
    self.tokenid = self.cur.execute(self.query).fetchone()
    self.conn.send(str(self.tokenid[0]).encode())

  def addtokendetails(self):
    self.query = "INSERT INTO finaltokens VALUES (?,?,?,?,?,?)" #token n, e,time
    self.parameters.append(str(datetime.datetime.now().year))
    self.parameters.append(str(datetime.datetime.now().month))
    self.parameters.append(str(datetime.datetime.now().day))

    self.cur.execute(self.query, self.parameters)
    self.con.commit()

  def getleaderboard(self):

    self.sortedusernames = []
    self.alluserids = []
    self.questionsassociated = []
    self.query = "SELECT userid FROM finalallusers"
    self.allusers = self.cur.execute(self.query).fetchall()

    for a in self.allusers:
      self.alluserids.append(a[0])

    if self.parameters[0] == "lifetimeanswered":
      self.numanswered = []

      for i in self.allusers:
        self.query = "SELECT questionid FROM finaluserquestions WHERE userid = ?"
        self.questionsassociated.append(self.cur.execute(self.query,i).fetchall())

      for j in self.questionsassociated:
        self.numanswered.append(len(j))
      self.sortedanswered, self.sortedids = processor.performmergesort(self.numanswered,self.alluserids)

      for p in self.sortedids:
        self.query = "SELECT username FROM finalallusers WHERE userid = ?"
        self.sortedusernames.append(self.cur.execute(self.query,(p,)).fetchone())

      self.conn.send(str(len(self.sortedusernames)).encode())
      time.sleep(0.5)
      for i in range (len(self.sortedusernames)):
        self.conn.send((str(self.sortedusernames[i][0]) +  "    " + str(self.sortedanswered[i])).encode())
        time.sleep(0.1)

    elif self.parameters[0] == "score":
      self.scores = []

      for i in self.allusers:
        self.query = "SELECT questionid FROM finaluserquestions WHERE userid = ?"
        self.questionsassociated.append(self.cur.execute(self.query,i).fetchall())

      for j in range (len(self.questionsassociated)):
        self.score = 0

        for a in self.questionsassociated[j]:
          self.query = f"SELECT score FROM finalquestions WHERE questionid = ?"
          print(self.cur.execute(self.query,a).fetchone())
          self.score += int(self.cur.execute(self.query,a).fetchone()[0])

        self.scores.append(self.score)

      self.sortedscores, self.sortedids = processor.performmergesort(self.scores,self.allusers)

      for p in self.sortedids:
        self.query = "SELECT username FROM finalallusers WHERE userid = ?"
        self.sortedusernames.append(self.cur.execute(self.query,p).fetchone()[0])

      self.conn.send(str(len(self.sortedusernames)).encode())
      time.sleep(0.5)
      for i in range (len(self.sortedusernames)):
        self.conn.send((str(self.sortedusernames[i]) +  "   " +str(self.sortedscores[i])).encode())
        time.sleep(0.1)

    else:
      self.accuracy = []

      for i in self.allusers:
        self.query = "SELECT questionid FROM finaluserquestions WHERE userid = ?"
        self.questionsassociated.append(self.cur.execute(self.query,i).fetchall())
      
      for j in range (len(self.questionsassociated)):
        self.corrects = 0
        self.total = 0

        for a in self.questionsassociated[j]:
          self.query = f"SELECT correct FROM finalquestions WHERE questionid = ?"
          print(self.cur.execute(self.query,a).fetchone())

          if self.cur.execute(self.query,a).fetchone() == ('True',):
            self.corrects += 1
          self.total += 1 

        try: #done because of divison by 0 error
          self.accuracy.append(self.corrects*100/self.total)

        except:
          self.accuracy.append(0)

      self.sortedaccuracy, self.sortedids = processor.performmergesort(self.accuracy,self.allusers)

      for p in self.sortedids:
        self.query = "SELECT username FROM finalallusers WHERE userid = ?"
        self.sortedusernames.append(self.cur.execute(self.query,p).fetchone()[0])
      
      self.conn.send(str(len(self.sortedusernames)).encode())
      time.sleep(0.5)
      for i in range (len(self.sortedusernames)):
        self.conn.send((str(self.sortedusernames[i]) + "    " +str(self.sortedaccuracy[i])).encode())
        time.sleep(0.1)

  def questionsent(self):
    self.query = "INSERT INTO finalquestions VALUES (NULL,?,?,?,?,?,?)"
    self.cur.execute(self.query,self.parameters[1:])
    self.con.commit()

    self.query = "SELECT userid FROM finaltokenusers WHERE tokenid = ?"
    self.userid = self.cur.execute(self.query,(int(self.parameters[0]),)).fetchone()
    
    self.getquestionid()
    self.query = "INSERT INTO finaluserquestions VALUES (?,?)"
    self.cur.execute(self.query,(self.userid[0],self.recentqid))
    self.con.commit()

  def getquestionid(self):
    self.query = "SELECT questionid FROM finalquestions ORDER BY questionid DESC LIMIT 1 "
    self.recentqid = (self.cur.execute(self.query).fetchone())[0]

  def getalluserquestions(self):
    self.getuserid()

    self.query = "SELECT questionid FROM finaluserquestions WHERE userid = ?"
    self.questionids = self.cur.execute(self.query, [self.specificuserid[0][0]]).fetchall()
    question_ids = [qid[0] for qid in self.questionids]
    placeholders = ",".join("?" for x in question_ids)
    self.query = f"SELECT questioncontent,topic,correct,score FROM finalquestions WHERE questionid in ({placeholders})"
    
    self.wformatquestionids = []
    for i in self.questionids:
      self.wformatquestionids.append(i[0])

    self.questionsrequested = self.cur.execute(self.query,self.wformatquestionids).fetchall()
    self.conn.send(str(len(self.questionsrequested)).encode())
    time.sleep(0.5)
    for i in self.questionsrequested:
      self.conn.send(str(i).encode())
      time.sleep(0.1)
    print(self.questionsrequested)
    

  def getuserid(self):
    self.query = "SELECT userid FROM finaltokenusers WHERE tokenid = ?"
    self.specificuserid = self.cur.execute(self.query,[self.parameters[0]]).fetchall()

  def monthlyreport(self):
    self.getuserid()
    self.query = "SELECT questionid FROM finaluserquestions WHERE userid = ?"

    self.questionids = self.cur.execute(self.query, [self.specificuserid[0][0]]).fetchall()
    question_ids = [qid[0] for qid in self.questionids]
    placeholders = ",".join("?" for x in question_ids)

    self.wformatquestionids = []
    for i in self.questionids:
      self.wformatquestionids.append(i[0])

    self.currentmonth = datetime.datetime.now().month
    params = tuple(self.wformatquestionids) + ("True", str(self.currentmonth))
    self.query = f"SELECT COUNT(*) FROM finalquestions WHERE questionid in ({placeholders}) AND correct = ? AND month = ?"

    totalcorrect = (self.cur.execute(self.query,params).fetchone())[0]
    self.query = f"SELECT COUNT(*) FROM finalquestions WHERE questionid in ({placeholders}) AND month = ?"

    params = tuple(self.wformatquestionids) + (str(self.currentmonth),)
    totalanswered = (self.cur.execute(self.query,params).fetchone())[0]

    if int(totalanswered) != 0:
      accuracy = (int(totalcorrect)*100)/int(totalanswered)
    else:
      accuracy = 0
    self.getdoencryptsend(("Accuracy: " + str(accuracy) + "%     Total number of questions completed: " + str(totalanswered) + "     Questions answered correctly: " + str(totalcorrect)))
    

  def checktoken(self):
    self.query = "SELECT year,month,day FROM finaltokens WHERE tokenid = ?"
    x = self.cur.execute(self.query,[self.parameters[0]]).fetchone()

    currentd = datetime.datetime.now().day
    currentm = datetime.datetime.now().month
    currenty = datetime.datetime.now().year

    if currenty == int(x[0]) and currentm == int(x[1]) and currentd == int(x[2]):
      self.conn.send("Valid".encode())

    else:
      self.conn.send("NotValid".encode())

  def checkspecificpassword(self):
    self.query = "SELECT hashedpassword FROM finalallusers WHERE username = ?" 
    temp = self.cur.execute(self.query,[self.parameters[0]]).fetchone()

    if temp == "":
      valid = False
      self.conn.send(str(valid).encode())
      return
    
    if temp[0] == self.parameters[1]:
      valid = True
    else:  
      valid = False

    self.conn.send(str(valid).encode())


processor = processing()
serversocketmanager = Ssocketmanager()
