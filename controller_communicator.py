from pyzkaccess import ZKAccess

connstr = 'protocol=TCP,ipaddress=192.168.1.203,port=4370,timeout=4000,passwd='
zk = ZKAccess(connstr=connstr)
print('Device SN:', zk.parameters.serial_number, 'IP:', zk.parameters.ip_address)

# Turn on relays in "lock" group for 5 seconds
# Switch on both relays on door 1
zk.doors[0].relays.switch_on(5) # 0 Out 1 In
# Wait for any card will appear on reader of Door 1
card = None
while True:
    for door1_event in zk.doors[0].events.poll(timeout=60):
        print(door1_event)
        print(door1_event.card)
        if door1_event.card and door1_event.card != '0':
            print('Got card #', door1_event.card)
            card = door1_event.card



# After that restart a device
zk.restart()
zk.disconnect()