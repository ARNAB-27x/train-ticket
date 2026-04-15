import json
import datetime
import math
import random
import smtplib
import mysql.connector as ms
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from email.message import EmailMessage

def send_ticket_email(sender_email, sender_password, receiver_email, pdf_path):
    msg = EmailMessage()
    msg["Subject"] = "Your Railyatra Train Ticket"
    msg["From"] = sender_email
    msg["To"] = receiver_email
    msg.set_content(
        "Dear Passenger,\n\n"
        "Please find attached your train ticket.\n\n"
        "Thank you for using Railyatra!\n"
    )

    try:
        with open(pdf_path, "rb") as f:
            file_data = f.read()
            file_name = f.name 

        msg.add_attachment(
            file_data,
            maintype="application",
            subtype="pdf",
            filename=file_name
        )
    except FileNotFoundError:
        print(f"Error: File '{pdf_path}' not found. Ticket not sent.")
        return
    except Exception as e:
        print("Error while attaching PDF:", e)
        return

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)

        print(f"Ticket sent successfully to {receiver_email}")
    except Exception as e:
        print("Error sending email:", e)

def generate_ticket_pdf_multi(filename, passengers, train_name, train_no,
                              from_station, to_station, journey_date,
                              cabin, amount_per_ticket, total_amount):
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4

    # Title
    c.setFont("Helvetica-Bold", 20)
    c.drawString(180, height - 80, "RAILYATRA TICKET")

    # Horizontal line
    c.line(50, height - 90, width - 50, height - 90)

    # Journey details
    c.setFont("Helvetica", 12)
    y = height - 130

    c.drawString(50, y, f"Train Name   : {train_name}")
    y -= 20
    c.drawString(50, y, f"Train Number : {train_no}")
    y -= 20
    c.drawString(50, y, f"From         : {from_station}")
    y -= 20
    c.drawString(50, y, f"To           : {to_station}")
    y -= 20
    c.drawString(50, y, f"Journey Date : {journey_date}")
    y -= 20
    c.drawString(50, y, f"Coach / Class: {cabin}")
    y -= 30

    # Passenger list header
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Passenger Details:")
    y -= 20

    # Table header
    c.setFont("Helvetica-Bold", 11)
    c.drawString(55, y, "S.No")
    c.drawString(95, y, "Name")
    c.drawString(250, y, "Age")
    c.drawString(300, y, "Seat No.")
    c.drawString(400, y, "Berth")

    y -= 15
    c.line(50, y, width - 50, y)
    y -= 15

    # Loop through passengers
    c.setFont("Helvetica", 11)
    for idx, p in enumerate(passengers, start=1):
        if y < 80:  # new page if space is less
            c.showPage()
            y = height - 80

            # re-draw header on new page
            c.setFont("Helvetica-Bold", 12)
            c.drawString(50, y, "Passenger Details (contd.)")
            y -= 20

            c.setFont("Helvetica-Bold", 11)
            c.drawString(55, y, "S.No")
            c.drawString(95, y, "Name")
            c.drawString(250, y, "Age")
            c.drawString(300, y, "Seat No.")
            c.drawString(400, y, "Berth")
            y -= 15
            c.line(50, y, width - 50, y)
            y -= 15
            c.setFont("Helvetica", 11)

            c.drawString(55, y, str(idx))
            c.drawString(95, y, p["name"])
            c.drawString(250, y, str(p["age"]))
            c.drawString(300, y, p["seat"])
            c.drawString(400, y, p["berth"])
        y -= 18

    # Fare details at bottom
    if y < 120:
        c.showPage()
        y = height - 120

    y -= 20
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Fare Details:")
    y -= 20
    c.setFont("Helvetica", 11)
    c.drawString(50, y, f"Ticket price per passenger : ₹{round(amount_per_ticket, 2)}")
    y -= 20
    c.drawString(50, y, f"Number of passengers       : {len(passengers)}")
    y -= 20
    c.drawString(50, y, f"Total Amount Paid          : ₹{round(total_amount, 2)}")

    # Footer
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(50, 40, "This is a system generated ticket. No signature required.")

    c.showPage()
    c.save()

