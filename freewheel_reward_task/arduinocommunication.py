from serial import Serial
import struct
import numpy as np
from datetime import datetime
import time
from threading import Thread, Lock
from collections import deque


class ArduinoDataStream:
    def __init__(self, trigger_dur=50, serialPort='/dev/ttyACM0',  baudrate=115200,
                 timeout=.1, name='ArduinoDataStream'):
        self.port = serialPort
        self.baudrate = baudrate
        self.timeout = timeout
        self.reset_string = chr(126).encode('ascii')
        self.write_string = chr(5).encode('ascii')
        self.reward_string = chr(18).encode('ascii')
        self.wheel_string = chr(124).encode('ascii')
        self.trigger_dur = trigger_dur
        self.trigger_string = chr(self.trigger_dur).encode('ascii')
        self.byte_array = bytearray()
        self.data = np.zeros((1, 2))
        self.lickdata = np.empty((0, 2))
        self.data_unfiltered = 0
        self.timestamp = 0
        self.struct_format = 'f'  # parsing two unsigned short
        self.t0 = 0
        self.tt = 0
        self.pc_timestamp = ('', '')
        self.stopped = 0
        self.name = name
        self.TT = 0
        self.timestamp_for_alignment = 0
        self.reset_string = chr(126).encode('ascii')
        self.checksum = 0
        self.motion_data_datapoint = 100
        self.motion_data = deque(np.zeros((self.motion_data_datapoint, ), dtype=np.int16))
        self.deque_lock = Lock()
        self.in_trial = 0

        if self.name == 'MotionSensorData':
            self.bytesize = 11
        else:
            self.bytesize = 4

        self.device = Serial(self.port, baudrate=self.baudrate, timeout=self.timeout)
        time.sleep(2)

    def read_data(self):
        # self.device.write(self.read_string)
        self.byte_array = self.device.read(self.bytesize)
        if len(self.byte_array) == self.bytesize:
            self.data = struct.unpack(self.struct_format, self.byte_array)[0]
        else:
            self.data = np.nan
        return self.data

    def calculate_checksum(self, data):
        return sum(data) & 0xFF  # Ensure checksum is in 0-255 range

    def send_trigger(self, t1=0):
        self.device.flush()
        self.device.write(self.trigger_string)
        self.pc_timestamp = (str(datetime.now()), 'SS:' + str(np.float32(time.time() - t1)))
        self.t0 = time.time()
        while True:
            if time.time() - self.t0 >= self.trigger_dur*1e-3:
                break
        return self.pc_timestamp

    def start(self):
        # start the thread to read frames from the video stream
        if self.name == 'LickSensorData':
            t = Thread(target=self.update_lickdata, name=self.name, args=())
        elif self.name == 'MotionSensorData':
            t = Thread(target=self.update_motiondata, name=self.name, args=())
        else:
            t = Thread(target=self.update, name=self.name, args=())
        t.daemon = True
        t.start()
        return self

    def update(self):
        while True:
            if self.stopped:
                return
            self.byte_array = self.device.read(self.bytesize)
            # print(self.byte_array)
            if len(self.byte_array) == self.bytesize:
                self.data_unfiltered = struct.unpack(self.struct_format, self.byte_array)[0]
                self.data_unfiltered = np.float16(struct.unpack(self.struct_format, self.byte_array)[0])
                if np.isfinite(self.data_unfiltered) and 400 > self.data_unfiltered > 250:
                    self.data = self.data_unfiltered

    def update_lickdata(self):
        self.TT = time.time()
        self.timestamp_for_alignment = (str(datetime.now()), str(time.time() - self.TT))
        self.device.flush()
        time.sleep(1)
        while True:
            if self.stopped:
                return
            self.byte_array = self.device.read(self.bytesize)
            ind_start = self.byte_array.find(b'<')
            if ind_start == -1:
                continue
            ind_end = self.byte_array.find(b'>', ind_start)
            if ind_end == -1:
                continue
            self.bytestoread = self.byte_array[ind_start + 1:ind_end]
            # print(self.byte_array, ' : ', self.bytestoread)
            # if len(self.byte_array) == self.bytesize:
                # self.unpacked = struct.unpack(self.struct_format, self.byte_array)
                # if self.unpacked > 1 or np.isclose(self.unpacked, -5.0, rtol=1e-05, atol=1e-08, equal_nan=False):
            # self.data = np.array([[struct.unpack(self.struct_format, self.byte_array)[0], time.time() - self.TT]])
            if len(self.bytestoread) == self.bytesize:
                self.data = np.append(np.array(struct.unpack(self.struct_format, self.bytestoread)), time.time() - self.TT)
                # print(self.data)
                if self.data[0] != 0:
                    self.lickdata = np.concatenate([self.lickdata, np.expand_dims(self.data, axis=0)])
                else:
                    self.device.read(64)
                    time.sleep(1)

    def update_motiondata(self):
        self.TT = time.time()
        self.timestamp_for_alignment = (str(datetime.now()), str(time.time() - self.TT))
        self.device.flush()
        time.sleep(1)
        while True:
            if self.stopped:
                return
            data_with_checksum = self.device.read(self.bytesize*2)
            ind_start = data_with_checksum.find(b'<')
            if ind_start == -1:
                continue
            ind_end =data_with_checksum.find(b'>', ind_start)
            if ind_end == -1:
                continue
            data_with_checksum = data_with_checksum[ind_start + 1:ind_end]
            # print(ind_start, ind_end)
            # print(data_with_checksum[ind_start+1:ind_end])
            # data_with_checksum = self.read_data_with_marker()
            if len(data_with_checksum) == 9:
                received_checksum = data_with_checksum[-1]
                self.byte_array = data_with_checksum[:-1]
                calculated_checksum = self.calculate_checksum(self.byte_array)
                if received_checksum == calculated_checksum:
                    # unpacked_data = struct.unpack('<IhH', data)
                    # print("Received data:", unpacked_data)
                    self.data = np.append(np.array(struct.unpack(self.struct_format, self.byte_array)),
                                          time.time() - self.TT)
                    if not self.deque_lock.locked():
                        self.pop_and_append(self.data[1])
                    self.lickdata = np.concatenate([self.lickdata, np.expand_dims(self.data, axis=0)])

    def stream_data(self):
        return self.data

    def transfer_data(self):
        return self.lickdata, self.timestamp_for_alignment

    def write(self):
        self.device.write(self.write_string)

    def reward(self):
        self.device.write(self.reward_string)

    def wheel(self):
        self.device.write(self.wheel_string)

    def stop(self):
        self.stopped = 1

    # def start_motion_check_thread(self):
    #     # start the thread to read frames from the video stream
    #     t2 = Thread(target=self.motion_check(), name='MotionCheck', args=())
    #     t2.daemon = True
    #     t2.start()
    #     return self
    #
    # def motion_check(self):
    #     datapoints = len(self.motion_data)
    #     t1 = time.time()
    #     while True:
    #         if time.time() - t1 > 5:
    #             t1 = time.time()
    #             with self.deque_lock:
    #                 data_copy = list(self.motion_data)
    #             motion_arr = np.array(data_copy)
    #             if (motion_arr > 0).sum() > datapoints*0.9 and motion_arr.sum() > 600:
    #                 self.reward()

    def pop_and_append(self, newdata):
        with self.deque_lock:
            # Remove the first element
            self.motion_data.popleft()
            # Add a new element to the end
            self.motion_data.append(newdata)



