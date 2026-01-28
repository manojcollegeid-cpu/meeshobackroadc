import streamlit as st
from PIL import Image, ImageDraw, ImageOps, ImageFont
import io
import random
import zipfile

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Manoj Pro Brand Tool", layout="centered")

# --- STYLE ---
st.markdown("""
    <style>
    .stButton>button { 
        width: 100%; 
        background-color: #ff4b4b; 
        color: white; 
        font-size: 20px; 
        font-weight: bold;
        padding: 10px;
    }
    </style>
""", unsafe_allow_html=True)

st.title("📸 Ultra Pro Image Generator")
st.write("White Background Remove + Logo Watermark + Random Colors")

# --- SIDEBAR SETTINGS ---
st.sidebar.header("⚙️ Settings")
num_images = st.sidebar.slider("Kitni Photos Chahiye?", 1, 100, 50)
bg_opacity = st.sidebar.slider("Logo Watermark Opacity", 10, 100, 30)
remove_white = st.sidebar.checkbox("White Background Hatana Hai?", value=True)

# --- UPLOAD SECTION ---
col1, col2 = st.columns(2)
with col1:
    uploaded_file = st.file_uploader("1. Product Photo", type=["jpg", "png", "jpeg"])
with col2:
    logo_file = st.file_uploader("2. Brand Logo", type=["png", "jpg", "jpeg"])

special_texts = ["Special Offer!", "Best Seller", "Limited Stock", "New Arrival", "Top Quality"]
emojis = ["(.)", "(*)", "!!", "<3", "[OK]", "^_^", "(Y)"]

# --- FUNCTION: REMOVE WHITE BACKGROUND (Jugaad Method) ---
def make_transparent(img):
    img = img.convert("RGBA")
    datas = img.getdata()
    newData = []
    for item in datas:
        # Agar pixel white (ya light grey) hai, toh transparent kar do
        if item[0] > 220 and item[1] > 220 and item[2] > 220:
            newData.append((255, 255, 255, 0))
        else:
            newData.append(item)
    img.putdata(newData)
    return img

# --- FUNCTION: CREATE WATERMARK BACKGROUND ---
def create_watermark_bg(size, color, logo):
    # 1. Solid Color Background
    bg = Image.new("RGBA", size, color)
    
    if logo:
        # Logo ko chota karke repeat (tile) karna
        logo = logo.convert("RGBA")
        # Opacity kam karna (Halka dikhana)
        logo.putalpha(bg_opacity) 
        
        logo_w = int(size[0] / 4) # Screen width ka 4th hissa
        ratio = logo.height / logo.width
        logo_h = int(logo_w * ratio)
        logo_small = logo.resize((logo_w, logo_h))
        
        # Background par logo chipkana (Tile pattern)
        for y in range(0, size[1], logo_h + 50):
            for x in range(0, size[0], logo_w + 50):
                bg.paste(logo_small, (x, y), logo_small)
                
    return bg

# --- MAIN PROCESSING ---
def process_image(img, index, logo_img=None):
    img = img.convert("RGBA")
    
    # 1. White Background Remove (Agar tick kiya hai)
    if remove_white:
        img = make_transparent(img)
    
    # 2. Random Background Color Chuna
    w, h = img.size
    # Thoda bada canvas banayenge taaki product center mein achha lage
    new_w, new_h = int(w * 1.2), int(h * 1.2)
    
    rand_color = (random.randint(50, 250), random.randint(50, 250), random.randint(50, 250), 255)
    
    # 3. Watermark wala Background banana
    final_bg = create_watermark_bg((new_w, new_h), rand_color, logo_img)
    
    # 4. Product ko Center mein rakhna
    paste_x = (new_w - w) // 2
    paste_y = (new_h - h) // 2
    final_bg.paste(img, (paste_x, paste_y), img)
    
    # 5. Text aur Emojis (Optional)
    draw = ImageDraw.Draw(final_bg)
    try:
        font = ImageFont.truetype("arial.ttf", 40)
    except:
        font = ImageFont.load_default()

    if index <= (num_images * 0.30):
        text = random.choice(special_texts)
        draw.text((new_w//3, new_h - 80), text, fill=(255, 255, 255), font=font)
        
    draw.text((new_w - 80, 50), random.choice(emojis), fill=(255, 255, 0), font=font)
    
    return final_bg.convert("RGB")

# --- APP RUN ---
if uploaded_file:
    original = Image.open(uploaded_file)
    
    logo_image = None
    if logo_file:
        logo_image = Image.open(logo_file)
        st.sidebar.image(logo_image, width=100, caption="Logo Loaded")

    st.image(original, caption="Original Product", width=300)
    
    if st.button("🚀 JAADU SHURU KAREIN"):
        prog_bar = st.progress(0)
        zip_buf = io.BytesIO()
        
        with zipfile.ZipFile(zip_buf, "w") as zf:
            for i in range(1, num_images + 1):
                new_img = process_image(original.copy(), i, logo_image)
                
                img_byte = io.BytesIO()
                new_img.save(img_byte, format='JPEG', quality=95)
                zf.writestr(f"brand_pro_{i}.jpg", img_byte.getvalue())
                
                prog_bar.progress(i / num_images)
                
        st.success(f"✅ {num_images} Designs Taiyaar!")
        st.download_button("📥 DOWNLOAD ZIP", data=zip_buf.getvalue(), file_name="pro_images.zip", mime="application/zip")