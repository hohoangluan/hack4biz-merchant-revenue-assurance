"""Synthetic print captures from the Finora OCR review on 2026-12-20."""
import unicodedata

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SAMPLES = [
    ('A','times.ttf','CTR-0128','01/09/2026','1,25%','15.000','7','ngày làm việc','ngày lập bảng kê','T+2'),
    ('B','arial.ttf','CTR-0716','12/10/2026','0,88%','81.900','15','ngày theo lịch','ngày giao hàng','T+3')]
KINDS = ['scan', 'phone', 'shadow', 'small', 'tilt', 'sideways']

def norm(text):
    return ' '.join(unicodedata.normalize('NFC',text).lower().split())

def sample(parts):
    key,font,code,date,rate,amount,deadline,unit,event,delay=parts
    rows=[
        'PHỤ LỤC HỢP ĐỒNG DỊCH VỤ THU HỘ',
        f'Mã hợp đồng {code}',
        'Điều 1. Phạm vi áp dụng',
        f'Phụ lục có hiệu lực từ ngày {date}.',
        'Bên cung cấp dịch vụ thực hiện đối chiếu theo vận đơn.',
        'Điều 2. Phí dịch vụ',
        f'Phí thu hộ COD là {rate} trên số tiền thu được.',
        f'Phí hoàn hàng mỗi lượt là {amount} đồng.',
        f'Lịch chuyển tiền {delay} ngày làm việc.',
        'Điều 3. Thời hạn khiếu nại',
        f'Khiếu nại trong {deadline} {unit} kể từ {event}.',
        'Hồ sơ gồm mã giao dịch, biên nhận và bảng kê đối soát.',
        'Điều 4. Điều kiện xử lý',
        'Căn cứ tính phạt là giờ bàn giao cho hãng vận chuyển.',
        'Nếu thiếu chứng từ, hai bên cùng xác minh trước khi thanh toán.',
        'Tài liệu giả lập dùng để kiểm thử.'
    ]
    labels={'contract':code,'date':date,'fee_rate':rate,'amount':amount,'payout':delay,
            'deadline':f'{deadline} {unit}','trigger':event,'handover':'giờ bàn giao cho hãng vận chuyển'}
    # Freshly generated benchmark fixture. Approximate an A4 document printed from a text editor.
    w,h=1240,1754
    page=Image.new('L',(w,h),255)
    draw=ImageDraw.Draw(page)
    face=ImageFont.truetype(font,30)
    y=122
    for i,line in enumerate(rows):
        if line.startswith('Điều '): y+=50
        assert draw.textlength(line,font=face)<w-178,line
        draw.text((90,y),line,fill=18,font=face)
        y+=61
    return key,np.array(page),norm(' '.join(rows)),{k:norm(v) for k,v in labels.items()}

def capture(im,kind):
    # Independent synthetic capture profiles. No reference text is exposed to the reader.
    h,w=im.shape
    if kind=='phone':
        src=np.float32([[0,0],[w,0],[w,h],[0,h]])
        dst=np.float32([[105,81],[w-20,4],[w-82,h-80],[4,h-2]])
        im=cv2.warpPerspective(im,cv2.getPerspectiveTransform(src,dst),(w,h),borderValue=246)
    if kind=='shadow':
        x=np.arange(w,dtype=np.float32)/w
        im=(im*(0.39+0.61*x)).astype('uint8')
    if kind=='small':
        im=cv2.resize(im,(620,877),interpolation=cv2.INTER_AREA)
        im=cv2.GaussianBlur(im,(3,3),0.65)
        im=cv2.imdecode(cv2.imencode('.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,45])[1],0)
    if kind=='tilt':
        im=cv2.warpAffine(im,cv2.getRotationMatrix2D((w//2,h//2),3,1),(w,h),borderValue=255)
    if kind=='sideways': im=cv2.rotate(im,cv2.ROTATE_90_CLOCKWISE)
    return im
