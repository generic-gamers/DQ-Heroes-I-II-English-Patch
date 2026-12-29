from cls2 import *
S=Image.new('RGB',(1760,(len(I)//40+1)*40),(90,90,200))
for i,(k,d,*_) in enumerate(I): S.paste(Image.open(f'en/{k}.png').convert('RGB').crop((d[2]-4,d[3]-4,d[2]+d[4]+4,d[3]+d[5]+4)),(i%40*44,i//40*40))
S.save('i.png'); print(S.size)
