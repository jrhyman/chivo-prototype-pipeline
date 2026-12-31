"""The post-KYC standalone's own placed illustrations, made from the masters in illustrations/.
Run from prototype/:  python3 -I pk/make_illus.py
Each is the master cropped to its drawing's bounds and exported at 3x its slot, transparent (the master's way since build 814)."""
import hashlib, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
# name of the placed file, the master, the slot in px (width, height at 1x)
# Since post-KYC build 24 (Jeff, Dec 31: "for no transactions lets swap out the tree") the Maquilishuat is on Home, while there are no transactions,
# and the Centro Histórico drawing, the National Palace, on Settings: the two changed places. The files and their slots are the same as before.
SET = [('centro_historico_illus_alpha_tight@3x.png', 'illustrations/sun-series/CENTRO_HISTORICO_up_alpha.png', (300, 273)),
       # The surfer (N3 on the illustration sheet, finished Dec 28), on Support since post-KYC build 20 (Jeff, Dec 30: "Lets' go ahed and add the surfing illustration here.").
       ('surfer_illus_alpha_tight@3x.png', 'illustrations/sun-series/SURFER_up_alpha.png', (300, 267)),
       # Post-KYC build 21 (Jeff, Dec 30, of Email Address, ATMs and Settings: "We can add illustrations here"). One drawing to a page and none twice
       # after log in: the Maquilishuat (N117) on Settings, the Izalco volcano (N1) on ATMs, the palm (N19) on Email Address
       # ("why not use the palm so we dont repeat the bird").
       # Since post-KYC build 23 the palm is on More Information and the torogoz on Email Address ("Ok leave the bird"). The torogoz is the master's
       # own placed file (illustrations/masters/submitting_mirror_illus_alpha_tight@3x.png, under the master's asset id), so it is not made here.
       # Since post-KYC build 22 the master is the tree with the pink blossom (the illustrations chat, Dec 30, `main` at e574f08; Jeff: "lets update it
       # everywhere including the master prototype and the POST KYC porotype where it appears"). Build 21 had placed the white tree, the file this
       # branch held until then.
       ('maquilishuat_illus_alpha_tight@3x.png', 'illustrations/sun-series/MAQUILISHUAT_up_alpha.png', (300, 263)),
       ('izalco_illus_alpha_tight@3x.png', 'illustrations/sun-series/IZALCO_up_alpha.png', (300, 271)),
       ('palm_illus_alpha_tight@3x.png', 'illustrations/sun-series/PALM_LEFT_up_alpha.png', (292, 300))]
for out, src, (w, h) in SET:
    im = Image.open(os.path.join(REPO, src)).convert('RGBA')
    im = im.crop(im.getbbox())
    k = min(3 * w / im.width, 3 * h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    p = os.path.join(HERE, 'illus', out)
    im.save(p, optimize=True)
    print(out, im.size, os.path.getsize(p), 'bytes', 'md5', hashlib.md5(open(p, 'rb').read()).hexdigest())
