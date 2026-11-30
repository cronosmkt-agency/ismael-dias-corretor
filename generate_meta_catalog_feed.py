import json
import csv
import re
import os
import shutil

TOP_10_SKUS = [
    '400827', '396909', '405240', '272455', '272861',
    '396515', '405295', '352715', '400602', '308827'
]

with open('src/data/all_properties.json', 'r', encoding='utf-8') as f:
    props = json.load(f)

def format_price_br(price):
    if not price:
        return "Consulte"
    return f"{price:,.2f}".replace(',', 'v').replace('.', ',').replace('v', '.')

def build_whatsapp_description(p):
    name = p.get('name', '').strip()
    bairro = p.get('bairro', 'Teresópolis').strip()
    price = p.get('price', 0)
    sku = p.get('sku')
    specs = p.get('specs', '').strip()
    cat = p.get('cat', 'Imóvel')
    raw_desc = p.get('description', '').strip()
    
    # Clean raw description: remove hashtags and clean markdown
    clean_desc = re.sub(r'#+\s*', '', raw_desc)
    clean_desc = re.sub(r'\n{3,}', '\n\n', clean_desc).strip()
    
    if len(clean_desc) > 3000:
        clean_desc = clean_desc[:2950] + "..."
        
    specs_part = f"📐 Detalhes: {specs}\n" if specs and specs != f"{bairro} - RJ" and specs != "Teresópolis - RJ" else ""
    
    formatted = (
        f"🏡 {name}\n\n"
        f"📍 Bairro: {bairro}, Teresópolis - RJ\n"
        f"🏷️ Categoria: {cat}\n"
        f"💰 Investimento: R$ {format_price_br(price)}\n"
        f"{specs_part}\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📝 SOBRE O IMÓVEL:\n"
        f"{clean_desc}\n\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"✨ DIFERENCIAIS:\n"
        f"• Atendimento exclusivo e transparente\n"
        f"• Assessoria jurídica e documental completa\n"
        f"• Financiamento bancário facilitado\n\n"
        f"📲 AGENDE SUA VISITA COM ISMAEL DIAS:\n"
        f"WhatsApp: (21) 96463-9999\n"
        f"🌐 Ficha completa no site:\n"
        f"https://www.ismaeldias.shop/imovel/{sku}"
    )
    return formatted

def create_row(p):
    sku = str(p['sku'])
    name = p['name']
    price = p.get('price', 0)
    bairro = p.get('bairro', 'Teresópolis')
    cat = p.get('cat', 'Casas')
    url = f"https://www.ismaeldias.shop/imovel/{sku}"
    
    # Primary image and additional images
    images = p.get('images', [])
    main_img = p.get('img') or (images[0] if images else '')
    
    # Meta supports up to 20 additional images separated by commas
    additional_imgs = [img for img in images if img != main_img][:14]
    additional_images_str = ",".join(additional_imgs)

    # Meta price format: "340000.00 BRL"
    price_str = f"{price}.00 BRL"

    # Title max 150 chars
    title = f"{name} - {bairro}"
    if len(title) > 150:
        title = title[:147] + "..."

    desc = build_whatsapp_description(p)

    return {
        'id': f"SKU-{sku}",
        'title': title,
        'description': desc,
        'availability': 'in stock',
        'condition': 'new',
        'price': price_str,
        'link': url,
        'image_link': main_img,
        'additional_image_link': additional_images_str,
        'brand': 'Habittat House',
        'product_type': cat,
        'custom_label_0': bairro
    }

fieldnames = [
    'id', 'title', 'description', 'availability', 'condition',
    'price', 'link', 'image_link', 'additional_image_link',
    'brand', 'product_type', 'custom_label_0'
]

# Filter active properties
active_props = [p for p in props if p.get('badge') != 'VENDIDA']

# 1. Output to public/meta_catalog_feed.csv (for live URL sync: https://www.ismaeldias.shop/meta_catalog_feed.csv)
os.makedirs('public', exist_ok=True)
feed_path = 'public/meta_catalog_feed.csv'
with open(feed_path, 'w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_MINIMAL)
    writer.writeheader()
    for p in active_props:
        writer.writerow(create_row(p))

print(f"✅ Generated {feed_path} with {len(active_props)} active properties.")

# 2. Output to root meta_catalog_todos_239.csv and Desktop
root_todos = 'meta_catalog_todos_239.csv'
shutil.copy(feed_path, root_todos)

desktop_todos = r'C:\Users\hanri\Desktop\meta_catalog_todos_239.csv'
try:
    shutil.copy(feed_path, desktop_todos)
    print(f"✅ Copied to Desktop: {desktop_todos}")
except Exception as e:
    print(f"⚠️ Could not copy to desktop: {e}")

# 3. Output top 10 as well
top10_props = [p for p in active_props if str(p['sku']) in TOP_10_SKUS]
top10_path = 'meta_catalog_top10.csv'
with open(top10_path, 'w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_MINIMAL)
    writer.writeheader()
    for p in top10_props:
        writer.writerow(create_row(p))

desktop_top10 = r'C:\Users\hanri\Desktop\meta_catalog_top10.csv'
try:
    shutil.copy(top10_path, desktop_top10)
    print(f"✅ Copied to Desktop: {desktop_top10}")
except Exception as e:
    print(f"⚠️ Could not copy top10 to desktop: {e}")

print("✨ Done generating all enhanced Meta catalog feeds!")
