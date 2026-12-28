"""Standard QR code using ReportLab's encoder with a four-module quiet zone."""
from urllib.parse import urlsplit
from PIL import Image, ImageDraw
from reportlab.graphics.barcode.qrencoder import QRCode, QRErrorCorrectLevel
from .canvas import Layer, int_value

def qr_layer(url,x,y,size=160):
    if not isinstance(url,str) or len(url)>1024:
        raise ValueError("Invalid or excessively long URL")
    u=urlsplit(url)
    if u.scheme not in ("https","http") or not u.hostname:
        raise ValueError("Provide an HTTP/HTTPS URL")
    qr=QRCode(None,QRErrorCorrectLevel.M)
    qr.addData(url);qr.make()
    matrix=qr.modules
    n=len(matrix)+8
    size=int_value(size,"size",n,4096)
    step=size//n
    # Center the matrix and maintain a white margin of at least four modules.
    off=(size-step*n)//2+4*step
    img=Image.new("RGBA",(size,size),(255,255,255,255));d=ImageDraw.Draw(img)
    for row,line in enumerate(matrix):
        for col,dark in enumerate(line):
            if dark:
                xx=off+col*step;yy=off+row*step
                d.rectangle((xx,yy,xx+step-1,yy+step-1),fill=(0,0,0,255))
    return Layer(img,x,y,"qrcode","qrcode",properties={"url":url,"modules":len(matrix),"module_px":step})
