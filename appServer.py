# app.py
from fastapi import FastAPI
from pyzkaccess import ZKAccess
import threading
import time
import requests  # to call the other server
import uvicorn
import sys
import os

app = FastAPI()

# Store only the latest VALID event
latest_event = None

# ZKTeco device connection string
connstr = 'protocol=TCP,ipaddress=192.168.1.203,port=4370,timeout=4000,passwd='

# Remote verification server
verification_url = "http://192.168.1.22:8787/api/v1/verifycard"


def poll_zkteco():
    global latest_event
    zk = ZKAccess()
    try:
        print('connecting ....')
        zk.connect(connstr)
    except Exception as e:
        print(" Failed to connect to ZKTeco:", e)
        return

    print(' Connected to ZKTeco device SN:', zk.parameters.serial_number,
          'IP:', zk.parameters.ip_address)

    while True:
        try:
            # Poll all doors
             for event in zk.doors.events.poll(timeout=60):
                    if event.card and event.card != '0':
                        new_event = {
                            "date": event.time.strftime("%Y-%m-%d %H:%M:%S"),
                            "rfidCardNumber": event.card,
                            "doorId": event.door
                        }
                        print(" Card detected:", new_event)

                        try:
                            # Send event to verification server
                            response = requests.post(verification_url, json=new_event, timeout=5)
                            if response.status_code == 200 and response.json().get("result") is True:
                                latest_event = new_event
                                print(" Card accepted:", new_event)
                                # Activate relay of the same door for 5 seconds
                                try:
                                    zk.doors[event.door - 1].relays.switch_on(5)
                                    print(f" Door {event.door} relay activated for 5s")
                                except Exception as re:
                                    print(" Relay activation failed:", re)

                            else:
                                print(" Card rejected, continue polling...")
                        except Exception as e:
                            print(" Verification server error:", e)

        except Exception as e:
            print(" Polling error:", e)
            restart_program()
            time.sleep(2)

        time.sleep(0.5)  # avoid busy loop


# Start polling in background thread


@app.get("/events")
def get_latest_event():
    """
    Returns only the latest VALID event (single object, not a list)
    """
    if latest_event:
        return {"events": latest_event}
    else:
        return {"events": None}


@app.get("/")
def root():
    return {"message": "ZKTeco FastAPI server is running!"}

def restart_program():
    print("Restarting server due to Polling error...")
    os.execv(sys.executable, [sys.executable] + sys.argv)


if __name__ == "__main__":
    thread = threading.Thread(target=poll_zkteco, daemon=True)
    thread.start()
    uvicorn.run("appServer:app", host="0.0.0.0", port=8000, reload=True)