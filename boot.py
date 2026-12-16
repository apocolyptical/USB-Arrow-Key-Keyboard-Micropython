import machine

LED = machine.Pin('LED', machine.Pin.OUT)
button1 = machine.Pin(12, machine.Pin.IN)
button2 = machine.Pin(13, machine.Pin.IN)
button3 = machine.Pin(14, machine.Pin.IN)
button4 = machine.Pin(15, machine.Pin.IN)

key1 = 1
key2 = 2
key3 = 4
key4 = 8

keyCount = -1
somethingChanged = True
reportID = b'\x01'
keyH = b'\x01'
keyE = b'\x02'
keyL = b'\x04'
keyO = b'\x08'
keyW = b'\x10'
keyR = b'\x20'
keyD = b'\x40'
keySpace = b'\x80'

# VID and PID of the USB device.
VID = 0x1008
PID = 0x0008

# USB endpoints used by the device.
EP_IN = 0x81
EP_OUT = 0x82

# USB device descriptor.
_desc_dev = bytes(
    [
        0x12,  # bLength
        0x01,  # bDescriptorType: Device
        0x00,
        0x02,  # USB version: 2.00
        0x00,  # bDeviceClass: vendor
        0x00,  # bDeviceSubClass
        0x00,  # bDeviceProtocol
        0x40,  # bMaxPacketSize
        VID & 0xFF,
        VID >> 8 & 0xFF,  # VID
        PID & 0xFF,
        PID >> 8 & 0xFF,  # PID
        0x00,
        0x01,  # bcdDevice: 1.00
        0x01,  # iManufacturer
        0x02,  # iProduct
        0x00,  # iSerialNumber
        0x01,  # bNumConfigurations: 1
    ]
)

# USB configuration descriptor.
_desc_cfg = bytes(
    [
        # Configuration Descriptor.
        0x09,  # bLength
        0x02,  # bDescriptorType: configuration
        0x29,
        0x00,  # wTotalLength: 34
        0x01,  # bNumInterfaces
        0x01,  # bConfigurationValue
        0x00,  # iConfiguration
        0x80,  # bmAttributes
        0x96,  # bMaxPower

        # Interface Descriptor.
        0x09,  # bLength
        0x04,  # bDescriptorType: interface
        0x00,  # bInterfaceNumber
        0x00,  # bAlternateSetting
        0x02,  # bNumEndpoints
        0x03,  # bInterfaceClass
        0x00,  # bInterfaceSubClass
        0x01,  # bInterfaceProtocol
        0x00,  # iInterface

        # HID Descriptor
        0x09, # bLength
        0x21, # bDescriptor Type: HID
        0x11,
        0x01, # bcdHID
        0x00, # bCountryCode
        0x01, # bNumDescriptors
        0x22, # bDescriptorType
        0x25, # wDescriptorLength
        0x00,

        # Endpoint IN1.
        0x07,  # bLength
        0x05,  # bDescriptorType: endpoint
        EP_IN,  # bEndpointAddress
        0x03,  # bmAttributes: interrupt
        0x40,
        0x00,  # wMaxPacketSize
        0x0A,  # bInterval

        # Endpoint OUT1.
        0x07,  # bLength
        0x05,  # bDescriptorType: endpoint
        EP_OUT,  # bEndpointAddress
        0x03,  # bmAttributes: bulk
        0x40,
        0x00,  # wMaxPacketSize
        0x0A,  # bInterval

    ]
)

# USB strings.
_desc_strs = {
    0x01: b"Me",
    0x02: b"USB Keyboard",
    0x13: b"E0C912D24340",
}

report_desc = bytes([
    0x05, 0x01,    # UsagePage(Generic Desktop[0x0001])
    0x09, 0x06,    # UsageId(Keyboard[0x0006])
    0xA1, 0x01,    # Collection(Application)
    0x85, 0x01,    #     ReportId(1)
    0x05, 0x07,    #     UsagePage(Keyboard/Keypad[0x0007])
    0x09, 0x50,    #     UsageId(Keyboard Left Arrow[0x0050])
    0x09, 0x52,    #     UsageId(Keyboard Up Arrow[0x0052])
    0x09, 0x51,    #     UsageId(Keyboard Down Arrow[0x0051])
    0x09, 0x4F,    #     UsageId(Keyboard Right Arrow[0x004F])
    0x09, 0x1A,    #     UsageId(Keyboard W[0x001A])
    0x09, 0x15,    #     UsageId(Keyboard R[0x0015])
    0x09, 0x07,    #     UsageId(Keyboard D[0x0007])
    0x09, 0x2C,    #     UsageId(Keyboard Spacebar[0x002C])
    0x15, 0x00,    #     LogicalMinimum(0)
    0x25, 0x01,    #     LogicalMaximum(1)
    0x95, 0x08,    #     ReportCount(8)
    0x75, 0x01,    #     ReportSize(1)
    0x81, 0x02,    #     Input(Data, Variable, Absolute, NoWrap, Linear, PreferredState, NoNullPosition, BitField)
    0xC0,          # EndCollection()

])

def getKeysPressed():
    byte = 0

    if button1.value() == 0:
        byte += key1

    if button2.value() == 0:
        byte += key2
        LED.value(1)

    if button3.value() == 0:
        byte += key3

    if button4.value() == 0:
        byte += key4

    return bytes([byte])
    

# USB callback for when our custom USB interface is opened by the host.
def _open_itf_cb(interface_desc_view):
    print("_open_itf_cb", bytes(interface_desc_view))
    # Prepare to receive first data packet on the OUT endpoint.
    usbd.submit_xfer(EP_OUT, usbd_buf)

# USB callback for when a data transfer (IN or OUT) has completed.
def _xfer_cb(ep_addr, result, xferred_bytes):
    global keyCount

    print("_xfer_cb", ep_addr, result, xferred_bytes)
        # Host got our data, prepare to receive the next data packet.
    

    usbd_buf = b''
    usbd_buf += reportID
    usbd_buf += getKeysPressed()
    usbd.submit_xfer(EP_IN, usbd_buf)
    

def _control_xfer_cb(stage, memview):
    global LED

    mem = bytes(memview)

    if mem[1] == 0x06 and stage == 1: # get descriptor

        if mem[3] == 0x21 or mem[3] == 0x01: # Get HID descriptor
            return _desc_dev

        elif mem[3] == 0x22: # get report descriptor
            return report_desc

    elif mem[1] != 0x06 and stage != 1:
        usbd.submit_xfer(EP_IN, b'\x01')

    return True

# USB data buffer, for IN and OUT transfers.
usbd_buf = bytearray(2)

# Switch the USB device to our custom USB driver.
usbd = machine.USBDevice()
usbd.builtin_driver = usbd.BUILTIN_NONE
usbd.config(
    desc_dev=_desc_dev,
    desc_cfg=_desc_cfg,
    desc_strs=_desc_strs,
    open_itf_cb=_open_itf_cb,
    xfer_cb=_xfer_cb,
    control_xfer_cb=_control_xfer_cb,
)
usbd.active(1)