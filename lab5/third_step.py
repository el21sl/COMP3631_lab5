import threading
import sys, time
import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, Vector3
from sensor_msgs.msg import Image
from cv_bridge import CvBridge, CvBridgeError
from rclpy.exceptions import ROSInterruptException
import signal



class colourIdentifier(Node):
    def __init__(self):
        super().__init__('cI')
        # Initialise any flags that signal a colour has been detected (default to false)

        # Initialise the value you wish to use for sensitivity in the colour detection (10 should be enough)

        # Remember to initialise a CvBridge() and set up a subscriber to the image topic you wish to use
        # We covered which topic to subscribe to should you wish to receive image data
        self.bridge = CvBridge()
        self.subscription = self.create_subscription(Image, '/camera/image_raw', self.callback, 10)
        self.sensitivity = 20
        self.subscription  # prevent unused variable warning
        
        
        



    def callback(self, data):


        # Convert the received image into a opencv image
        image = self.bridge.imgmsg_to_cv2(data, 'bgr8')
        
        cv2.namedWindow('camera_Feed',cv2.WINDOW_NORMAL)
        cv2.imshow('camera_Feed', image)
        cv2.resizeWindow('camera_Feed',320,240)
        cv2.waitKey(3)

        # But remember that you should always wrap a call to this conversion method in an exception handler

        # Set the upper and lower bounds for the colour you wish to identify - green
        hsv_green_lower = np.array([60 - self.sensitivity, 100, 100])
        hsv_green_upper = np.array([60 + self.sensitivity, 255, 255])
        hsv_blue_lower = np.array([120 - self.sensitivity, 100, 100])
        hsv_blue_upper = np.array([120 + self.sensitivity, 255, 255])
        hsv_redlow_lower = np.array([0, 100, 100])
        hsv_redlow_upper = np.array([self.sensitivity, 255, 255])
        hsv_redhigh_lower = np.array([180 - self.sensitivity, 100, 100])
        hsv_redhigh_upper = np.array([180, 255, 255])
        # Convert the rgb image into a hsv image
        hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        # Filter out everything but a particular colour using the cv2.inRange() method
        green_mask = cv2.inRange(hsv_image, hsv_green_lower, hsv_green_upper)
        blue_mask = cv2.inRange(hsv_image, hsv_blue_lower, hsv_blue_upper)
        redlow_mask = cv2.inRange(hsv_image, hsv_redlow_lower, hsv_redlow_upper)
        redhigh_mask = cv2.inRange(hsv_image, hsv_redhigh_lower, hsv_redhigh_upper)
        red_mask = cv2.bitwise_or(redlow_mask, redhigh_mask)
        masks = [red_mask, green_mask, blue_mask]
        # # Apply the mask to the original image using the cv2.bitwise_and() method
        # filtered_img = cv2.bitwise_and(image, image, mask = green_mask) 

        def get_largest_contour(masks):
            largest_contour = None
            largest_contour_area = None
            for i, masks in enumerate(masks):
                # Calculate contours for each mask
                contours, _ = cv2.findContours(masks[i], mode = cv2.RETR_LIST, method = cv2.CHAIN_APPROX_SIMPLE)
                # if a contour can be found, find the largest one for each mask
                if contours:
                    c = max(contours, key=cv2.contourArea)
                    c_area = cv2.contourArea(c)
                    # if first contour, set it to largest
                    if largest_contour == None:
                        largest_contour = i
                        largest_contour_area = c_area
                    # if larger than previous largest then set new index and area
                    elif c_area > largest_contour_area:
                        largest_contour = i
                        largest_contour_area = c_area
            return [largest_contour, largest_contour_area]
        
        rgb_largest_contour = get_largest_contour(masks)
        print("mask: ", rgb_largest_contour[0], " area: ", rgb_largest_contour[1], "\n")
                
                
        
       
        # def largest_colour():
        #     red_area = largest_contour(red_mask)[1]
        #     green_area = largest_contour(green_mask)[1]
        #     blue_area = largest_contour(blue_mask)[1]
        #     colour_areas = {}
        #     colour_areas["red"] = red_area
        #     colour_areas["green"] = green_area
        #     colour_areas["blue"] = blue_area
        #     return max(colour_areas, key=colour_areas.get), 
        
        # print(largest_colour())
        

        #Show the resultant images you have created. You can show all of them or just the end result if you wish to.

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
