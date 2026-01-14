import PIL.Image

img = PIL.Image.new('RGBA', (16, 16), (0, 0, 0, 0))
img.save('assets/icon.ico', format='ICO', sizes=[(16, 16)])
