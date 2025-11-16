import gmail 

email='yashisahrawat2004@gmail.com'
pwd='' #create app pass in given gmail account and write here 

def send_acn_cred(uemail,usub,utext):
    con=gmail.GMail(email,pwd)
    msg=gmail.Message(to=uemail, subject=usub, text=utext)
    con.send(msg)

def send_close_otp(uemail,usub,utext):
    con=gmail.GMail(email,pwd)
    msg=gmail.Message(to=uemail, subject=usub, text=utext)
    con.send(msg)