mscon=ms.connect(host='localhost',user='root',passwd='arnab',database='railyatra')
cursor=mscon.cursor()
def login():
       j=input("are you a exsisting user or new user for exsisting user enter 1 and for new user enter 2:")
       if j=="2":
              name=input("enter your name")
              gmail=input("enter your gmail")
              password=input("set a password")
              cursor.execute("insert into user values('{}','{}','{}')".format(name,gmail,password))
              mscon.commit()
       elif  j=="1":
              receiver = input("Enter your email address: ")
              cursor.execute("select * from user")
              t=cursor.fetchall()
              w=len(t)
              e=0
              r=0
              for i in t:
                        if i[1]==receiver:
                              global q
                              q=i[0]
                              r=1
                              break   
                        e=e+1 
              if e==w:
                    print("No User Found!")    
                    login()
              if r==1:                
                  otp_sent = send_otp_email(receiver)
                  g=verify_otp(otp_sent)
                  if g:
                      print("WELCOME",q.upper())
       else:
             print("Wrong Input!")
             login()           
def haversine(lat1, lon1, lat2, lon2):
    # Earth radius in kilometers
    R = 6371.0
    
    # Convert decimal degrees to radians
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    
    # Haversine formula
    a = math.sin(delta_phi / 2.0)**2 + \
        math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    distance = R * c
    return distance
def send_otp_email(receiver_email):
    # Use your own Gmail & App Password here
    sender_email = "deyarnab283@gmail.com"
    sender_password = "uxio pwtt cbhy cysl"

    # Generate random 6-digit OTP
    otp = random.randint(100000, 999999)

    subject = "Your OTP Verification Code"
    body = f"Your One-Time Password (OTP) is: {otp}\n\nPlease do not share this with anyone."
    message = f"Subject: {subject}\n\n{body}"

    try:
        # Connect to Gmail SMTP
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, receiver_email, message)
        print(f" OTP sent successfully to {receiver_email}")
        return otp
    except Exception as e:
        print("Error sending email:", e)
        global receiver
        global otp_sent
        receiver=input("enter your correct email address:")
        otp_sent=send_otp_email(receiver)


def verify_otp(sent_otp):
    try:
        user_otp = int(input("Enter the OTP you received: "))
        if user_otp == sent_otp:
            print(" OTP Verified Successfully!")
            return True
        else:
            print("Incorrect OTP.")
            verify_otp(sent_otp)
    except ValueError:
        user_otp=int(input("Please enter only digits:"))
        verify_otp(sent_otp)
print("Welcome to railyatra\n\n")
with open('stations.json', 'r') as file:
    data = json.load(file)
fstation=""
a,b=1,1    
login()
#from which station to which station
while a>0:
        fstation=input("enter from station code:")
        fstation=fstation.upper()
        for station in data:
               if fstation==(f"{station['station_code']}") or fstation==(f"{station['station_name']}"):
                      a=0
        if a!=0:
               print("no station found!pls enter the correct station code or the correct full station name")                     
while b>0:
        lstation=input("enter destination station:")
        lstation=lstation.upper()
        for station in data:
               if lstation==(f"{station['station_code']}") or lstation==(f"{station['station_name']}"):
                      b=0
        if b!=0:
               print("no station found!pls enter the correct station code or the correct full station name")  
#date of the journey
tdate=str(datetime.date.today())
today = datetime.date.today()

c=1
while c>0:
       gdate=input("enter the journey date(yyyy-mm-dd):")
       try:
              e=datetime.datetime.strptime(gdate, "%Y-%m-%d").date()
              gday=e.strftime("%A")
              gday=gday.lower()
              print(gday)
              if gdate>=tdate:
                     c=0
              else:
                     print("pls enter correct date")
       except:
             print("pls ender a valid date")                    
#getting the trains
with open('trains.json','r') as file2:
       data2=json.load(file2)
o=0     
jtnum=[]  
jtrain=[]
for tnum in data2:
       gstations=data2[tnum]['Stations']
       gdays=data2[tnum]['Runs_on']
       if (fstation in gstations) and (lstation in gstations):
              for day in gdays:
                     if day==gday:
                            if data2[tnum]['Runs_on'][day]==1:
                                  print(data2[tnum]['Train_name'],end="")
                                  print("(",tnum,")")
                                  jtrain.append(data2[tnum]['Train_name'])
                                  jtnum.append(tnum)
                                  o=o+1 
                    
if o==0:
       print("no trains available")  
