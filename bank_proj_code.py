from tkinter import Tk,Label,Frame,Entry,Button,messagebox,Toplevel,simpledialog,filedialog
from tkinter.ttk import Style,Treeview,Scrollbar
from tkinter.ttk import Combobox
import time
from PIL import Image,ImageTk 
import random
import generator 
import sqlite3
import mailing 
from tkcalendar import Calendar
from datetime import date
import os,shutil,re

generator.generate_tables()

list_logos=['banking automation (project)/logo.jpg','banking automation (project)/logo1.jpg',
            'banking automation (project)/logo2.png','banking automation (project)/logo3.jpg',
            'banking automation (project)/logo4.jpg','banking automation (project)/logo5.png']

#create root window
root=Tk()

#making window of fullscreen
root.state('zoomed')
#remove the resizing of window
root.resizable(width=False,height=False)
#give background color to the window 
root.configure(bg='powder blue')

#to update time after each 1 sec
def update_time():
    dt=time.strftime("%A,%d-%b-%Y  %r")
    lbl_dt.config(text=dt)
    root.after(1000,update_time)

def update_logo():
    logo=random.choice(list_logos)
    img=Image.open(logo).resize((250,150))
    img_pil=ImageTk.PhotoImage(img,master=root)
    lbl_logo.configure(image=img_pil)
    lbl_logo.image=img_pil
    root.after(1000,update_logo)

def fp_frame():

    def call_main_frame():
        frm.destroy()
        main_frame()
    def reset():
        e_acn.delete(0,"end")
        e_email.delete(0,"end")
        e_adhar.delete(0,"end")
        e_acn.focus()

    def send_otp():
            uacn=e_acn.get()
            uemail=e_email.get()
            uadhar=e_adhar.get()

            if len(uacn)==0 or len(uemail)==0 or len(uadhar)==0:
                messagebox.showerror("Forgot Password", "Empty fields are not allowed")
                return

            if not re.fullmatch(r'[a-zA-Z0-9_.]+@[a-zA-Z0-9]+\.[a-zA-Z]+',uemail):
                messagebox.showerror("Forgot Password", "Incorrect format of email")
                return

            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='select name,email,password from account where acno=? and email=? and adhar=?'
            curobj.execute(query,(uacn,uemail,uadhar))
            row=curobj.fetchone()
            if row==None:
                messagebox.showerror("Password Recovery","Record not found")
                return
            else:
                otp=generator.generate_otp()
                utext=f'''Dear {row[0]},
            Kindly use otp {otp} to recover password of your account {uacn} in our bank.

            Thanks,
            ABC Bank, Noida
            '''
                conobj.close()
            try:
                mailing.send_close_otp(row[1],"otp to recover password",utext)
                messagebox.showinfo("Account","otp has been sent to your mail")
                attempt=1
                while attempt<=3:
                    uotp=simpledialog.askstring("OTP","Enter OTP")
                    if str(otp)==uotp:
                        messagebox.showinfo("Password Recovery",row[2])
                        break
                    else:
                        messagebox.showerror("Password Recovery","invalid otp")
                        attempt+=1
                        if attempt==4:
                            messagebox.showerror("Password Recovery","max attempts completed, you need to resend otp")
            except:
                msg='''Something went wrong
                Kindly check internet connectivity or mail id'''
                messagebox.showerror("Account",msg)
            
    frm=Frame(root,highlightbackground='black',highlightthickness=2)
    frm.configure(bg='light skyblue')
    frm.place(relx=0,rely=.15,relwidth=1,relheight=.77)

    btn_back=Button(frm,text='back',bg='powder blue',
                    command=main_frame,font=('arial',15),bd=5)
    btn_back.place(relx=0,rely=0)

    lbl_acn=Label(frm,text='🔑Account No',font=('arial',20,'bold'))
    lbl_acn.place(relx=.3,rely=.2)

    e_acn=Entry(frm,font=('arial',20,'bold'),bd=5)
    e_acn.place(relx=.45,rely=.2)
    e_acn.focus()
 
    lbl_email=Label(frm,text=' Email 📧  ',font=('arial',20,'bold'))
    lbl_email.place(relx=.3,rely=.3)

    e_email=Entry(frm,font=('arial',20,'bold'),bd=5)
    e_email.place(relx=.45,rely=.3)
    
    lbl_adhar=Label(frm,text=' Aadhar No ',font=('arial',20,'bold'))
    lbl_adhar.place(relx=.3,rely=.4)

    e_adhar=Entry(frm,font=('arial',20,'bold'),bd=5)
    e_adhar.place(relx=.45,rely=.4)
  
    btn_otp=Button(frm,text='Send otp',bg='powder blue',command=send_otp,
                   font=('arial',15),bd=5)
    btn_otp.place(relx=.48,rely=.5)

    btn_reset=Button(frm,text='Reset',bg='powder blue',command=reset,
                   font=('arial',15),bd=5)
    btn_reset.place(relx=.56,rely=.5)

