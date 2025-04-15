# import the necessary packages
from datetime import datetime
from threading import Thread
import cv2
import time


class WebcamVideoStream:
	def __init__(self, src=(0, ), name="WebcamVideoStream", storeFilePath='./video.avi', width=320, height=240, fps=204, store=1):
		# initialize the video camera stream and read the first frame
		# from the stream
		self.stream = cv2.VideoCapture(src[0], cv2.CAP_V4L2)
		self.stream.set(cv2.CAP_PROP_FRAME_WIDTH, int(width))
		self.set_width = int(self.stream.get(cv2.CAP_PROP_FRAME_WIDTH))
		self.stream.set(cv2.CAP_PROP_FRAME_HEIGHT, int(height))
		self.set_height = int(self.stream.get(cv2.CAP_PROP_FRAME_HEIGHT))
		self.stream.set(cv2.CAP_PROP_FPS, fps)
		self.set_fps = int(self.stream.get(cv2.CAP_PROP_FPS))
		self.writer_fps = fps
		self.acquisition_fourcc = 'MJPG'
		self.stream.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*self.acquisition_fourcc))
		print(f'Camera capturing {self.set_width}x{self.set_height} {self.acquisition_fourcc} at {self.set_fps} FPS ...')

		self.first_frame_timestamp = ''
		self.t1 = time.time()
		self.dt = []

		# initialize the videowriter object
		if store == 1:
			self.writer_fourcc = cv2.VideoWriter_fourcc(*'x264')
			self.videoWriter = cv2.VideoWriter(storeFilePath, self.writer_fourcc, self.writer_fps,
											   (self.set_width, self.set_height))
		elif store == 2:
			self.writer_fourcc = cv2.VideoWriter_fourcc(*'x264')
			self.videoWriter = cv2.VideoWriter(storeFilePath, self.writer_fourcc, self.writer_fps,
											   (store*self.set_width, self.set_height))

		self.grabbed, self.frame = self.stream.read()

		# initialize the thread name
		self.name = name

		# initialize the variable used to indicate if the thread should
		# be stopped
		self.stopped = False

	def start(self):
		# start the thread to read frames from the video stream
		t = Thread(target=self.update, name=self.name, args=())
		t.daemon = True
		t.start()
		return self

	def update(self):
		self.first_frame_timestamp = datetime.now()
		self.t1 = time.time()
		# keep looping infinitely until the thread is stopped
		while True:
			# if the thread indicator variable is set, stop the thread
			if self.stopped:
				self.videoWriter.release()
				self.stream.release()
				return

			# otherwise, read the next frame from the stream
			self.grabbed = self.stream.grab()
			self.dt.append((time.time() - self.t1,))
			self.grabbed, self.frame = self.stream.retrieve(image=self.frame)
			if self.grabbed:
				self.videoWriter.write(self.frame)

	def read(self):
		# return the frame most recently read
		return self.grabbed, self.frame, len(self.dt), self.dt[-1]

	def stop(self):
		# indicate that the thread should be stopped
		self.stopped = True


class WebcamVideoStreamMultiCamera(WebcamVideoStream):
	def __init__(self, src=(0, 1), name="WebcamVideoStream", storeFilePath='./video.avi', width=320, height=240,
				 fps=200):
		# initialize the video camera stream and read the first frame
		# from the stream
		super().__init__(src=(src[0], ), name='Camera1', storeFilePath=storeFilePath,
										width=width, height=height, fps=fps, store=2)
		self.camera2 = WebcamVideoStream(src=(src[1], ), name='Camera2', width=width, height=height, fps=fps, store=0)
		self.frame_combo = cv2.hconcat([self.frame, self.camera2.frame])
		self.grabbed_combo = True

	def update(self):
		self.first_frame_timestamp = datetime.now()
		self.t1 = time.time()
		self.camera2.t1 = time.time()
		# keep looping infinitely until the thread is stopped
		while True:
			# if the thread indicator variable is set, stop the thread
			if self.stopped:
				self.videoWriter.release()
				self.stream.release()
				self.camera2.stream.release()
				return

			# otherwise, read the next frame from the stream
			self.stream.grab()
			self.camera2.stream.grab()
			self.dt.append(time.time() - self.t1)
			self.grabbed, self.frame = self.stream.retrieve(image=self.frame)
			self.camera2.grabbed, self.camera2.frame = self.camera2.stream.retrieve(image=self.camera2.frame)

			if self.grabbed and self.camera2.grabbed:
				self.grabbed_combo = True
				self.frame_combo = cv2.hconcat([self.frame, self.camera2.frame])
				self.videoWriter.write(self.frame_combo)

	def read(self):
		# return the frame most recently read
		return self.grabbed_combo, self.frame_combo, len(self.dt), self.dt[-1]
