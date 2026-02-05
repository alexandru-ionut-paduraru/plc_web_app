from flask import Flask
from flask import render_template
import threading 
import time
import signal
import sys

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
##################################################
##         PLC Update thread
##################################################
def plcUpdate():
    print(f'PLC update')
    ## implement PLC communication here!
    pass

def plcThread():
    print(f"Thread started")
    while True:
        plcUpdate()
        time.sleep(1)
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