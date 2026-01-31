# 🖼️ WebPify - Image Optimizer

Automatická optimalizace obrázků pro webové vývojáře. Konvertuje JPG/PNG obrázky do moderních formátů **WebP** a **AVIF** a generuje připravené HTML snippety.

## ✨ Funkce

- 🔄 Automatická konverze JPG/PNG → WebP + AVIF
- 📄 Generování HTML `<picture>` tagů pro snadné vložení do webu
- 📊 Progress bar pro sledování postupu
- ⚡ Optimalizované nastavení kvality pro web

## 🚀 Instalace

```bash
# Klonování repozitáře
git clone https://github.com/Mapp25101/WebPify.git
cd WebPify

# Instalace závislostí
pip install Pillow pillow-avif-plugin tqdm
```

## 📖 Použití

```bash
# Základní použití
python image_optimizer.py ./složka_s_obrázky

# S vlastní výstupní složkou
python image_optimizer.py ./vstup -o ./výstup

# S vlastní kvalitou (1-100)
python image_optimizer.py ./obrázky -q 90
```

## 📋 Výstup

Pro každý obrázek skript vytvoří:
- `nazev.webp` - WebP verze (výchozí kvalita 85%)
- `nazev.avif` - AVIF verze (výchozí kvalita 80%)
- `snippets.html` - HTML soubor s připravenými kódy

### Příklad vygenerovaného HTML kódu:

```html
<picture>
    <source srcset="obrazek.avif" type="image/avif">
    <source srcset="obrazek.webp" type="image/webp">
    <img src="obrazek.jpg" alt="obrazek" loading="lazy">
</picture>
```

## 🎯 Proč používat WebP a AVIF?

| Formát | Úspora oproti JPEG | Podpora prohlížečů |
|--------|-------------------|-------------------|
| WebP   | ~25-35%           | 97%+ (2024)       |
| AVIF   | ~50%              | 92%+ (2024)       |

## 📝 Licence

MIT License
