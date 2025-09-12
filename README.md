# NFIDController Flask Integration

## DLL Setup

1. **Place the DLL**
   - Copy `plcommpro.dll` to either `C:\Windows\System32` (for 64-bit systems) or `C:\Windows\SysWOW64` (for 32-bit systems).
   - Alternatively, you can keep the DLL in your project folder, but make sure your Python code loads it from the correct path.
   - Refer to your device SDK documentation for the recommended DLL location.

## Python Environment

- Use Python 32-bit if your DLL is 32-bit, or Python 64-bit for a 64-bit DLL.
- Install required packages:
  ```sh
  pip install flask
  ```

## Project Structure

- `controller_lib.py`: Contains the `NFIDController` class for device operations (connect, control, get/set data, etc.).
- `app_flask.py`: Flask server exposing API endpoints and running a background thread to monitor RTLog events.

## Usage

### 1. Device Library

- Import and use `NFIDController` from `controller_lib.py`:
  ```python
  from controller_lib import NFIDController
  controller = NFIDController()
  controller.connect()
  controller.get_device_params()
  controller.control_device(operation_id=1, door_id=1)
  controller.get_rt_log()
  controller.set_device_data(table="user", user_data="Pin=2\tCardNo=14128058\tPassword=1 ")
  controller.get_device_data(table="user")
  controller.deconnect()
  ```

### 2. Running the Flask Server

- Start the server:
  ```sh
  python app_flask.py
  ```
- Endpoints:
  - `POST /open` — Open a door by sending `{ "door_id": 1 }` in JSON.
  - `GET /status` — Check connection status.
  - `POST /stop_rtlog` — Stop the RTLog monitoring thread.

### 3. RTLog Monitoring

- The Flask app starts a background thread that monitors RTLog events.
- When a specific card number is detected, it triggers the door control automatically.
- You can customize the card number to watch in `app_flask.py` (`card_to_watch`).

## Notes

- Make sure the device is powered and connected to the network.
- Check your device SDK documentation for more details on parameter formats and supported operations.
- If you encounter DLL errors, double-check Python/DLL architecture compatibility and DLL location.

## Troubleshooting

- **DLL not found:** Place `plcommpro.dll` in `System32`, `SysWOW64`, or your project folder and use the correct path in your code.
- **WinError 193:** Python and DLL architectures must match (both 32-bit or both 64-bit).
- **Device not responding:** Check network, device power, and parameter formats.

---

For more advanced usage, see the methods in `controller_lib.py` and the API logic in `app_flask.py`.
