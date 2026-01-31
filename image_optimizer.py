#!/usr/bin/env python3
"""
Automatická optimalizace obrázků pro webové vývojáře.
Konvertuje JPG/PNG obrázky do formátů WebP a AVIF a generuje HTML snippety.

Použití:
    python image_optimizer.py <cesta_ke_složce>

Požadované knihovny:
    pip install Pillow pillow-avif-plugin tqdm
"""

import argparse
import sys
from pathlib import Path

try:
    from PIL import Image
    import pillow_avif  # Plugin pro AVIF podporu
    from tqdm import tqdm
except ImportError as e:
    print(f"Chyba: Chybí požadovaná knihovna - {e}")
    print("Nainstalujte potřebné knihovny pomocí:")
    print("    pip install Pillow pillow-avif-plugin tqdm")
    sys.exit(1)


# Podporované vstupní formáty
SUPPORTED_FORMATS = {'.jpg', '.jpeg', '.png'}

# Kvalita výstupních formátů (0-100)
WEBP_QUALITY = 85
AVIF_QUALITY = 80


def find_images(folder: Path) -> list[Path]:
    """Najde všechny podporované obrázky ve složce."""
    images = []
    for ext in SUPPORTED_FORMATS:
        images.extend(folder.glob(f'*{ext}'))
        images.extend(folder.glob(f'*{ext.upper()}'))
    return sorted(set(images))


def convert_image(image_path: Path, output_folder: Path) -> dict:
    """
    Konvertuje obrázek do WebP a AVIF formátu.
    
    Returns:
        dict s cestami k vygenerovaným souborům
    """
    results = {
        'original': image_path.name,
        'webp': None,
        'avif': None
    }
    
    try:
        with Image.open(image_path) as img:
            # Konverze do RGB pokud je RGBA (pro kompatibilitu)
            if img.mode in ('RGBA', 'LA', 'P'):
                # Zachováme průhlednost pro WebP a AVIF
                if img.mode == 'P':
                    img = img.convert('RGBA')
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            
            base_name = image_path.stem
            
            # Vytvoření WebP verze
            webp_path = output_folder / f'{base_name}.webp'
            img.save(webp_path, 'WEBP', quality=WEBP_QUALITY, method=6)
            results['webp'] = webp_path.name
            
            # Vytvoření AVIF verze
            avif_path = output_folder / f'{base_name}.avif'
            img.save(avif_path, 'AVIF', quality=AVIF_QUALITY)
            results['avif'] = avif_path.name
            
    except Exception as e:
        print(f"\n⚠️  Chyba při zpracování {image_path.name}: {e}")
        
    return results


def generate_html_snippet(image_data: dict) -> str:
    """Generuje HTML <picture> tag pro jeden obrázek."""
    original = image_data['original']
    webp = image_data['webp']
    avif = image_data['avif']
    
    # Získání názvu bez přípony pro alt text
    alt_text = Path(original).stem.replace('-', ' ').replace('_', ' ')
    
    snippet = f'''<!-- {original} -->
<picture>
    <source srcset="{avif}" type="image/avif">
    <source srcset="{webp}" type="image/webp">
    <img src="{original}" alt="{alt_text}" loading="lazy">
</picture>
'''
    return snippet


