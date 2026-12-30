import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import {
  AccessibilityInfo,
  Animated,
  AppState,
  Easing,
  Image,
  Pressable,
  StyleSheet,
  Text,
  useWindowDimensions,
  View,
} from 'react-native';
import { DESIGN, T, topRowRange, trayRange } from './timeline';
import type { ChivoLanguage, GlassComponent, GlassProps, WelcomePlayer } from './types';

const CLIP: number = require('../assets/chivo.mp4');
const STILL: number = require('../assets/chivo.png');

const NAVY = '#121A3A';
const GOLD = '#F9AE00';
const TRAY_HEIGHT = 224; // design height, used until the tray has been measured

const START_TIMEOUT = 1500; // no playback after this long: show the finished screen
const STALL_TIMEOUT = 800; // playback stopped moving for this long: show the finished screen
const MAX_DRIFT = 80; // the tray is pulled back to the clip's clock beyond this

const COPY = {
  es: { register: 'Registrarse', login: 'Iniciar sesión', pointOfSale: 'Punto de venta', language: 'Idioma', build: 'Compilación' },
  en: { register: 'Register', login: 'Log In', pointOfSale: 'Point of Sale', language: 'Language', build: 'Build' },
} as const;

const COMPANY = 'CHIVO, S.A. de C.V.';

/**
 * No text on this screen follows the phone's text size (Jeff, Dec 30, 2026): the screen is a fixed composition over the
 * clip, and every other screen of the app scales its reading text instead. Every Text here carries this.
 */
const FIXED = { allowFontScaling: false } as const;

/** Once per app launch. Coming back from registration or login, or resuming the app, does not replay it. */
let playedThisLaunch = false;

export type ChivoWelcomeProps = {
  Player: WelcomePlayer;
  language: ChivoLanguage;
  onLanguageChange: (language: ChivoLanguage) => void;
  onRegister: () => void;
  onLogin: () => void;
  onPointOfSale: () => void;
  /** Safe-area insets, for example from react-native-safe-area-context. */
  insets?: { top: number; bottom: number };
  /** The app's font families for the two weights used here (Articulat CF). */
  fonts?: { medium?: string; demiBold?: string };
  /** The app's glass treatment. Without it: the right tint and edge, no background blur. */
  Glass?: GlassComponent;
  /** The installed app's version, read from the build, never typed in: iOS CFBundleShortVersionString, Android versionName. For example "4.00". */
  appVersion?: string;
  /** The installed app's build number, read from the build, never typed in: normally iOS CFBundleVersion, Android versionCode. */
  buildNumber?: string;
  /** False shows the finished screen at once. */
  animate?: boolean;
};

type Phase = 'checking' | 'playing' | 'done';