def customer_frame(cust_tup):
    frm=Frame(root,highlightbackground='black',highlightthickness=2)
    frm.configure(bg='light grey')
    frm.place(relx=0,rely=.15,relwidth=1,relheight=.77)

    def logout():
        frm.destroy()
        main_frame()

    def details():
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.place(relx=.16,rely=.12,relwidth=.7,relheight=.8)
        ifrm.configure(bg='white')

        lbl_title=Label(ifrm,text="This is details screen",font=('arial',20,'bold')
                  ,bg='white',fg='purple')
        lbl_title.pack()

        conobj=sqlite3.connect(database='bank.sqlite')
        curobj=conobj.cursor()
        query='select * from account where acno=?'
        curobj.execute(query,(cust_tup[0],))
        tup=curobj.fetchone()
        conobj.close()

        details=f'''
{'Account no':20}{tup[0]}\n
{'Cust Name':20}{tup[1]}\n
{'Customer Email':20}{tup[5]}\n
{'Customer Mob':20}{tup[6]}\n
{'Available Bal':20}{tup[7]}\n
{'Customer Adr':20}{tup[8]}\n
{'ACN Open Date':20}{tup[10]}\n
'''
        lbl_details=Label(ifrm,text=details,font=('arial',15)
                  ,bg='white',fg='purple')
        lbl_details.place(relx=.2,rely=.2)

    def edit():
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.place(relx=.16,rely=.12,relwidth=.7,relheight=.8)
        ifrm.configure(bg='white')

        lbl_title=Label(ifrm,text="This is edit details screen",font=('arial',20,'bold')
                  ,bg='white',fg='purple')
        lbl_title.pack()

        conobj=sqlite3.connect(database='bank.sqlite')
        curobj=conobj.cursor()
        query='select * from account where acno=?'
        curobj.execute(query,(cust_tup[0],))
        tup=curobj.fetchone()
        conobj.close()

        def edit_db():
            uname=e_name.get()
            uemail=e_email.get()
            umob=e_mob.get()
            uadr=e_adr.get()
            uadhar=e_adhar.get()
            upan=e_pan.get()
            upass=e_pass.get()
           
            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='update account set name=?, password=?, adhar=?, mob=?, email=?, pan=?, adr=? where acno=?'
            curobj.execute(query,(uname,upass,uadhar,umob,uemail,upan,uadr,cust_tup[0]))
            conobj.commit()
            conobj.close()
            messagebox.showinfo('Edit Details','Details updated successfully')
            
            

        lbl_name=Label(ifrm,text='Name',font=('arial',15),bg='white')
        lbl_name.place(relx=.1,rely=.1)

        e_name=Entry(ifrm,bd=5,font=('arial',15))
        e_name.focus()
        e_name.place(relx=.1,rely=.15)

        lbl_email=Label(ifrm,text='Email',font=('arial',15),bg='white')
        lbl_email.place(relx=.1,rely=.3)

        e_email=Entry(ifrm,bd=5,font=('arial',15))
        e_email.place(relx=.1,rely=.35)

        lbl_mob=Label(ifrm,text='Mob',font=('arial',15),bg='white')
        lbl_mob.place(relx=.1,rely=.5)

        e_mob=Entry(ifrm,bd=5,font=('arial',15))
        e_mob.place(relx=.1,rely=.55)

        lbl_adr=Label(ifrm,text='Adr',font=('arial',15),bg='white')
        lbl_adr.place(relx=.5,rely=.5)

        e_adr=Entry(ifrm,bd=5,font=('arial',15))
        e_adr.place(relx=.5,rely=.55)

        lbl_adhar=Label(ifrm,text='Aadhar',font=('arial',15),bg='white')
        lbl_adhar.place(relx=.5,rely=.1)

        e_adhar=Entry(ifrm,bd=5,font=('arial',15))
        e_adhar.place(relx=.5,rely=.15)

        lbl_pan=Label(ifrm,text='PAN',font=('arial',15),bg='white')
        lbl_pan.place(relx=.5,rely=.3)

        e_pan=Entry(ifrm,bd=5,font=('arial',15))
        e_pan.place(relx=.5,rely=.35)

        lbl_pass=Label(ifrm,text='Pass',font=('arial',15),bg='white')
        lbl_pass.place(relx=.1,rely=.7)

        e_pass=Entry(ifrm,bd=5,font=('arial',15))
        e_pass.place(relx=.1,rely=.75)

        e_name.insert(0,tup[1])
        e_email.insert(0,tup[5])
        e_mob.insert(0,tup[6])
        e_pan.insert(0,tup[4])
        e_adhar.insert(0,tup[3])
        e_adr.insert(0,tup[8])
        e_pass.insert(0,tup[2])


        btn_update=Button(ifrm,bd=5,font=('arial',15),text='Update',command=edit_db)
        btn_update.place(relx=.5,rely=.75)

        btn_reset=Button(ifrm,bd=5,font=('arial',15),text='Reset')
        btn_reset.place(relx=.6,rely=.75)

    def deposit():
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.place(relx=.16,rely=.12,relwidth=.7,relheight=.8)
        ifrm.configure(bg='white')

        def deposit_db():
            uamt=float(e_amt.get())
            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='select bal from account where acno=?'
            curobj.execute(query,(cust_tup[0],))
            ubal=curobj.fetchone()[0]
            conobj.close()

            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query1='update account set bal=bal+? where acno=?'
            query2='insert into txn_history values(?,?,?,?,?,?)'

            curobj.execute(query1,(uamt,cust_tup[0]))
            curobj.execute(query2,(None,cust_tup[0],uamt,'CR.',
                                   ubal+uamt,time.strftime("%d-%m-%Y %r")))
            conobj.commit()
            conobj.close()
            messagebox.showinfo("Deposit",f"""Amount {uamt} deposited ,
                                Updated Bal: {ubal+uamt}""")
            
            
        lbl_title=Label(ifrm,text="This is deposit screen",font=('arial',20,'bold')
                  ,bg='white',fg='purple')
        lbl_title.pack()

        lbl_amt=Label(ifrm,text="Amount",font=('arial',20,'bold')
                  ,bg='white',fg='purple')
        lbl_amt.place(relx=.28,rely=.2)

        e_amt=Entry(ifrm,font=('arial',20,'bold'),bd=5)
        e_amt.place(relx=.4,rely=.2)

        btn_deposit=Button(ifrm,bd=5,font=('arial',15),
                           text='Deposit',bg='powder blue',command=deposit_db)
        btn_deposit.place(relx=.4,rely=.35)

    def withdraw():
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.place(relx=.16,rely=.12,relwidth=.7,relheight=.8)
        ifrm.configure(bg='white')

        lbl_title=Label(ifrm,text="This is withdraw screen",font=('arial',20,'bold')
                  ,bg='white',fg='purple')
        lbl_title.pack()

        def withdraw_db():
            uamt=float(e_amt.get())
            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='select bal from account where acno=?'
            curobj.execute(query,(cust_tup[0],))
            ubal=curobj.fetchone()[0]
            conobj.close()
            if ubal>=uamt:

                conobj=sqlite3.connect(database='bank.sqlite')
                curobj=conobj.cursor()
                query1='update account set bal=bal-? where acno=?'
                query2='insert into txn_history values(?,?,?,?,?,?)'

                curobj.execute(query1,(uamt,cust_tup[0]))
                curobj.execute(query2,(None,cust_tup[0],uamt,'DB.',
                                    ubal-uamt,time.strftime("%d-%m-%Y %r")))
                conobj.commit()
                conobj.close()
                messagebox.showinfo("Withdraw",f"""Amount {uamt} withdrawn ,
                                    Updated Bal: {ubal-uamt}""")
            
            else:
                messagebox.showerror("Withdraw",f"Insufficient Bal:{ubal}")

        lbl_amt=Label(ifrm,text="Amount",font=('arial',20,'bold')
                  ,bg='white',fg='purple')
        lbl_amt.place(relx=.28,rely=.2)

        e_amt=Entry(ifrm,font=('arial',20,'bold'),bd=5)
        e_amt.place(relx=.4,rely=.2)

        btn_withdraw=Button(ifrm,bd=5,font=('arial',15),
                           text='Withdraw',bg='powder blue',command=withdraw_db)
        btn_withdraw.place(relx=.4,rely=.35) 

    def transfer():
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.place(relx=.16,rely=.12,relwidth=.7,relheight=.8)
        ifrm.configure(bg='white')

        lbl_title=Label(ifrm,text="This is transfer screen",font=('arial',20,'bold')
                  ,bg='white',fg='purple')
        lbl_title.pack()

        def transfer_db():
            toacn=e_to.get()
            uamt=float(e_amt.get())

            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='select * from account where acno=?'
            curobj.execute(query,(toacn,))
            to_details=curobj.fetchone()
            conobj.close()
            if to_details==None:
                messagebox.showerror("Transfer",f"To ACN does not exist:{toacn}")
                return

            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='select bal from account where acno=?'
            curobj.execute(query,(cust_tup[0],))
            ubal=curobj.fetchone()[0]
            conobj.close()
            if ubal>=uamt:

                conobj=sqlite3.connect(database='bank.sqlite')
                curobj=conobj.cursor()
                query1='update account set bal=bal-? where acno=?'
                query2='update account set bal=bal+? where acno=?'

                query3='insert into txn_history values(?,?,?,?,?,?)'
                query4='insert into txn_history values(?,?,?,?,?,?)'

                curobj.execute(query1,(uamt,cust_tup[0]))
                curobj.execute(query2,(uamt,toacn))
                curobj.execute(query3,(None,cust_tup[0],uamt,'DB.',
                                    ubal-uamt,time.strftime("%d-%m-%Y %r")))
                curobj.execute(query4,(None,cust_tup[0],uamt,'CR.',
                                    ubal+uamt,time.strftime("%d-%m-%Y %r")))
                conobj.commit()
                conobj.close()
                messagebox.showinfo("Transfer",f"""Amount {uamt} transfered ,
                                    Updated Bal: {ubal-uamt}""")
            
            else:
                messagebox.showerror("Transfer",f"Insufficient Bal:{ubal}")


        lbl_to=Label(ifrm,text="To ACN",font=('arial',20,'bold')
                  ,bg='white',fg='purple')
        lbl_to.place(relx=.28,rely=.2)

        e_to=Entry(ifrm,font=('arial',20,'bold'),bd=5)
        e_to.place(relx=.4,rely=.2)

        lbl_amt=Label(ifrm,text="Amount",font=('arial',20,'bold')
                  ,bg='white',fg='purple')
        lbl_amt.place(relx=.28,rely=.3)

        e_amt=Entry(ifrm,font=('arial',20,'bold'),bd=5)
        e_amt.place(relx=.4,rely=.3)

        btn_transfer=Button(ifrm,bd=5,font=('arial',15),
                           text='Transfer',bg='powder blue',command=transfer_db)
        btn_transfer.place(relx=.4,rely=.45)


    def history():
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.place(relx=.16,rely=.12,relwidth=.7,relheight=.8)
        ifrm.configure(bg='white')

        lbl_title=Label(ifrm,text="This is history screen",font=('arial',20,'bold')
                  ,bg='white',fg='purple')
        lbl_title.pack()

        conobj=sqlite3.connect(database='bank.sqlite')
        curobj=conobj.cursor()
        query='select * from txn_history where acno=?'
        curobj.execute(query,(cust_tup[0],))
        txn_data=curobj.fetchall()
        conobj.close()

        tv=Treeview(ifrm)
        tv.place(relx=.1,rely=.1,relwidth=.8,relheight=.4)

        style = Style()
        style.configure("Treeview.Heading", font=('Arial',15,'bold'),foreground='black')

        sb=Scrollbar(ifrm,orient='vertical',command=tv.yview)
        sb.place(relx=.9,rely=.1,relheight=.4)
        tv.configure(yscrollcommand=sb.set)

        tv['columns']=('txn date','txn amount','txn type','updated bal')
        tv.column('txn date',width=250,anchor='c')
        tv.column('txn amount',width=150,anchor='c')
        tv.column('txn type',width=150,anchor='c')
        tv.column('updated bal',width=150,anchor='c')

        tv.heading('txn date',text='txn date')
        tv.heading('txn amount',text='txn amount')
        tv.heading('txn type',text='txn type')
        tv.heading('updated bal',text='updated bal')

        tv['show']='headings'

        for row in txn_data:
            tv.insert("","end",values=(row[5],row[2],row[3],row[4]))
            tv.insert("","end",values=('','','',''))  


    def update_pic():
        filepath=filedialog.askopenfilename()
        shutil.copy(filepath,f'{cust_tup[0]}.jpg')
        img_profile=Image.open(f'{cust_tup[0]}.jpg').resize((200,150))
        img_profilepil=ImageTk.PhotoImage(img_profile,master=root)
        lbl_profilepic=Label(frm,image=img_profilepil)
        lbl_profilepic.image=img_profilepil
        lbl_profilepic.place(relx=0,rely=.05)


    lbl_wel=Label(frm,text=f'Welcome,{cust_tup[1]}',font=('arial',20,'bold')
                  ,bg='light grey')
    lbl_wel.place(relx=0,rely=0)

    btn_logout=Button(frm,text='Logout',bg='powder blue',
                      font=('arial,15,bold'),bd=5,command=logout)
    btn_logout.place(relx=.945,rely=0)

    if os.path.exists(f'{cust_tup[0]}.jpg'):
        img_profile=Image.open(f'{cust_tup[0]}.jpg').resize((200,150))
    else:
        img_profile=Image.open(r"C:\Users\yashi\Videos\Ducat\Project\Data\default.jpg").resize((200,150))
    img_profilepil=ImageTk.PhotoImage(img_profile,master=root)
    lbl_profilepic=Label(frm,image=img_profilepil)
    lbl_profilepic.image=img_profilepil
    lbl_profilepic.place(relx=0,rely=.05)

    btn_update_pic=Button(frm,text='🔄',bg='light skyblue',command=update_pic,
                          font=('arial',12,'bold'),bd=5)
    btn_update_pic.place(relx=.134,rely=.21)

    btn_details=Button(frm,text='View Details',bg='light skyblue',
                          font=('arial',15,'bold'),bd=5,width=16,command=details)
    btn_details.place(relx=.0,rely=.3)

    btn_edit=Button(frm,text='Edit Details',bg='white',
                          font=('arial',15,'bold'),bd=5,width=16,command=edit)
    btn_edit.place(relx=.0,rely=.4)

    btn_deposit=Button(frm,text='Deposit Amt',bg='green',fg='white'
                          ,font=('arial',15,'bold'),bd=5,width=16,command=deposit)
    btn_deposit.place(relx=.0,rely=.5)

    btn_withdraw=Button(frm,text='Withdraw Amt',bg='red',fg='white',
                          font=('arial',15,'bold'),bd=5,width=16,command=withdraw)
    btn_withdraw.place(relx=.0,rely=.6)

    btn_transfer=Button(frm,text='Transfer Amt',bg='white',fg='red',
                          font=('arial',15,'bold'),bd=5,width=16,command=transfer)
    btn_transfer.place(relx=.0,rely=.7)

    btn_history=Button(frm,text='View History',bg='powder blue',fg='black',
                          font=('arial',15,'bold'),bd=5,width=16,command=history)
    btn_history.place(relx=.0,rely=.8)


