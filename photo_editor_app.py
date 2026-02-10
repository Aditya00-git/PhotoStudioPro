import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageEnhance, ImageTk
from rembg import remove
from PIL import ImageOps, ImageFilter
from PIL import ImageEnhance
import numpy as np
import cv2
import numpy as np
from PIL import Image

import os
os.environ["U2NET_HOME"] = os.path.join(os.path.dirname(__file__), "models")

img = None
processed = None
#     return Image.fromarray(sr)
def add_white_bg(im):

    if im.mode == "RGBA":
        bg = Image.new("RGB", im.size, "white")
        bg.paste(im, mask=im.split()[3])
        return bg

    return im
def enhance_photo(im):

    if im.mode != "RGB":
        im = im.convert("RGB")

    # small brightness
    im = ImageEnhance.Brightness(im).enhance(1.10)

    # small contrast
    im = ImageEnhance.Contrast(im).enhance(1.15)

    # very light sharpen only
    im = im.filter(ImageFilter.UnsharpMask(
        radius=1,
        percent=80,
        threshold=5
    ))
    return im
def pro_color_correct(im):
    if im.mode != "RGB":
        im = im.convert("RGB")

    # 1️⃣ Auto contrast (spread tones)
    im = ImageOps.autocontrast(im, cutoff=1)

    arr = np.array(im).astype(np.float32) / 255.0

    # 2️⃣ Exposure (shadow lift)
    gamma = 0.92   # exposure 0.08 approx
    arr = np.power(arr, gamma)

    # 3️⃣ White balance (remove red tint)
    arr[:, :, 0] *= 0.97   # reduce red slightly
    arr[:, :, 2] *= 1.04   # add cool tone

    arr = (arr * 255).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(arr)
    im = ImageEnhance.Brightness(im).enhance(1.2)

    # 5️⃣ Contrast (0.3)
    im = ImageEnhance.Contrast(im).enhance(0.9)

    # 6️⃣ Saturation (0.2)
    im = ImageEnhance.Color(im).enhance(1.20)

    # 7️⃣ Sharpness (studio clarity)
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=3))

    return im



# -------------------------
# Preview function
# -------------------------
def show_preview(image):
    preview = image.copy()
    preview.thumbnail((300, 300))

    tk_img = ImageTk.PhotoImage(preview)
    preview_label.config(image=tk_img)
    preview_label.image = tk_img


# -------------------------
# Upload
# -------------------------
def upload():
    global img

    path = filedialog.askopenfilename(
        filetypes=[("Images", "*.jpg *.png *.jpeg")]
    )

    if path:
        img = Image.open(path).convert("RGBA")
        show_preview(img)


# -------------------------
# Passport crop 2x2
# -------------------------
def passport_crop(im):
    w, h = im.size
    size = min(w, h)

    left = (w - size) // 2
    top = (h - size) // 2

    im = im.crop((left, top, left + size, top + size))

    # 2x2 inch @ 300dpi → 600x600
    im = im.resize((600, 600))

    return im


# -------------------------
# Make 8 photo sheet
# -------------------------
# -------------------------
# Make 5 photo strip (horizontal)
# -------------------------
def make_strip(photo):

    PHOTO_W = 405   # 1.35 inch
    PHOTO_H = 450   # 1.5 inch
    GAP = 60        # 5mm

    photo = photo.resize((PHOTO_W, PHOTO_H))

    strip_w = (PHOTO_W * 5) + (GAP * 4) + 40
    strip_h = PHOTO_H + 40

    strip = Image.new("RGB", (strip_w, strip_h), "white")

    x = 20
    y = 20

    for i in range(5):

        bordered = Image.new("RGB", (PHOTO_W+4, PHOTO_H+4), "black")
        bordered.paste(photo.convert("RGB"), (2, 2))

        strip.paste(bordered, (x, y))

        x += PHOTO_W + GAP

    return strip



# -------------------------
# Process image
# -------------------------
def process():

    global img, processed

    if img is None:
        messagebox.showerror("Error", "Upload image first")
        return

    processed = img.copy()

    if bg_var.get():
        processed = remove(processed)
        processed = add_white_bg(processed)

    # if ai_var.get():
    #     processed = ai_enhance(processed)

    if enhance_var.get():
        processed = enhance_photo(processed)




    if color_var.get():
        processed = pro_color_correct(processed)


    if passport_var.get():
        processed = passport_crop(processed)

    if strip_var.get():
        small = passport_crop(processed)
        processed = make_strip(small)


    show_preview(processed)
    messagebox.showinfo("Done", "Processing finished")


# -------------------------
# Save
# -------------------------
def save():
    global processed

    if processed is None:
        messagebox.showerror("Error", "Process image first")
        return

    path = filedialog.asksaveasfilename(defaultextension=".png")

    if path:
        processed.save(path, dpi=(300, 300))
        messagebox.showinfo("Saved", "Image saved")


# -------------------------
# GUI
# -------------------------
root = tk.Tk()
root.title("Shop Photo Editor Pro")
root.geometry("450x600")

bg_var = tk.BooleanVar()
enhance_var = tk.BooleanVar()
ai_var = tk.BooleanVar()
color_var = tk.BooleanVar()
passport_var = tk.BooleanVar()
strip_var = tk.BooleanVar()


tk.Button(root, text="Upload Photo", command=upload).pack(pady=10)

tk.Checkbutton(root, text="Remove Background", variable=bg_var).pack()
tk.Checkbutton(root, text="Enhance Image", variable=enhance_var).pack()
tk.Checkbutton(root, text="AI Enhance (Fix Blur)", variable=ai_var).pack()

tk.Checkbutton(root, text="Color Correction", variable=color_var).pack()
tk.Checkbutton(root, text="Passport 2x2 Crop", variable=passport_var).pack()
tk.Checkbutton(root, text="5 Photo Strip (1.35x1.5 inch)", variable=strip_var).pack()
tk.Button(root, text="Process", command=process).pack(pady=10)
tk.Button(root, text="Save Image", command=save).pack()

preview_label = tk.Label(root)
preview_label.pack(pady=10)

root.mainloop()
