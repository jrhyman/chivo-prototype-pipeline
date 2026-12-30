# Chivo Welcome animation: React Native package

Matches Chivo prototype build 875 (Dec 30, 2026). It replaces Chivo-React-Native-build-824.zip completely. Do not mix files from the two.

## What changed since the build 824 package

| Change | Why |
| --- | --- |
| No text on this screen follows the phone's text size. Every `Text` has `allowFontScaling={false}`; the two `maxFontSizeMultiplier` limits are gone | Decided Dec 30, 2026. Welcome is a fixed composition over the clip. The other screens scale their reading text; this one does not |
| The gold is `#F9AE00` (was `#F7AD29`): the selected language and Log In | The app has one gold since prototype build 854 |
| Point of Sale is underlined | Prototype build 856 |
| The footer line ends with the app's version and build number: `CHIVO, S.A. de C.V. · v4.00 Build 1234`, in Spanish `… Compilación 1234`. Two new props, `appVersion` and `buildNumber` | Prototype builds 858 to 872 |
| `reference/` holds new recordings, made at build 875 | They show the four changes above |

`assets/chivo.mp4` and `assets/chivo.png` are byte for byte the files of the build 824 package: the clip holds the dots and the signature only. `src/timeline.ts`, `src/types.ts` and the two player adapters did not change either.

## What is here

| File | Use |
| --- | --- |
| `src/ChivoWelcome.tsx` | The whole Welcome screen: clip, still, tray, buttons, ES / EN toggle, Point of Sale |
| `src/timeline.ts` | Every timing and easing, in milliseconds of the clip |
| `src/players/ExpoVideoPlayer.tsx` | Adapter for expo-video |
| `src/players/ReactNativeVideoPlayer.tsx` | Adapter for react-native-video v6 |
| `assets/chivo.mp4` | Dots and signature only. Silent, 2.5 s, 60 fps, 780 x 1688, H.264 |
| `assets/chivo.png` | The same picture at rest, 1170 x 2532 |
| `reference/` | The full screen in Spanish and English, for visual QA only. Do not bundle |

## Use it

Copy `src` and `assets` into the app, side by side. Keep one player adapter and delete the other.

```tsx
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { ChivoWelcome } from './chivo-welcome/src';
import { ExpoVideoPlayer } from './chivo-welcome/src/players/ExpoVideoPlayer';
// or: import { ReactNativeVideoPlayer } from './chivo-welcome/src/players/ReactNativeVideoPlayer';

export function WelcomeScreen({ navigation }) {
  const insets = useSafeAreaInsets();
  const [language, setLanguage] = useState<'es' | 'en'>('es');
  return (
    <ChivoWelcome
      Player={ExpoVideoPlayer}
      language={language}
      onLanguageChange={setLanguage}
      onRegister={() => navigation.navigate('Register')}
      onLogin={() => navigation.navigate('Login')}
      onPointOfSale={() => navigation.navigate('PointOfSale')}
      insets={insets}
      fonts={{ medium: 'ArticulatCF-Medium', demiBold: 'ArticulatCF-DemiBold' }}
      Glass={AppGlass}
      appVersion={appVersion}
      buildNumber={buildNumber}
    />
  );
}
```

Route names and font family names are examples. Use the app's own.

`appVersion` and `buildNumber` come from the installed build, never from a typed string: the version is iOS `CFBundleShortVersionString` and Android `versionName`, the build number normally iOS `CFBundleVersion` and Android `versionCode`. With expo-application, for example, `Application.nativeApplicationVersion` and `Application.nativeBuildVersion`; with react-native-device-info, `getVersion()` and `getBuildNumber()`. The component writes the "v" and the word for build, which follows the language. Without both props the line is the company name alone.

## Glass

The design has a 2 px background blur behind the tray and the toggle. The default `PlainGlass` has the right tint and edge but **no blur**, so the dots show sharply through the tray. Pass the app's glass as `Glass` to match the design. With expo-blur, for example:

```tsx
const AppGlass = ({ style, children }: GlassProps) => (
  <PlainGlass style={style}>
    <BlurView intensity={8} tint="dark" style={StyleSheet.absoluteFill} />
    {children}
  </PlainGlass>
);
```

`intensity` is not in pixels: tune it by eye against `reference/`. Blur over a playing video differs by Android version, so check it on a device. If it does not work there, `PlainGlass` is the fallback.

## How it behaves

- The clip's position drives one clock, and the tray and top row follow it. If they drift more than 80 ms apart, the clock is corrected.
- The still takes over at 2,500 ms, when the clip ends. The dots settle until 2,400 ms, so do not cut earlier.
- The buttons work as soon as the tray is up.
- The finished screen shows at once with reduced motion, with a screen reader, on a playback error, if playback has not started after 1.5 s, if it stalls for 0.8 s, and when the app goes to the background.
- It plays once per app launch. Returning from registration or login does not replay it.
- The tray grows with the bottom inset: its content ends `max(bottom inset, 30)` above the bottom edge. The clip covers the screen, centered, so tall and short phones crop its edges.
- No text follows the phone's text size, so the tray has one height on every phone. The footer line stays on one line: with a very long build number it shrinks, down to 80%.
- React Native draws the underline of Point of Sale where the font puts it. The prototype sets it 3px under the text; React Native has no setting for that.

## What was checked, and what was not

Checked on Dec 30, 2026: both adapters type-check in strict mode against React Native 0.89.1, Expo 58.1.5, expo-video 58.0.14 and react-native-video 6.20.0. The component was played in a desktop browser through react-native-web with a test player: normal play, missing video, no start, stall, reduced motion, screen reader, both languages, 320, 390 and 430 pt widths, and the footer line with a version and build number, with a long build number at 320 pt, and without the two props.

**Not checked:** a real iPhone or Android phone, either native player at run time, the blur, `allowFontScaling` and `adjustsFontSizeToFit` on a device (react-native-web ignores both), or older library versions. If the app is on an earlier Expo or React Native, the adapters are the part most likely to need a change.