def admin_frame():
    frm=Frame(root,highlightbackground='black',highlightthickness=2)
    frm.configure(bg='light skyblue')
    frm.place(relx=0,rely=.15,relwidth=1,relheight=.77)

    def logout():
        frm.destroy()
        main_frame()

    
    lbl_wel=Label(frm,text="Welcome......",font=('arial',20,'bold')
                  ,bg='light skyblue')
    lbl_wel.place(relx=0,rely=0)

    def open():
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.place(relx=.1,rely=.17,relwidth=.8,relheight=.7)
        ifrm.configure(bg='white')

        def save():
            uname=e_name.get()
            uemail=e_email.get()
            umob=e_mob.get()
            uadr=e_adr.get()
            uadhar=e_adhar.get()
            upan=e_pan.get()
            udob=e_dob.get()
            ubal=0
            upass=generator.generate_password()
            uopendate=time.strftime("%d-%b-%Y  %r")

            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='insert into account values(?,?,?,?,?,?,?,?,?,?,?)'
            curobj.execute(query,(None,uname,upass,uadhar,upan,uemail,umob,ubal,uadr,udob,uopendate))
            conobj.commit()
            conobj.close()
            messagebox.showinfo('Account','Account opened successfully')
            e_name.delete(0,"end")
            e_name.focus()

            e_email.delete(0,"end")
            e_mob.delete(0,"end")
            e_pan.delete(0,"end")
            e_adhar.delete(0,"end")
            e_dob.delete(0,"end")
            e_adr.delete(0,"end")

            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='select max(acno) from account'
            curobj.execute(query)
            uacn=curobj.fetchone()[0]
            usub="Account Opened in ABC Bank"
            utext=f'''Dear {uname},
            We have successfully opened your account in our bank.
            Your ACN={uacn}
            Your Pass={upass}

            Thanks,
            ABC Bank, Noida
            '''
            try:
                mailing.send_acn_cred(uemail,usub,utext)
                messagebox.showinfo("Account","Credential has been sent to your mail")
            except:
                msg='''Something went wrong
                Kindly check internet connectivity or mail id'''
                messagebox.showerror("Account",msg)

        lbl_title=Label(ifrm,text="This is open account screen",font=('arial',20,'bold')
                  ,bg='white',fg='purple')
        lbl_title.pack()

        lbl_name=Label(ifrm,text='Name',font=('arial',15),bg='white')
        lbl_name.place(relx=.1,rely=.1)

        e_name=Entry(ifrm,bd=5,font=('arial',15))
        e_name.focus()
        e_name.place(relx=.1,rely=.15)

        lbl_email=Label(ifrm,text='Email',font=('arial',15),bg='white')
        lbl_email.place(relx=.1,rely=.3)

        e_email=Entry(ifrm,bd=5,font=('arial',15))
        e_email.place(relx=.1,rely=.35)

        lbl_mob=Label(ifrm,text='Mob',font=('arial',15),bg='white')
        lbl_mob.place(relx=.1,rely=.5)

        e_mob=Entry(ifrm,bd=5,font=('arial',15))
        e_mob.place(relx=.1,rely=.55)

        lbl_adr=Label(ifrm,text='Adr',font=('arial',15),bg='white')
        lbl_adr.place(relx=.1,rely=.7)

        e_adr=Entry(ifrm,bd=5,font=('arial',15))
        e_adr.place(relx=.1,rely=.75)

        lbl_adhar=Label(ifrm,text='Aadhar',font=('arial',15),bg='white')
        lbl_adhar.place(relx=.5,rely=.1)

        e_adhar=Entry(ifrm,bd=5,font=('arial',15))
        e_adhar.place(relx=.5,rely=.15)

        lbl_pan=Label(ifrm,text='PAN',font=('arial',15),bg='white')
        lbl_pan.place(relx=.5,rely=.3)

        e_pan=Entry(ifrm,bd=5,font=('arial',15))
        e_pan.place(relx=.5,rely=.35)

        lbl_dob=Label(ifrm,text='DOB',font=('arial',15),bg='white')
        lbl_dob.place(relx=.5,rely=.5)

        e_dob=Entry(ifrm,bd=5,font=('arial',15))
        e_dob.place(relx=.5,rely=.55)

        
        def open_calendar():
            top = Toplevel(ifrm)
            top.title("Select Date")
            top.geometry("250x240+760+600")
            top.grab_set() # Make the calendar modal (blocks other windows)

            # Create a Calendar widget
            cal = Calendar(top, selectmode='day', year=date.today().year, 
                           month=date.today().month, day=date.today().day,
                           date_pattern='dd-mm-yyyy')
            cal.pack(pady=10)

            # Function to get the selected date
            def pick_date():
                selected=cal.get_date()
                e_dob.delete(0, "end")
                e_dob.insert(0, selected)
                top.destroy()
            Button(top,text="Select", command=pick_date).pack(pady=5)

        btn = Button(ifrm, text="🗓️",command=open_calendar)
        btn.place(relx=.7,rely=.55)


        btn_save=Button(ifrm,bd=5,font=('arial',15),text='Save',command=save)
        btn_save.place(relx=.5,rely=.65)

        btn_reset=Button(ifrm,bd=5,font=('arial',15),text='Reset')
        btn_reset.place(relx=.6,rely=.65)

    def close():
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.place(relx=.1,rely=.17,relwidth=.8,relheight=.7)
        ifrm.configure(bg='white')

        def send_otp():
            uacn=e_acn.get()
            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='select name,email,password from account where acno=?'
            curobj.execute(query,(uacn,))
            row=curobj.fetchone()
            if row==None:
                messagebox.showerror("View","Record not found")
            else:
                otp=generator.generate_otp()
                utext=f'''Dear {row[0]},
            Kindly share otp {otp} with bank to close your account in our bank.

            Thanks,
            ABC Bank, Noida
            '''
                conobj.close()
            try:
                mailing.send_close_otp(row[1],"otp to close account",utext)
                messagebox.showinfo("Account","otp has been sent to customer mail")
                attempt=1
                while attempt<=3:
                    uotp=simpledialog.askstring("OTP","Enter OTP")
                    if str(otp)==uotp:
                        conobj=sqlite3.connect(database='bank.sqlite')
                        curobj=conobj.cursor()
                        query="delete from account where acno=?"
                        curobj.execute(query,(uacn,))
                        conobj.commit()
                        conobj.close()
                        messagebox.showinfo("close","Account closed!")
                        break
                    else:
                        messagebox.showerror("close","invalid otp")
                        attempt+=1
                        if attempt==4:
                            messagebox.showerror("close","max attempts completed, you need to resend otp")
            except:
                msg='''Something went wrong
                Kindly check internet connectivity or mail id'''
                messagebox.showerror("Account",msg)
            
            

        lbl_title=Label(ifrm,text="This is close account screen",font=('arial',20,'bold')
                  ,bg='white',fg='purple')
        lbl_title.pack()

        lbl_acn=Label(ifrm,text="ACN",font=('arial',20,'bold')
                  ,bg='white',fg='purple')
        lbl_acn.place(relx=.3,rely=.2)

        e_acn=Entry(ifrm,font=('arial',20,'bold'),bd=5)
        e_acn.place(relx=.4,rely=.2)
        e_acn.focus()

        btn_otp=Button(ifrm,text='Send OTP',bg='powder blue',command=send_otp,
                          font=('arial',15,'bold'),bd=5)
        btn_otp.place(relx=.5,rely=.4)

    def view():
        ifrm=Frame(frm,highlightbackground='black',highlightthickness=2)
        ifrm.place(relx=.1,rely=.17,relwidth=.8,relheight=.7)
        ifrm.configure(bg='white')

        def view_customer():
            uacn=e_acn.get()
            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='select * from account where acno=?'
            curobj.execute(query,(uacn,))
            row=curobj.fetchone()
            if row==None:
                messagebox.showerror("View","Record not found")
            else:
                msg=f'''
            {'Name':14}=>{row[1]}
            {'Bal':16}=>{row[7]}
            {'Mob':14}=>{row[6]}
            {'Email':15}=>{row[5]}
            {'Open date':10}=>{row[10]}
            {'Adhar':14}=>{row[3]}
                '''
                messagebox.showinfo("View",msg)
            conobj.close()

        lbl_title=Label(ifrm,text="This is view account screen",font=('arial',20,'bold')
                  ,bg='white',fg='purple')
        lbl_title.pack()

        lbl_acn=Label(ifrm,text="ACN",font=('arial',20,'bold')
                  ,bg='white',fg='purple')
        lbl_acn.place(relx=.3,rely=.2)

        e_acn=Entry(ifrm,font=('arial',20,'bold'),bd=5)
        e_acn.place(relx=.4,rely=.2)
        e_acn.focus()

        btn_view=Button(ifrm,text='View',bg='powder blue',command=view_customer,
                          font=('arial',15,'bold'),bd=5)
        btn_view.place(relx=.7,rely=.2)


    lbl_wel=Label(frm,text="Welcome Admin",font=('arial',20,'bold')
                  ,bg='light skyblue')
    lbl_wel.place(relx=0,rely=0)

    btn_logout=Button(frm,text="Logout",bg='powder blue',
                      font=('arial',15,'bold'),bd=5,command=logout)
    btn_logout.place(relx=.94,rely=.0)

    btn_open=Button(frm,text="Open Account",bg='lime green',
                      font=('arial',15,'bold'),bd=5,fg='white',command=open)
    btn_open.place(relx=.25,rely=.1)

    btn_close=Button(frm,text="Close Account",bg='coral',
                      font=('arial',15,'bold'),bd=5,fg='white',command=close)
    btn_close.place(relx=.45,rely=.1)

    btn_view=Button(frm,text="View Account",bg='cornflower blue',
                      font=('arial',15,'bold'),bd=5,fg='white',command=view)
    btn_view.place(relx=.65,rely=.1)


