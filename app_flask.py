from flask import Flask, request, jsonify
from controller_lib import NFIDController
import threading
import time

app = Flask(__name__)
controller = NFIDController()
controller.connect()

# Background thread to monitor RTLog and trigger door
card_to_watch = "3913836"
rtlog_thread_running = True

def rtlog_monitor():
    while rtlog_thread_running:
        log_data = controller.get_rt_log()
        if log_data:
            parts = log_data.strip().split(',')
            if len(parts) >= 4:
                card_no = int(parts[2])
                door_id = int(parts[3])
                print(f"Parsed card_no: {card_no}, door_id: {door_id}")
                if card_no > 2:  
                    print('APIII CAAAAAAAAAAAAAAAAALLLLLLLLLLLLL')
                    if card_no == card_to_watch:
                        print(f"Card {card_no} detected, triggering control_device on door {door_id}")
                        controller.control_device(operation_id=1, door_id=door_id)
        time.sleep(1)

@app.route("/open", methods=["POST"])
def open_door():
    door_id = request.json.get("door_id", 1)
    result = controller.control_device(operation_id=1, door_id=door_id)
    return jsonify({"result": result})

@app.route("/status", methods=["GET"])
def status():
    return jsonify({"connected": controller.commpro is not None and controller.hcommpro is not None})

@app.route("/stop_rtlog", methods=["POST"])
def stop_rtlog():
    global rtlog_thread_running
    rtlog_thread_running = False
    return jsonify({"rtlog_monitor": "stopped"})

if __name__ == "__main__":
    # Start RTLog monitor in background
    thread = threading.Thread(target=rtlog_monitor, daemon=True)
    thread.start()
    app.run(host="0.0.0.0", port=5000)
