"""Opening animation of 00D26 on Welcome. apply(main_html) returns Main.dc.html with it. Nothing is hidden in the markup: if the script does not run, Welcome shows at rest."""
import os, re
H = os.path.dirname(os.path.abspath(__file__))
def one(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:120]); return t.replace(a, b)
def hook(t, start, kind, n=1):  # start: the opening tag up to and including style=" ... ; adds data-splash
    assert t.count(start) == n, (t.count(start), start[:140]); i = start.index(' style="'); return t.replace(start, start[:i] + ' data-splash="' + kind + '"' + start[i:])
METHODS = r'''
  // Opening animation (the designer's 00D26, Soft Center Dot): plays once per open. splash: 'armed' while the testing guide covers Welcome on a first visit, 'playing', then 'done'. The canvas is mounted only while it plays; the approved Welcome is underneath and is what remains.
  splashStart(cv) {
    var self = this; if (!cv.animate || !cv.getContext || typeof Path2D === 'undefined') { setTimeout(function () { self.setState({ splash: 'done' }); }, 0); return; }
    var END = 2060, root = cv.parentNode, k = Math.min(3, Math.max(2, Math.ceil(window.devicePixelRatio || 1))), ctx = cv.getContext('2d'); cv.width = 390 * k; cv.height = 844 * k;
    this.splashDraw = this.splashDraw || chivoSplashMake(CHIVO_SPLASH); var draw = this.splashDraw, anims = [], o = function (ms) { return ms / END; };
    var run = function (sel, frames) { var l = root.querySelectorAll(sel); for (var i = 0; i < l.length; i++) anims.push(l[i].animate(frames, { duration: END, fill: 'both' })); };
    var rise = 'cubic-bezier(.23,.09,.3,1)', land = 'cubic-bezier(.206,0,.42,1)', A = o(660), B = o(1360), C = o(1727);
    run('[data-splash="art"]', [{ opacity: 0 }, { opacity: 0 }]);
    run('[data-splash="fade"]', [{ opacity: 0 }, { opacity: 0, offset: o(1030), easing: 'cubic-bezier(.4,0,.55,1)' }, { opacity: 1, offset: C }, { opacity: 1 }]);
    run('[data-splash="btn"]', [{ transform: 'translateY(224px)' }, { transform: 'translateY(224px)', offset: A, easing: rise }, { transform: 'translateY(-4.5px)', offset: B, easing: land }, { transform: 'translateY(0)', offset: C }, { transform: 'translateY(0)' }]);
    run('[data-splash="tray"]', [{ transformOrigin: 'top', transform: 'translateY(224px) scaleY(1)', backdropFilter: 'blur(4px)' }, { transformOrigin: 'top', transform: 'translateY(224px) scaleY(1)', backdropFilter: 'blur(4px)', offset: A, easing: rise }, { transformOrigin: 'top', transform: 'translateY(-4.5px) scaleY(1.0227)', backdropFilter: 'blur(4px)', offset: B, easing: land }, { transformOrigin: 'top', transform: 'translateY(0) scaleY(1)', backdropFilter: 'blur(0px)', offset: C }, { transformOrigin: 'top', transform: 'translateY(0) scaleY(1)', backdropFilter: 'blur(0px)' }]);
    run('button[style*="rgba(8, 6, 40, 0.9)"]', [{ opacity: 0 }, { opacity: 0, offset: o(1760) }, { opacity: 1 }]);
    var clock = cv.animate([{ opacity: 1 }, { opacity: 1 }], { duration: END, fill: 'both' }), last = -1; anims.push(clock); this.splashAnims = anims;
    var frame = function () { if (self.splashAnims !== anims) return; var t = clock.currentTime || 0; if (t !== last) { last = t; draw(ctx, k, t / 1000); } self.splashRaf = requestAnimationFrame(frame); };
    clock.onfinish = function () { if (self.splashAnims === anims) self.setState({ splash: 'done' }); };
    frame();
  }
  splashStop() { if (this.splashRaf) cancelAnimationFrame(this.splashRaf); var a = this.splashAnims || []; this.splashAnims = null; for (var i = 0; i < a.length; i++) a[i].cancel(); }
'''
def apply(t):
    engine = open(H + '/engine.js', encoding='utf-8').read(); data = open(H + '/prototype.json', encoding='utf-8').read()
    for bid in ('1f18c26276d643b5bdffeb27dfb67688', '6c03ff43e622ec0d674b7aa0e916436c'):
        t = hook(t, '<img src="/_blob/' + bid + '" alt="" aria-hidden="true" style="', 'art')
    t = hook(t, '<img src="/_blob/dba2d46a80c6c54bbecd336d65111c4b" alt="Chivo" style="position: absolute; left: 70px; top: 337px;', 'art')
    tray = '<div aria-hidden="true" style="position: absolute; left: 0; right: 0; top: 620px; height: 224px;'
    t = hook(t, tray, 'tray'); tray = tray.replace(' style=', ' data-splash="tray" style=')
    t = one(t, tray, '<sc-if value="{{splashPlaying}}" hint-placeholder-val="{{ false }}">\n<canvas ref="{{splashRef}}" aria-hidden="true" style="position: absolute; left: 0; top: 0; width: 390px; height: 844px; display: block; pointer-events: none"></canvas>\n</sc-if>\n' + tray)
    t = hook(t, '<p aria-hidden="true" style="position: absolute; left: 0; right: 0; top: 446px;', 'fade')
    t = hook(t, '<p aria-hidden="true" style="position: absolute; left: 0; right: 0; top: 468px;', 'fade')
    t = hook(t, '<div role="group" aria-label="Language" style="position: absolute; left: 20px; top: 16px;', 'fade')
    t = hook(t, '<button type="button" style="position: absolute; right: 8px; top: 16px; height: 44px; padding: 0 12px;', 'fade', 2)
    t = hook(t, '<button type="button" onClick="{{goRegister}}" style="position: absolute; left: 20px; right: 20px; top: 645px;', 'btn', 2)
    t = hook(t, '<button type="button" onClick="{{goLogin}}" data-btn="primary" style="position: absolute; left: 20px; right: 20px; top: 718px;', 'btn', 2)
    t = hook(t, '<p style="position: absolute; left: 20px; right: 20px; top: {{footerTop}};', 'btn')
    # the SPLASH pill, under the right-edge stack: the style of the pill above it
    m = re.search(r'<button type="button" onClick="\{\{toggleAcctCount\}\}".*?</button>\n</sc-if>\n', t, re.S); assert m
    style = re.search(r' style="([^"]*)"', m.group(0)).group(1); assert 'top: 128px' in style
    pill = ('<!-- Prototype only. SPLASH: the opening animation. It plays once per open; ON to OFF stops it, OFF to ON plays it again. -->\n<button type="button" onClick="{{toggleSplash}}" aria-label="Demo: opening animation on or off" '
            'data-tip="Plays the opening animation once each time the prototype is opened.&#10;Tap to turn it OFF; tap again to turn it ON and play it once more." '
            'data-tip-es="Reproduce la animación de apertura una vez cada vez que se abre el prototipo.&#10;Toca para ponerla en NO; toca de nuevo para ponerla en SÍ y verla otra vez." data-tip-at="side" style="' + style.replace('top: 128px', 'top: 162px') + '">{{splashLabel}}</button>\n')
    t = one(t, m.group(0), m.group(0) + pill)
    t = one(t, 'class Component extends DCLogic {\n', engine + 'var CHIVO_SPLASH = ' + data + ';\nclass Component extends DCLogic {' + METHODS)
    t = one(t, "  componentDidUpdate() {\n", "  componentDidUpdate() {\n"
            "    if (this.state.splash === 'armed' && !this.state.tourOpen) { this.setState({ splash: this.state.screen === 'welcome' ? 'playing' : 'done' }); return; }\n"
            "    if (this.state.splash === 'playing' && this.state.screen !== 'welcome') { this.setState({ splash: 'done' }); return; }\n")
    t = one(t, "push: 'ask', homeAsked: false };\n", "push: 'ask', homeAsked: false };\n"
            "    // With Reduce Motion on, the animation does not start by itself; the SPLASH pill still plays it.\n"
            "    var splashSelf = this, calm = typeof window !== 'undefined' && window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;\n"
            "    this.state.splashOn = true; this.state.splash = calm ? 'done' : this.state.tourOpen ? 'armed' : 'playing';\n"
            "    this.splashRef = function (el) { if (el) splashSelf.splashStart(el); else splashSelf.splashStop(); };\n")
    t = one(t, "      pillsOff: !!s.pillsOff,\n", "      pillsOff: !!s.pillsOff,\n      splashPlaying: s.screen === 'welcome' && s.splash === 'playing', splashRef: self.splashRef,\n"
            "      splashLabel: L('SPLASH: ', 'ANIMACIÓN: ') + (s.splashOn ? L('ON', 'SÍ') : L('OFF', 'NO')),\n"
            "      toggleSplash: function () { self.setState(s.splashOn ? { splashOn: false, splash: 'done' } : { splashOn: true, splash: 'playing' }); },\n")
    return t
if __name__ == '__main__':
    import sys; p, q = sys.argv[1:3]; s = apply(open(p, encoding='utf-8').read()); open(q, 'w', encoding='utf-8').write(s); print(len(s))
