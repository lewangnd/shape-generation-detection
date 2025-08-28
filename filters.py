import cv2
import numpy as np

def splitting_channels(img):
    b, g, r = cv2.split(img)
    return b, g, r
    
def merging_channels(b, g, r):
    return cv2.merge([b,g,r])
    
#LISSAGE
def averaging_filter(img):
    img = cv2.imread(img)

    kernel = np.ones((3,3),np.float32)/9
    dst = cv2.filter2D(img,-1,kernel)

    cv2.imshow("Original",img)
    cv2.imshow("Averaging",dst)
 
    cv2.waitKey(0) 
    cv2.destroyAllWindows()
    
def medianfilter(data, filter_size):
    temp = []
    indexer = filter_size // 2
    window = [
        (i, j)
        for i in range(-indexer, filter_size-indexer)
        for j in range(-indexer, filter_size-indexer)
    ]
    index = len(window) // 2
    for i in range(len(data)):
        for j in range(len(data[0])):
            data[i][j] = sorted(
                0 if (
                    min(i+a, j+b) < 0
                    or len(data) <= i+a
                    or len(data[0]) <= j+b
                ) else data[i+a][j+b]
                for a, b in window
            )[index]
    return data
    
def HSV_to_RGB(img):
    return cv2.cvtColor(img, cv2.COLOR_HSV2BGR)

def RGB_to_HSV(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    
def median_filter(img, kernel_size=3):
    img = cv2.imread(img)
    hsv = RGB_to_HSV(img)
    h,s,v = splitting_channels(hsv)
    
    _h = medianfilter(h, kernel_size)
    _s = medianfilter(s, kernel_size)
    _v = medianfilter(v, kernel_size)
    
    _hsv = merging_channels(_h,_s,_v)
    
    dst = HSV_to_RGB(_hsv)
    cv2.imshow("Original",img)
    cv2.imshow("Median",dst)
 
    cv2.waitKey(0) 
    cv2.destroyAllWindows()
    

#CONVOLUTION
def gaussian_filter(img):
    img = cv2.imread(img)
    
    kernel_16 = np.array([[1,2,1],[2,4,2],[1,2,1]])/16
    kernel_273 = np.array([[1,4,7,4,1],[4,16,26,16,4],[7,26,41,26,7],[4,16,26,16,4],[1,4,7,4,1]])/273
    dst_16 = cv2.filter2D(img,-1,kernel_16)
    dst_273 = cv2.filter2D(img,-1,kernel_273)

    cv2.imshow("Original",img)
    cv2.imshow("Gaussian_1/16",dst_16)
    cv2.imshow("Gaussian_1/273",dst_273)
 
    cv2.waitKey(0) 
    cv2.destroyAllWindows()
    
    
def laplacian_filter(img):
    img = cv2.imread(img)
    
    kernel = np.array([[0,-1,0],[-1,4,-1],[0,-1,0]])
    dst = cv2.filter2D(img,-1,kernel)

    cv2.imshow("Original",img)
    cv2.imshow("Laplacian",dst)
 
    cv2.waitKey(0) 
    cv2.destroyAllWindows()
    

#MORPHOLOGIQUE
src = None
erosion_size = 0
max_elem = 2
max_kernel_size = 21
title_trackbar_element_shape = 'Element:\n 0: Rect \n 1: Cross \n 2: Ellipse'
title_trackbar_kernel_size = 'Kernel size:\n 2n +1'
title_erosion_window = 'Erosion Demo'
title_dilation_window = 'Dilation Demo'

def mophologic_filter(img):
    global src
    src = cv2.imread(img)
    if src is None:
        print('Could not open or find the image: ', img)
        exit(0)
    cv2.namedWindow(title_erosion_window)
    cv2.createTrackbar(title_trackbar_element_shape, title_erosion_window, 0, max_elem, erosion)
    cv2.createTrackbar(title_trackbar_kernel_size, title_erosion_window, 0, max_kernel_size, erosion)
    cv2.namedWindow(title_dilation_window)
    cv2.createTrackbar(title_trackbar_element_shape, title_dilation_window, 0, max_elem, dilatation)
    cv2.createTrackbar(title_trackbar_kernel_size, title_dilation_window, 0, max_kernel_size, dilatation)
    erosion(0)
    dilatation(0)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


def morph_shape(val):
    if val == 0:
        return cv2.MORPH_RECT
    elif val == 1:
        return cv2.MORPH_CROSS
    elif val == 2:
        return cv2.MORPH_ELLIPSE
        
   
def erosion(val):
    erosion_size = cv2.getTrackbarPos(title_trackbar_kernel_size, title_erosion_window)
    erosion_shape = morph_shape(cv2.getTrackbarPos(title_trackbar_element_shape, title_erosion_window))
    
    element = cv2.getStructuringElement(erosion_shape, (2 * erosion_size + 1, 2 * erosion_size + 1),
                                       (erosion_size, erosion_size))
    
    erosion_dst = cv2.erode(src, element)
    cv2.imshow(title_erosion_window, erosion_dst)
    
    
def dilatation(val):
    dilatation_size = cv2.getTrackbarPos(title_trackbar_kernel_size, title_dilation_window)
    dilation_shape = morph_shape(cv2.getTrackbarPos(title_trackbar_element_shape, title_dilation_window))
    element = cv2.getStructuringElement(dilation_shape, (2 * dilatation_size + 1, 2 * dilatation_size + 1),
                                       (dilatation_size, dilatation_size))
    dilatation_dst = cv2.dilate(src, element)
    cv2.imshow(title_dilation_window, dilatation_dst)