def generate_html_file(images_data: list[dict], output_path: Path) -> None:
    """Generuje soubor snippets.html se všemi HTML snippety."""
    html_content = '''<!DOCTYPE html>
<html lang="cs">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>HTML Snippety pro optimalizované obrázky</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 900px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }
        h1 { color: #333; }
        .snippet-container {
            background: #fff;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .snippet-title {
            font-weight: bold;
            color: #2196F3;
            margin-bottom: 10px;
        }
        pre {
            background: #263238;
            color: #aed581;
            padding: 15px;
            border-radius: 4px;
            overflow-x: auto;
            font-size: 14px;
        }
        .copy-btn {
            background: #2196F3;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            cursor: pointer;
            margin-top: 10px;
        }
        .copy-btn:hover { background: #1976D2; }
        .stats {
            background: #e3f2fd;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
        }
    </style>
</head>
<body>
    <h1>🖼️ HTML Snippety pro optimalizované obrázky</h1>
    
    <div class="stats">
        <strong>📊 Statistiky:</strong><br>
        Celkem zpracováno obrázků: <strong>''' + str(len(images_data)) + '''</strong>
    </div>
    
    <p>Níže najdete připravené HTML kódy pro vložení obrázků do vašeho webu. 
    Použití <code>&lt;picture&gt;</code> tagu zajistí, že prohlížeč načte nejlepší podporovaný formát.</p>
    
'''
    
    for img_data in images_data:
        if img_data['webp'] and img_data['avif']:
            snippet = generate_html_snippet(img_data)
            escaped_snippet = snippet.replace('<', '&lt;').replace('>', '&gt;')
            
            html_content += f'''    <div class="snippet-container">
        <div class="snippet-title">📁 {img_data['original']}</div>
        <pre id="code-{img_data['original']}">{escaped_snippet}</pre>
        <button class="copy-btn" onclick="copyCode('code-{img_data['original']}')">📋 Kopírovat kód</button>
    </div>
    
'''
    
    html_content += '''    <script>
        function copyCode(elementId) {
            const codeElement = document.getElementById(elementId);
            const code = codeElement.textContent
                .replace(/&lt;/g, '<')
                .replace(/&gt;/g, '>');
            navigator.clipboard.writeText(code).then(() => {
                alert('Kód byl zkopírován do schránky!');
            });
        }
    </script>
</body>
</html>
'''
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)


def main():
    parser = argparse.ArgumentParser(
        description='Optimalizace obrázků pro web - konverze do WebP a AVIF',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Příklady použití:
    python image_optimizer.py ./images
    python image_optimizer.py /cesta/ke/složce/s/obrázky
        '''
    )
    parser.add_argument(
        'folder',
        type=str,
        help='Cesta ke složce s obrázky (JPG, PNG)'
    )
    parser.add_argument(
        '-o', '--output',
        type=str,
        default=None,
        help='Výstupní složka (výchozí: stejná jako vstupní)'
    )
    parser.add_argument(
        '-q', '--quality',
        type=int,
        default=85,
        help='Kvalita výstupních obrázků 1-100 (výchozí: 85)'
    )
    
    args = parser.parse_args()
    
    # Validace vstupní složky
    input_folder = Path(args.folder).resolve()
    if not input_folder.exists():
        print(f"❌ Chyba: Složka '{input_folder}' neexistuje!")
        sys.exit(1)
    
    if not input_folder.is_dir():
        print(f"❌ Chyba: '{input_folder}' není složka!")
        sys.exit(1)
    
    # Nastavení výstupní složky
    output_folder = Path(args.output).resolve() if args.output else input_folder
    output_folder.mkdir(parents=True, exist_ok=True)
    
    # Nastavení kvality
    global WEBP_QUALITY, AVIF_QUALITY
    WEBP_QUALITY = args.quality
    AVIF_QUALITY = max(args.quality - 5, 1)  # AVIF je efektivnější, můžeme použít nižší kvalitu
    
    # Vyhledání obrázků
    print(f"\n🔍 Hledám obrázky ve složce: {input_folder}")
    images = find_images(input_folder)
    
    if not images:
        print("⚠️  Ve složce nebyly nalezeny žádné JPG nebo PNG obrázky!")
        sys.exit(0)
    
    print(f"📁 Nalezeno {len(images)} obrázků ke zpracování\n")
    
    # Zpracování obrázků s progress barem
    processed_images = []
    
    with tqdm(images, desc="🔄 Konvertuji obrázky", unit="img", 
              bar_format='{l_bar}{bar:30}{r_bar}{bar:-10b}') as pbar:
        for image_path in pbar:
            pbar.set_postfix_str(f"→ {image_path.name[:20]}...")
            result = convert_image(image_path, output_folder)
            if result['webp'] and result['avif']:
                processed_images.append(result)
    
    # Generování HTML souboru
    if processed_images:
        html_path = output_folder / 'snippets.html'
        generate_html_file(processed_images, html_path)
        
        print(f"\n✅ Hotovo!")
        print(f"   📊 Úspěšně zpracováno: {len(processed_images)}/{len(images)} obrázků")
        print(f"   📁 Výstupní složka: {output_folder}")
        print(f"   📄 HTML snippety: {html_path}")
    else:
        print("\n⚠️  Žádné obrázky nebyly úspěšně zpracovány!")


if __name__ == '__main__':
    main()
