import os
import secrets
from PIL import Image
import qrcode
from flask import current_app, url_for
from datetime import datetime

def save_picture(form_picture, folder='profiles'):
    random_hex = secrets.token_hex(8)
    _, f_ext = os.path.splitext(form_picture.filename)
    picture_fn = random_hex + f_ext
    picture_path = os.path.join(current_app.root_path, 'static/uploads', folder, picture_fn)
    
    output_size = (125, 125)
    i = Image.open(form_picture)
    i.thumbnail(output_size)
    i.save(picture_path)
    
    return picture_fn

def save_document(form_document, folder='grades'):
    try:
        # Check file size (5MB limit)
        form_document.seek(0, os.SEEK_END)
        size = form_document.tell()
        form_document.seek(0)
        max_size = 5 * 1024 * 1024  # 5MB
        
        if size > max_size:
            raise ValueError(f'File size exceeds {max_size/1024/1024}MB limit')
        
        # Check file extension
        _, f_ext = os.path.splitext(form_document.filename)
        allowed_exts = ['.pdf', '.jpg', '.jpeg', '.png']
        if f_ext.lower() not in allowed_exts:
            raise ValueError('Invalid file type. Allowed types: PDF, JPG, PNG')
        
        # Generate unique filename
        random_hex = secrets.token_hex(8)
        document_fn = random_hex + f_ext
        document_path = os.path.join(current_app.root_path, 'static/uploads', folder, document_fn)
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(document_path), exist_ok=True)
        
        form_document.save(document_path)
        return document_fn
        
    except Exception as e:
        print(f"Error saving document: {str(e)}")
        return None

def save_message_image(form_image, folder='messages'):
    try:
        # Check file size (5MB limit)
        form_image.seek(0, os.SEEK_END)
        size = form_image.tell()
        form_image.seek(0)
        max_size = 5 * 1024 * 1024  # 5MB
        
        if size > max_size:
            raise ValueError(f'File size exceeds {max_size/1024/1024}MB limit')
        
        # Generate unique filename
        random_hex = secrets.token_hex(8)
        _, f_ext = os.path.splitext(form_image.filename)
        
        # Check file extension
        allowed_exts = ['.jpg', '.jpeg', '.png', '.gif']
        if f_ext.lower() not in allowed_exts:
            raise ValueError('Invalid file type. Allowed types: JPG, PNG, GIF')
        
        image_fn = random_hex + f_ext
        image_path = os.path.join(current_app.root_path, 'static/uploads', folder, image_fn)
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(image_path), exist_ok=True)
        
        # Open and process image
        i = Image.open(form_image)
        
        # Convert to RGB if needed
        if i.mode in ('RGBA', 'LA'):
            background = Image.new('RGB', i.size, (255, 255, 255))
            background.paste(i, mask=i.split()[-1])
            i = background
        
        # Resize to max dimensions
        i.thumbnail((800, 800))  # Resize to max 800px
        
        # Save optimized image
        i.save(image_path, quality=85, optimize=True)
        
        return image_fn
        
    except Exception as e:
        print(f"Error saving message image: {str(e)}")
        return None

def calculate_age(birthday):
    today = datetime.today()
    return today.year - birthday.year - ((today.month, today.day) < (birthday.month, birthday.day))

def generate_qr_code(user_id, username):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    
    qr_data = f"SCHOLAR:{user_id}:{username}"
    qr.add_data(qr_data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    qr_filename = f"qr_{user_id}_{secrets.token_hex(4)}.png"
    qr_path = os.path.join(current_app.root_path, 'static/qrcodes', qr_filename)
    img.save(qr_path)
    
    return qr_filename
