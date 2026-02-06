import sqlite3
import struct
from flask import Flask
from flask import render_template
import threading 
import time
import signal
import snap7
import sys
import json


class plcLiveData:
    def __init__(self):
        self.efficiency = 0
        self.capacity = 0
        self.resetDate = ""
        self.executedRecipes = 0
        self.DDU_Pallets = 0
        self.EuroPallets = 0
        self.SourcePallets = 0
        self.TransitPallets = 0

plcDataObj = plcLiveData()
PLC_NotConnected = True
#################################################
##     Prepare DB connection
#################################################
db_con = sqlite3.connect("production_db")
cursor = db_con.cursor()
try:
    cursor.execute("CREATE TABLE movie(title, year, score)")
except Exception as e:
    print(f"Failed to create a new table - {e}")
    
res = cursor.execute("SELECT name FROM sqlite_master")
print(res.fetchone())

app = Flask(__name__)
stopThread = False


##################################################
##           Define routes
##################################################

@app.route("/")
def mainPage():
    return "<p>Hello, World!</p>"

@app.route("/table")
@app.route("/table/<name>")
def tablePage(name=None):
    return render_template('table.html', person=name)


@app.route("/update/liveData")
def getPlcLiveData():
    retString = json.dumps(plcDataObj.__dict__)
    return retString

##################################################
##         PLC Update thread
##################################################
def plcUpdate(client:snap7.Client=None):
    global PLC_NotConnected
    if client is None:  
        print(f'No PLC client provided')
        return
    try:
        res= client.get_connected()
    except Exception as e:
        print(f'PLC connection error')
    if res == True: 
        try:
            data = client.db_read(2, 0, 60)
            plcDataObj.efficiency = round(struct.unpack('>f', data[0:4])[0], 2)  # efficiency
            plcDataObj.capacity = struct.unpack('>i', bytearray(b'\x00\x00') + data[4:6])[0]    # capacity
            plcDataObj.executedRecipes = struct.unpack('>i', bytearray(b'\x00\x00') + data[6:8])[0]    # capacity
            plcDataObj.DDU_Pallets = struct.unpack('>i', bytearray(b'\x00\x00') + data[8:10])[0]    # capacity
            plcDataObj.EuroPallets = struct.unpack('>i', bytearray(b'\x00\x00') + data[10:12])[0]    # capacity
            plcDataObj.SourcePallets = struct.unpack('>i', bytearray(b'\x00\x00') + data[12:14])[0]    # capacity
            plcDataObj.TransitPallets = struct.unpack('>i', bytearray(b'\x00\x00') + data[14:16])[0]    # capacity
            plcDataObj.resetDate = data[18:58].decode('utf-8').rstrip('\x00')  # reset date
            # print(list(data))
            data = client.read_area(snap7.Area.MK, db_number=0,start=0, size=4)
            # print(list(data))

            print(f'PLC update - OK')
            ## implement PLC communication here!
        except Exception as e:
            print(f'Error reading PLC data')
            PLC_NotConnected = True
    pass

def plcThread():
    print(f"Thread started")
    client = snap7.client.Client()
    global PLC_NotConnected
    while True:
        if PLC_NotConnected:
            try:
                client.connect("192.168.0.1", 0, 1)
                PLC_NotConnected = False
            except Exception as e:
                print(f"Failed to connect to PLC")
                client.disconnect()
        else:
            plcUpdate(client=client)
        time.sleep(2)
        if stopThread == True:
            print(f'Thread ended!')
            break

##################################################
##          Run the application
##################################################

def sig_handler(sig, frame):
    global plc_T
    global stopThread
    stopThread = True
    print(f"Application ended!")
    exit()

if __name__=="__main__":
    plc_T = threading.Thread(target = plcThread)
    plc_T.start()

    signal.signal(signal.SIGINT, sig_handler)

    try:
        app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)
    except Exception as e:
        print(f"Fail to run the server - {e}")