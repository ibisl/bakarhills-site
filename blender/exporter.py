# Prépare les fichiers de img/maison/ à partir des images calculées par maison.py (Python 3 + Pillow).
# python exporter.py images DOSSIER_RENDU DOSSIER_IMG      -> états et calques en WebP
# python exporter.py aplats DOSSIER_RENDU DOSSIER_APLATS   -> images des films posées sur le fond #12161A
# python exporter.py accueil DOSSIER_JOUR DOSSIER_IMG      -> maison de jour de l'accueil (jour_000 à jour_005)
# blender --background --factory-startup --python exporter.py -- film DOSSIER_APLATS CLIP SORTIE.mp4 KBITS
# DOSSIER_RENDU contient etats/, calques/ et films/ (PNG 1200 x 960).
import os, sys
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
FOND = (0x12, 0x16, 0x1A)
HAUT, BAS = 100, 940  # on coupe le vide : 1200 x 840 dans la page


def aplat(chemin):
    from PIL import Image
    im = Image.open(chemin).convert('RGBA').crop((0, HAUT, 1200, BAS))
    f = Image.new('RGB', im.size, FOND)
    f.paste(im, (0, 0), im)
    return f


def images(src, dst):
    from PIL import Image
    os.makedirs(dst, exist_ok=True)
    # nom : e = éclairage, v = volets, g = garage (0 fermé, 1 ouvert avec voiture, 2 ouvert et vide)
    for g, base in enumerate((0, 4, 260)):
        for n in range(4):
            aplat(f'{src}/etats/etat_{512 + base + n:03d}.png').save(f'{dst}/e{n & 1}v{n >> 1}g{g}.webp', quality=84, method=6)
    noms = ('cam-0', 'cam-1', 'faisceau', 'air', 'z1', 'z2', 'z3', 'fumee', 'serrure')
    for n, nom in enumerate(noms):
        im = Image.open(f'{src}/calques/calque_{n:03d}.png').convert('RGBA')
        x0, y0, x1, y1 = im.getbbox()
        x0, y0, x1, y1 = x0 - 2, y0 - 2, x1 + 2, y1 + 2
        im.crop((x0, y0, x1, y1)).save(f'{dst}/{nom}.webp', quality=90, method=6)
        print(f'{nom}: left:{x0 / 12:.3f}%;top:{(y0 - HAUT) / 8.4:.3f}%;width:{(x1 - x0) / 12:.3f}%  ({x1 - x0} x {y1 - y0})')


