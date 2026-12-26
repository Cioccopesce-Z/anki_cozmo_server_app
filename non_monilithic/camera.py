from PIL import Image


#camera function------------------------------------------------------

#camera definitions are: 14fps 320*240
#tobot can display 128*32

LATEST_IMAGE_SEEN = None


def make_an_image_displayable(im):
    im = im.resize((68, 17))
    # Convert to binary image.
    im = im.convert('1')
    # Mirror the image.
    im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    # Construct a 128x32 image that the robot can display.
    im2 = Image.new("1", (128, 32))
    im2.paste(im, (30, 7))
    return im2