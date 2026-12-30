import { Easing } from 'react-native';

/** Milliseconds on the clip's own clock. Source: Chivo prototype build 824 (Dec 27, 2026). */
export const T = {
  trayStart: 660, // center dot, signature and tray begin together
  topRowStart: 1300, // ES / EN toggle and Point of Sale begin to fade in
  trayPeak: 1360, // tray is 4.5 design units past rest
  trayRest: 1727, // signature and tray finish together
  topRowEnd: 2100,
  dotsRest: 2400, // the dots are still settling until here: do not cut to the still earlier
  end: 2500, // clip ends, the still takes over
} as const;

/** The design canvas. "Design units" are points on a 390 x 844 screen. */
export const DESIGN = { width: 390, height: 844, trayOvershoot: 4.5 } as const;

type Curve = (x: number) => number;
const rise: Curve = Easing.bezier(0.23, 0.09, 0.3, 1);
const land: Curve = Easing.bezier(0.206, 0, 0.42, 1);
const fade: Curve = Easing.bezier(0.4, 0, 0.55, 1);

type Range = { inputRange: number[]; outputRange: number[] };

/** Samples eased segments into one interpolation, so a single linear clock can drive everything on the native thread. */
function sample(points: { at: number; value: number; curve?: Curve }[], steps = 24): Range {
  const inputRange: number[] = [];
  const outputRange: number[] = [];
  points.forEach((p, i) => {
    const prev = points[i - 1];
    if (prev && p.curve) {
      for (let s = 1; s < steps; s++) {
        inputRange.push(prev.at + ((p.at - prev.at) * s) / steps);
        outputRange.push(prev.value + (p.value - prev.value) * p.curve(s / steps));
      }
    }
    inputRange.push(p.at);
    outputRange.push(p.value);
  });
  return { inputRange, outputRange };
}

/** Tray and everything on it: from `distance` below rest, to just past rest, and back once. */
export const trayRange = (distance: number, overshoot: number): Range =>
  sample([
    { at: 0, value: distance },
    { at: T.trayStart, value: distance },
    { at: T.trayPeak, value: -overshoot, curve: rise },
    { at: T.trayRest, value: 0, curve: land },
    { at: T.end, value: 0 },
  ]);

export const topRowRange = (): Range =>
  sample([
    { at: 0, value: 0 },
    { at: T.topRowStart, value: 0 },
    { at: T.topRowEnd, value: 1, curve: fade },
    { at: T.end, value: 1 },
  ]);