export function ChivoWelcome({
  Player,
  language,
  onLanguageChange,
  onRegister,
  onLogin,
  onPointOfSale,
  insets = { top: 0, bottom: 0 },
  fonts = {},
  Glass = PlainGlass,
  appVersion,
  buildNumber,
  animate = true,
}: ChivoWelcomeProps) {
  const skip = !animate || playedThisLaunch;
  const [phase, setPhase] = useState<Phase>(skip ? 'done' : 'checking');
  const [clipMounted, setClipMounted] = useState(!skip);
  const [firstFrame, setFirstFrame] = useState(false);
  const [trayHeight, setTrayHeight] = useState(TRAY_HEIGHT + insets.bottom);
  const { width, height } = useWindowDimensions();
  const unit = Math.max(width / DESIGN.width, height / DESIGN.height); // the same scale as the clip, which covers the screen
  const copy = COPY[language];
  // The footer line: the company, then the version and the build number of the installed app. The word for build follows the language.
  const footer = appVersion && buildNumber ? `${COMPANY} · v${appVersion} ${copy.build} ${buildNumber}` : COMPANY;

  // One linear clock in clip milliseconds. The clip's own position corrects it.
  const clock = useRef(new Animated.Value(skip ? T.end : 0)).current;
  const base = useRef<{ ms: number; at: number } | null>(null);
  const lastMove = useRef<{ ms: number; at: number } | null>(null);
  const finished = useRef(skip);

  const finish = useCallback(() => {
    if (finished.current) return;
    finished.current = true;
    clock.stopAnimation();
    clock.setValue(T.end);
    setPhase('done');
  }, [clock]);

  // Reduced motion or a screen reader: the finished screen, straight away.
  useEffect(() => {
    if (finished.current) return;
    let live = true;
    Promise.all([AccessibilityInfo.isReduceMotionEnabled(), AccessibilityInfo.isScreenReaderEnabled()])
      .then(([reduceMotion, screenReader]) => {
        if (!live || finished.current) return;
        playedThisLaunch = true;
        if (reduceMotion || screenReader) finish();
        else setPhase('playing');
      })
      .catch(() => live && finish());
    return () => {
      live = false;
    };
  }, [finish]);

  // The buttons never depend on the video: no start, a stall or a trip to the background ends on the finished screen.
  useEffect(() => {
    if (phase === 'done') {
      const timer = setTimeout(() => setClipMounted(false), 300); // the still is already over the clip
      return () => clearTimeout(timer);
    }
    const from = Date.now();
    const watch = setInterval(() => {
      const move = lastMove.current;
      if (move ? Date.now() - move.at > STALL_TIMEOUT : Date.now() - from > START_TIMEOUT) finish();
    }, 100);
    const app = AppState.addEventListener('change', (state) => {
      if (state === 'background') finish();
    });
    return () => {
      clearInterval(watch);
      app.remove();
    };
  }, [phase, finish]);

  const onTime = useCallback(
    (ms: number) => {
      if (finished.current) return;
      const now = Date.now();
      if (ms <= 0) return; // not moving yet
      if (!lastMove.current || ms > lastMove.current.ms) lastMove.current = { ms, at: now };
      if (ms >= T.end) return finish();
      const expected = base.current ? base.current.ms + (now - base.current.at) : null;
      if (expected !== null && Math.abs(expected - ms) <= MAX_DRIFT) return;
      base.current = { ms, at: now };
      clock.stopAnimation();
      clock.setValue(ms);
      Animated.timing(clock, { toValue: T.end, duration: T.end - ms, easing: Easing.linear, useNativeDriver: true }).start();
    },
    [clock, finish],
  );
  const onFirstFrame = useCallback(() => setFirstFrame(true), []);

  const trayY = useMemo(
    () => clock.interpolate({ ...trayRange(trayHeight, DESIGN.trayOvershoot * unit), extrapolate: 'clamp' }),
    [clock, trayHeight, unit],
  );
  const topRow = useMemo(() => clock.interpolate({ ...topRowRange(), extrapolate: 'clamp' }), [clock]);

  const done = phase === 'done';
  const medium = { fontFamily: fonts.medium, fontWeight: '500' as const };
  const demiBold = { fontFamily: fonts.demiBold, fontWeight: '600' as const };

  return (
    <View style={styles.screen}>
      {clipMounted && phase !== 'checking' ? (
        <View style={[StyleSheet.absoluteFill, { opacity: firstFrame ? 1 : 0 }]} pointerEvents="none" importantForAccessibility="no-hide-descendants">
          <Player source={CLIP} style={StyleSheet.absoluteFill} onFirstFrame={onFirstFrame} onTime={onTime} onEnd={finish} onError={finish} />
        </View>
      ) : null}
      {/* Mounted from the start, so it is decoded before it is needed. */}
      <Image source={STILL} style={[styles.still, { opacity: done ? 1 : 0 }]} resizeMode="cover" fadeDuration={0} accessible={done} accessibilityLabel="Chivo" />

      <Animated.View style={[styles.topRow, { top: insets.top + 16, opacity: topRow }]}>
        <Glass style={styles.toggle}>
          <View style={styles.toggleRow} accessibilityRole="radiogroup" accessibilityLabel={copy.language}>
            {(['es', 'en'] as const).map((code) => {
              const on = code === language;
              return (
                <Pressable
                  key={code}
                  onPress={() => onLanguageChange(code)}
                  hitSlop={3}
                  style={[styles.toggleButton, on && styles.toggleOn]}
                  accessibilityRole="radio"
                  accessibilityLabel={code === 'es' ? 'Español' : 'English'}
                  accessibilityState={{ checked: on }}
                >
                  <Text {...FIXED} style={[styles.toggleText, demiBold, { color: on ? NAVY : '#FFFFFF' }]}>
                    {code.toUpperCase()}
                  </Text>
                </Pressable>
              );
            })}
          </View>
        </Glass>
        <Pressable onPress={onPointOfSale} style={styles.pointOfSale} accessibilityRole="button">
          <Text {...FIXED} style={[styles.pointOfSaleText, medium]}>
            {copy.pointOfSale}
          </Text>
        </Pressable>
      </Animated.View>

      <Animated.View
        style={[styles.trayBox, { transform: [{ translateY: trayY }] }]}
        onLayout={(e) => setTrayHeight(e.nativeEvent.layout.height)}
      >
        {/* Runs below the screen edge, so the bounce never shows a gap. */}
        <Glass style={styles.trayGlass} />
        <View style={[styles.trayContent, { paddingBottom: Math.max(insets.bottom, 30) }]}>
          <Pressable onPress={onRegister} style={({ pressed }) => [styles.button, styles.register, pressed && styles.pressed]} accessibilityRole="button">
            <Text {...FIXED} style={[styles.buttonText, demiBold]}>{copy.register}</Text>
          </Pressable>
          <Pressable onPress={onLogin} style={({ pressed }) => [styles.button, styles.login, pressed && styles.pressed]} accessibilityRole="button">
            <Text {...FIXED} style={[styles.buttonText, demiBold]}>{copy.login}</Text>
          </Pressable>
          <Text {...FIXED} numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.8} style={[styles.company, medium]}>
            {footer}
          </Text>
        </View>
      </Animated.View>
    </View>
  );
}

