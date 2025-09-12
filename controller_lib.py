import time
from ctypes import windll, create_string_buffer

class NFIDController:
    def __init__(self, ip="192.168.1.203", port=4370, timeout=4000, passwd=""):
        self.params = f"protocol=TCP,ipaddress={ip},port={port},timeout={timeout},passwd={passwd}"
        self.commpro = None
        self.hcommpro = None

    def connect(self):
        try:
            self.commpro = windll.LoadLibrary("plcommpro.dll")
            constr = create_string_buffer(self.params.encode())
            self.hcommpro = self.commpro.Connect(constr)
            print("DLL Loaded:", self.commpro is not None)
            print("Connection Handle:", self.hcommpro)
            return self.commpro, self.hcommpro
        except Exception as e:
            print("Error:", e)
            return None, None

    def deconnect(self):
        try:
            ret = self.commpro.Disconnect(self.hcommpro)
            print("Deconnected:", ret == 0)
            return ret == 0
        except Exception as e:
            print("Deconnect error:", e)
            return False

    def get_device_params(self):
        try:
            buffer = create_string_buffer(2048)
            items = "DeviceID,Door1SensorType,Door1Drivertime,Door1Intertime"
            p_items = create_string_buffer(items.encode())
            ret = self.commpro.GetDeviceParam(self.hcommpro, buffer, 256, p_items)
            print("GetDeviceParam result:", ret)
            print("Params:", buffer.value.decode(errors="ignore"))
            return ret, buffer.value.decode(errors="ignore")
        except Exception as e:
            print("GetDeviceParam error:", e)
            return None, None

    def set_device_params(self, items=None):
        try:
            if items is None:
                items = "DeviceID=1,Door1SensorType=2,Door1Drivertime=6,Door1Intertime=3"
            p_items = create_string_buffer(items.encode())
            ret = self.commpro.SetDeviceParam(self.hcommpro, p_items)
            print("SetDeviceParam result:", ret)
            return ret
        except Exception as e:
            print("SetDeviceParam error:", e)
            return None

    def set_device_data(self, table="userauthorize", user_data=""):
        try:
            p_table = create_string_buffer(table.encode())
            print("hjuuhjh", p_table.value)
            str_buf = create_string_buffer(user_data.encode())
            print('tgy', str_buf.value)
            ret = self.commpro.SetDeviceData(self.hcommpro, p_table, str_buf)
            print("SetDeviceData result:", ret)
            return ret
        except Exception as e:
            print("SetDeviceData error:", e)
            return None

    def get_device_data(self, table="user", fieldname="*", filter_str="", options=""):
        try:
            buf = create_string_buffer(4*1024*1024)
            query_table = create_string_buffer(table.encode())
            query_fieldname = create_string_buffer(fieldname.encode())
            query_filter = create_string_buffer(filter_str.encode())
            query_options = create_string_buffer(options.encode())
            ret = self.commpro.GetDeviceData(self.hcommpro, buf, 4*1024*1024, query_table, query_fieldname, query_filter, query_options)
            print("GetDeviceData result:", ret)
            print("Data:", buf.value.decode(errors="ignore"))
            return ret, buf.value.decode(errors="ignore")
        except Exception as e:
            print("GetDeviceData error:", e)
            return None, None

    def control_device(self, operation_id=1, door_id=2, index=1, state=5, delay=0):
        try:
            ret = self.commpro.ControlDevice(self.hcommpro, operation_id, door_id, index, state, delay, b"")
            print("ControlDevice  :", ret)
            return ret
        except Exception as e:
            print("ControlDevice error:", e)
            return None

    def get_rt_log(self):
        try:
            rt_log = create_string_buffer(256)
            ret = self.commpro.GetRTLog(self.hcommpro, rt_log, 256)
            log_data = rt_log.value.decode(errors="ignore")
            print("GetRTLog result:", ret)
            print("RTLog Data:", log_data)
            return log_data
        except Exception as e:
            print("GetRTLog error:", e)
            return None

    def delete_device_data(self, table="user", data="Pin=10"):
        """
        Delete data from the device table.
        Example: delete_device_data(table="user", data="Pin=2")
        """
        try:
            p_table = create_string_buffer(table.encode())
            p_data = create_string_buffer(data.encode())
            ret = self.commpro.DeleteDeviceData(self.hcommpro, p_table, p_data, b"")
            print("DeleteDeviceData result:", ret)
            return ret
        except Exception as e:
            print("DeleteDeviceData error:", e)
            return None

if __name__ == "__main__":
    controller = NFIDController()
    controller.connect()
    if controller.commpro and controller.hcommpro:
        # print("\n--- Testing set_device_data ---")
        # controller.set_device_data(table="user", user_data="Pin=10\tCardNo=0003913836\tStartTime=20230811\tEndTime=20280411")
        # controller.set_device_data(table="userauthorize", user_data="Pin=10\tAuthorizeTimezoneId=1\tAuthorizeDoorId=3")

        # print("\n--- Testing delete_device_data ---")
        # controller.delete_device_data()

        # print("\n--- Testing get_device_data ---")
        # controller.get_device_data()
        # print("\n---==userauthorize==---")
        # controller.get_device_data('userauthorize')

        print("\n--- Testing get_device_params ---")
        controller.get_device_params()
        # print("\n--- ZIKITI ---")
        # controller.control_device()
        # print("\n--- Testing get_rt_log in loop ---")
        # while True:
        #     log_data = controller.get_rt_log()
        #     if log_data:
        #         parts = log_data.strip().split(',')
        #         if len(parts) >= 4:
        #             card_no = parts[2]
        #             door_id = int(parts[3])
        #             print(f"Parsed card_no: {card_no}, door_id: {door_id}")
        #             if card_no == "391111153413836":
        #                 print(f"Card {card_no} detected, triggering control_device on door {door_id}")
        #                 controller.control_device(operation_id=1, door_id=door_id)
        #     time.sleep(1)
        # print("\n--- Testing deconnect ---")
        # controller.deconnect()
