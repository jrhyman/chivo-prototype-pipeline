import type { ComponentType, ReactNode } from 'react';
import type { StyleProp, ViewStyle } from 'react-native';

export type ChivoLanguage = 'es' | 'en';

/** What the screen needs from a video player. Use one of the adapters in ./players. */
export type WelcomePlayerProps = {
  /** The result of require('../assets/chivo.mp4'). */
  source: number;
  style?: StyleProp<ViewStyle>;
  /** The first picture is on screen. */
  onFirstFrame: () => void;
  /** Playback position in milliseconds, about every 50 ms while playing. */
  onTime: (ms: number) => void;
  onEnd: () => void;
  onError: () => void;
};
export type WelcomePlayer = ComponentType<WelcomePlayerProps>;

/** Optional: the app's own glass. It must fill `style` and draw `children` on top. */
export type GlassProps = { style?: StyleProp<ViewStyle>; children?: ReactNode };
export type GlassComponent = ComponentType<GlassProps>;