def main_frame():
    frm=Frame(root,highlightbackground='black',highlightthickness=2)
    frm.configure(bg='pink')
    frm.place(relx=0,rely=.15,relwidth=1,relheight=.77)

    def refresh_captch():
        nonlocal gen_captch
        gen_captch=generator.generate_captcha()
        lbl_captch.config(text=gen_captch)

    def login():
        utype=cb_user.get()
        uacn=e_acn.get()
        upass=e_pass.get()
        ucaptcha=e_captch.get()

        if len(uacn)==0:
            messagebox.showerror("Login","ACN can't be empty")
            return
        
        if len(upass)==0:
            messagebox.showerror("Login","Pass can't be empty")
            return
    
        if ucaptcha!=gen_captch.replace(' ',''):
            messagebox.showerror("Login","Invalid captcha")
            return

        if utype=="Admin" and uacn=='-1' and upass=='Admin':
            frm.destroy()
            admin_frame()
        elif utype=="Customer":
            conobj=sqlite3.connect(database='bank.sqlite')
            curobj=conobj.cursor()
            query='select * from account where acno=? and password=?'
            curobj.execute(query,(uacn,upass))
            tup=curobj.fetchone()
            conobj.close() 
            if tup==None:
                messagebox.showerror('Login','Invalid ACN/Pass')
            else:
                frm.destroy()
                customer_frame(tup)
        else:
            messagebox.showerror("Login","Invalid User Type")

    def call_fp_frame():
        frm.destroy()
        fp_frame()

    
    lbl_acn=Label(frm,text='🔑Account No',font=('arial',20,'bold'))
    lbl_acn.place(relx=.3,rely=.1)

    e_acn=Entry(frm,font=('arial',20,'bold'),bd=5)
    e_acn.place(relx=.44,rely=.1)
    e_acn.focus()
    
    lbl_pass=Label(frm,text='   Password    ',font=('arial',20,'bold'))
    lbl_pass.place(relx=.3,rely=.2)

    e_pass=Entry(frm,font=('arial',20,'bold'),bd=5,show='*')
    e_pass.place(relx=.44,rely=.2)

    lbl_pass=Label(frm,text='   User Type   ',font=('arial',20,'bold'))
    lbl_pass.place(relx=.3,rely=.3)

    cb_user=Combobox(frm,values=['Customer','Admin'],font=('arial',20,'bold'))
    cb_user.current(0)
    cb_user.place(relx=.44,rely=.3)

    gen_captch=generator.generate_captcha()
    lbl_captch=Label(frm,text=gen_captch,width=15,font=('Comic Sans MS',20,'bold')
                     ,bg='plum',fg='black')
    lbl_captch.place(relx=.44,rely=.4)

    lbl_user_captch=Label(frm,text='Enter Captcha',font=('arial',20,'bold'))
    lbl_user_captch.place(relx=.3,rely=.5)

    e_captch=Entry(frm,font=('arial',20,'bold'),bd=5)
    e_captch.place(relx=.44,rely=.5)

    btn_refresh=Button(frm,text='🔄',bg='powder blue',font=('arial',15)
                       ,command=refresh_captch)
    btn_refresh.place(relx=.62,rely=.4)

    btn_login=Button(frm,text='Login',bg='powder blue',
                     font=('arial',15,'bold'),bd=5,command=login)
    btn_login.place(relx=.49,rely=.6)

    btn_reset=Button(frm,text='Reset',bg='powder blue'
                     ,font=('arial',15,'bold'),bd=5)
    btn_reset.place(relx=.55,rely=.6)

    btn_fp=Button(frm,text=' Forgot Password ',bg='powder blue',command=call_fp_frame,
                  font=('arial',15,'bold'),bd=5,width=20)
    btn_fp.place(relx=.47,rely=.7)


#give titel to the root window 
lbl_title=Label(root,text='Banking Automation',
                font=('arial',50,'bold','underline'),bg='powder blue')
#fix position of the title at top bottom
lbl_title.pack()

#to show time and date
lbl_dt=Label(root,text='',font=('arial',20,'bold'),bg='powder blue',fg='dark blue')
lbl_dt.pack()
update_time()

#to open the image
img=Image.open('banking automation (project)/logo.jpg').resize((250,150))
#to convert image into pillow image 
#because only pillow image can be shown in tkinter
img_pil=ImageTk.PhotoImage(img,master=root)
# to show the image
lbl_logo=Label(root,image=img_pil)
#to place the image
lbl_logo.place(x=0,y=0)
update_logo()

lbl_footer=Label(root,text='developed by Yashi Sahrawat\n 📞8754836765',
                 font=('arial',20,'bold'),bg='powder blue')
lbl_footer.pack(side='bottom')

main_frame()

root.mainloop()