/** Tint and lit edge of the prototype's glass, without the 2 px background blur. */
export function PlainGlass({ style, children }: GlassProps) {
  return <View style={[styles.glass, style]}>{children}</View>;
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: NAVY, overflow: 'hidden' },
  still: { position: 'absolute', left: 0, top: 0, width: '100%', height: '100%' },
  glass: {
    backgroundColor: 'rgba(36,51,116,0.25)',
    borderWidth: 0.62,
    borderTopColor: 'rgba(230,237,255,0.4)',
    borderLeftColor: 'rgba(230,237,255,0.4)',
    borderRightColor: 'rgba(230,237,255,0.31)',
    borderBottomColor: 'rgba(230,237,255,0.31)',
  },
  topRow: { position: 'absolute', left: 20, right: 8, flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  toggle: { borderRadius: 12, overflow: 'hidden' },
  toggleRow: { flexDirection: 'row', padding: 3, gap: 2 },
  toggleButton: { minWidth: 46, minHeight: 38, borderRadius: 9, alignItems: 'center', justifyContent: 'center' },
  toggleOn: { backgroundColor: GOLD },
  toggleText: { fontSize: 13, letterSpacing: 0.3 },
  pointOfSale: { minHeight: 44, paddingHorizontal: 12, justifyContent: 'center' },
  pointOfSaleText: { color: '#FFFFFF', fontSize: 14, letterSpacing: 0.14, textDecorationLine: 'underline' },
  trayBox: { position: 'absolute', left: 0, right: 0, bottom: 0 },
  trayGlass: { position: 'absolute', left: 0, right: 0, top: 0, bottom: -24, borderTopLeftRadius: 24, borderTopRightRadius: 24, overflow: 'hidden' },
  trayContent: { paddingHorizontal: 20, paddingTop: 25 },
  button: { minHeight: 60, borderRadius: 12, alignItems: 'center', justifyContent: 'center', paddingHorizontal: 16, paddingVertical: 12 },
  register: { backgroundColor: '#FFFFFF', marginBottom: 13 },
  login: { backgroundColor: GOLD },
  pressed: { opacity: 0.85 },
  buttonText: { color: NAVY, fontSize: 18, letterSpacing: 0.18, textAlign: 'center' },
  company: { color: '#FFFFFF', opacity: 0.7, fontSize: 11, lineHeight: 14, letterSpacing: 0.22, textAlign: 'center', marginTop: 22 },
});