#train selecting 
d=1
while d>0:
       wtrain=input("enter the train number from this list in which you want to travel:")
       train_no=wtrain
       train_name=data2[wtrain]['Train_name']
       if (wtrain in jtnum):
              d=0
       else:
              print("False entry pls enter again\n\n")

#cabin choice              
print("1.)GENERAL\n2.)SLEEPER\n3.)THIRD AC\n4.)SECOND AC\n5.)FIRST AC")
e=1              
while e>0:
       cabin=input("enter your cabin choice from the list")
       if cabin=='1' or cabin=='2' or cabin=='3' or cabin=='4' or cabin=='5' or cabin=='general' or cabin=='sleeper' or cabin=='third ac' or cabin=='second ac' or cabin=='first ac' or cabin=='GENERAL' or cabin=='SLEEPER' or cabin=='THIRD AC' or cabin=='SECOND AC' or cabin=='FIRST AC':
              e=0
       else:
              print("false entry ,pls enter again")
#getting station coordinates
longfstation,latifstation=0,0
with open('stationscoordinates.json','r') as file3:
       data3=json.load(file3)
l=0

for j in range(len(data3["features"])):
       for k in data3["features"][j]["properties"]:
            if k=='code':
                   l=data3["features"][j]["properties"][k]
            if l==fstation:
                  longfstation=data3["features"][j]["geometry"]["coordinates"][0]
                  latifstation=data3["features"][j]["geometry"]["coordinates"][1]
            if l==lstation:
                  longlstation=data3["features"][j]["geometry"]["coordinates"][0]
                  latilstation=data3["features"][j]["geometry"]["coordinates"][1]                         
#calulating distance
distance=haversine(latifstation,longfstation,latilstation,longlstation)
#calculating price
apassengers=[]
g=["side lower","side upper","lower","upper","middle"]
tpassengers=int(input("how many passengers:"))
for r in range(1,tpassengers+1):
      n=input("please enter the name of the passenger:")
      age=input("enter the age of the passenger:")
      if cabin.lower()=='sleeper' or cabin=='2':
              seat=str(random.randint(1,78))
      elif cabin.lower()=='third ac' or cabin=='3':
              seat=str(random.randint(1,72) )        
      elif cabin.lower()=='second ac' or cabin=='4':
              seat=str(random.randint(1,72))
      elif cabin.lower()=='first ac' or cabin=='5':
              seat=str(random.randint(1,24))
      we=random.randint(0,4)
      berth=g[we]        
      apassengers.append({"name":n,"seat":seat,"berth":berth,"age":age})
tdistancefare=0
tprice=0
if cabin.lower()=='general' or cabin=='1':
       tdistancefare=distance*0.35
       tprice=(tdistancefare+15)*tpassengers
elif cabin.lower()=='sleeper' or cabin=='2':
       tdistancefare=distance*0.60
       tprice=(tdistancefare+20)*tpassengers 
elif cabin.lower()=='third ac' or cabin=='3':
       tdistancefare=distance*1.20
       tprice=(tdistancefare+30)*tpassengers    
       gst=0.05*tprice
       tprice=tprice+gst           
elif cabin.lower()=='second ac' or cabin=='4':
       tdistancefare=distance*1.80
       tprice=(tdistancefare+35)*tpassengers
       gst=0.05*tprice
       tprice=tprice+gst  
elif cabin.lower()=='first ac' or cabin=='5':
       tdistancefare=distance*3.00
       tprice=(tdistancefare+40)*tpassengers 
       gst=0.05*tprice
       tprice=tprice+gst 
print("your total amount to be paid:",tprice)

amount_per_ticket = tprice / tpassengers
pdf_name = "ticket.pdf"              
generate_ticket_pdf_multi(
    filename=pdf_name,
    passengers=apassengers,
    train_name=train_name,
    train_no=train_no,
    from_station=fstation,
    to_station=lstation,
    journey_date=gdate,
    cabin=cabin,
    amount_per_ticket=amount_per_ticket,
    total_amount=tprice
)         
sender_email = "deyarnab283@gmail.com"
sender_password = "uxio pwtt cbhy cysl"
receiver_email = input("Enter email in which to send the ticket: ")

send_ticket_email(sender_email, sender_password, receiver_email, pdf_name)
                 
