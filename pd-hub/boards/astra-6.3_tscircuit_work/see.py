from PIL import Image
import sys
Image.MAX_IMAGE_PIXELS=None
for n in sys.argv[1:]:
 a=Image.open('dist/index/'+n+'.png');print(a.size);a.thumbnail((1024,800));a.save('work/'+n+'.png')
