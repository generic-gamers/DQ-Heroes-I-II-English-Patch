# letters of the manual pages: OCR words whose column runs match the characters one to one
import subprocess,glob,re,os,pickle,numpy as np,cv2,html
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
os.makedirs('ocr',exist_ok=True)
def ocr(f):
    k=f[3:-4]; o=f'ocr/{k}'
    if not os.path.exists(o+'.tsv'):
        im=Image.open(f).convert('RGB').crop((0,0,1920,1080)); im.resize((3840,2160),Image.LANCZOS).save(o+'.png')
        subprocess.run(['tesseract',o+'.png',o,'--psm','3','tsv'],capture_output=True,env={**os.environ,'OMP_THREAD_LIMIT':'1'}); os.remove(o+'.png')
    return k
if __name__=='__main__':
    F=sorted(f for f in glob.glob('en/*.png') if not re.search('5572|8786',f))
    with ThreadPoolExecutor(4) as ex: print(len(list(ex.map(ocr,F))))
