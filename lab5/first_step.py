# Exercise 1 - Display an image of the camera feed to the screen

#from __future__ import division
import cv2
import threading 
import numpy as np 
import rclpy 
from sensor_msgs.msg import Image 
from cv_bridge import CvBridge, CvBridgeError
from rclpy.node import Node
from sensor_msgs.msg import Image
from rclpy.exceptions import ROSInterruptException
import signal


class colourIdentifier(Node):
    def __init__(self):
        super().__init__('cI')
        self.subscription = self.create_subscription(Image, 'camera/image_raw', self.callback, 10)
        self.bridge = CvBridge()
        self.sensitivity = 20
        # Remember to initialise a CvBridge() and set up a subscriber to the image topic you wish to use
        # We covered which topic to subscribe to should you wish to receive image data

        self.subscription  # prevent unused variable warning
        
    def callback(self, data):
        image = self.bridge.imgmsg_to_cv2(data, "bgr8")
        hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        hsv_green_lower = np.array([60 - self.sensitivity, 100, 100])
        hsv_green_upper = np.array([60 + self.sensitivity, 255, 255])
        hsv_redlow_lower = np.array([0, 100, 100])
        hsv_redlow_upper = np.array([self.sensitivity, 255, 255])
        hsv_redhigh_lower = np.array([180 - self.sensitivity, 100, 100])
        hsv_redhigh_upper = np.array([180, 255, 255])
        hsv_blue_lower = np.array([120 - self.sensitivity, 100, 100])
        hsv_blue_upper = np.array([120 + self.sensitivity, 255, 255])

        green_mask = cv2.inRange(hsv_image, hsv_green_lower, hsv_green_upper)
        redlow_mask = cv2.inRange(hsv_image, hsv_redlow_lower, hsv_redlow_upper)
        redhigh_mask = cv2.inRange(hsv_image, hsv_redhigh_lower, hsv_redhigh_upper)
        blue_mask = cv2.inRange(hsv_image, hsv_blue_lower, hsv_blue_upper)
        
        red_mask = cv2.bitwise_or(redlow_mask, redhigh_mask)
        rg_mask = cv2.bitwise_or(red_mask, green_mask)
        rgb_mask = cv2.bitwise_or(rg_mask, blue_mask)

        filtered_img = cv2.bitwise_and(image, image, mask=rgb_mask)
        
        contours, _ = cv2.findContours(filtered_img, mode=cv2.RETR_TREE, method=cv2.CHAIN_APPROX_SIMPLE)
        c = max(contours, key=cv2.contourArea)
        print(c)
        
        cv2.namedWindow('camera_Feed',cv2.WINDOW_NORMAL) 
        cv2.imshow('camera_Feed',filtered_img)
        cv2.resizeWindow('camera_Feed', 320, 240) 
        cv2.waitKey(3)
        return 

# Create a node of your class in the main and ensure it stays up and running
# handling exceptions and such
def main():

    def signal_handler(sig, frame):
        rclpy.shutdown()
    # Instantiate your class
    # And rclpy.init the entire node
    rclpy.init(args=None)
    cI = colourIdentifier()


    signal.signal(signal.SIGINT, signal_handler)
    thread = threading.Thread(target=rclpy.spin, args=(cI,), daemon=True)
    thread.start()

    

    try:
        while rclpy.ok():
            continue
    except ROSInterruptException:
        pass

    # Remember to destroy all image windows before closing node
    cv2.destroyAllWindows()
    

# Check if the node is executing in the main path
if __name__ == '__main__':
    main()