def accueil(src, dst):
    from PIL import Image, ImageChops, ImageFilter
    os.makedirs(dst, exist_ok=True)
    W, H = 1200, 860  # on garde y de 100 à 960
    def lire(n): return Image.open(f'{src}/jour_{n:03d}.png').convert('RGBA').crop((0, HAUT, W, HAUT + H))
    def bord(x, y):  # l'ombre au sol s'efface avant le bord de l'image
        return max(0, min(1, x / 40, (W - 1 - x) / 70, (H - 1 - y) / 30))
    fondu = Image.new('L', (W, H)); fondu.putdata([int(255 * bord(x, y)) for y in range(H) for x in range(W)])
    def entier(n, nom):
        im = lire(n); a = im.getchannel('A').point(lambda v: max(0, v - 10) * 255 // 245)
        im.putalpha(ImageChops.multiply(a, fondu)); im.save(f'{dst}/{nom}.webp', quality=82, alpha_quality=80, method=6)
    def morceau(n, nom, boite, flou):  # posé sur « renovee », bords fondus
        im = lire(n).crop(boite); w, h = im.size; m = Image.new('L', (w, h), 0)
        m.paste(255, (flou, flou, w - flou, h - flou)); m = m.filter(ImageFilter.GaussianBlur(flou / 2.5)) if flou else m.point(lambda v: 255)
        im.putalpha(ImageChops.multiply(im.getchannel('A'), m)); im.save(f'{dst}/{nom}.webp', quality=84, method=6)
        x, y, *_ = boite; print(f'{nom}: left:{x / 12:.3f}%;top:{y / 8.6:.3f}%;width:{w / 12:.3f}%  ({w} x {h})')
    entier(0, 'avant'); entier(1, 'renovee')
    morceau(2, 'camera', (860, 380, 950, 460), 6)
    morceau(3, 'lumieres', (400, 200, 780, 640), 24)
    morceau(3, 'wifi', (535, 86, 645, 158), 0)
    boite = lire(4).getbbox()
    morceau(4, 'tel-0', boite, 0); morceau(5, 'tel-1', boite, 0)


def aplats(src, dst):
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs(dst, exist_ok=True)
    noms = [n for n in sorted(os.listdir(f'{src}/films')) if n.endswith('.png')]
    with ThreadPoolExecutor(12) as p:
        list(p.map(lambda n: aplat(f'{src}/films/{n}').save(f'{dst}/{n}', compress_level=1), noms))
    print(len(noms), 'images')


def debut_rapide(chemin):
    """Place l'index (moov) avant les données, pour que la lecture démarre sans tout télécharger."""
    import struct
    d = open(chemin, 'rb').read()
    boites, i = [], 0
    while i < len(d):
        n, t = struct.unpack('>I4s', d[i:i + 8])
        if n == 1: n = struct.unpack('>Q', d[i + 8:i + 16])[0]
        boites.append([t, d[i:i + (n or len(d) - i)]]); i += n or len(d) - i
    types = [b[0] for b in boites]
    if types.index(b'moov') < types.index(b'mdat'): return
    moov = bytearray(next(b[1] for b in boites if b[0] == b'moov')); p = 0
    while (p := moov.find(b'stco', p)) >= 0:
        for k in range(struct.unpack('>I', moov[p + 8:p + 12])[0]):
            q = p + 12 + 4 * k
            struct.pack_into('>I', moov, q, struct.unpack('>I', moov[q:q + 4])[0] + len(moov))
        p += 4
    reste = [b[1] for b in boites if b[0] not in (b'moov', b'ftyp', b'free')]
    # les blocs « free » retirés décalent aussi les données
    libre = sum(len(b[1]) for b in boites[:types.index(b'mdat')] if b[0] == b'free'); p = 0
    while libre and (p := moov.find(b'stco', p)) >= 0:
        for k in range(struct.unpack('>I', moov[p + 8:p + 12])[0]):
            q = p + 12 + 4 * k
            struct.pack_into('>I', moov, q, struct.unpack('>I', moov[q:q + 4])[0] - libre)
        p += 4
    open(chemin, 'wb').write(next(b[1] for b in boites if b[0] == b'ftyp') + bytes(moov) + b''.join(reste))


def film(src, clip, sortie, kbits):
    import bpy
    F = [n for n in sorted(os.listdir(src)) if n.startswith(clip + '_')]
    s = bpy.context.scene; r = s.render
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1200, BAS - HAUT, 100, 24
    s.frame_start, s.frame_end = 1, len(F)
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
    st = s.sequence_editor_create().strips.new_image('i', os.path.join(src, F[0]), 1, 1)
    for n in F[1:]: st.elements.append(n)
    st.frame_final_duration = len(F)
    i = r.image_settings
    if hasattr(i, 'media_type'): i.media_type = 'VIDEO'
    i.file_format = 'FFMPEG'; g = r.ffmpeg
    g.format, g.codec, g.audio_codec = 'MPEG4', 'H264', 'NONE'
    g.constant_rate_factor = 'NONE'; g.ffmpeg_preset = 'BEST'; g.gopsize = 48
    g.video_bitrate = int(kbits); g.maxrate = int(kbits) * 3; g.minrate = 0; g.buffersize = int(kbits) * 3
    r.filepath = sortie; r.use_file_extension = False
    bpy.ops.render.render(animation=True)
    debut_rapide(sortie); print('FILM', sortie, os.path.getsize(sortie))


{'images': images, 'accueil': accueil, 'aplats': aplats, 'film': film}[A[0]](*A[1:])
