import React from 'react'; import { StyleSheet } from 'react-native'; import { BlurView } from 'expo-blur'; import { ChivoWelcome, PlainGlass, type GlassProps } from './src'; import { ReactNativeVideoPlayer } from './src/players/ReactNativeVideoPlayer'; import { ExpoVideoPlayer } from './src/players/ExpoVideoPlayer';
const AppGlass = ({ style, children }: GlassProps) => (<PlainGlass style={style}><BlurView intensity={8} tint="dark" style={StyleSheet.absoluteFill} />{children}</PlainGlass>);
const p = { language: 'es' as const, onLanguageChange: () => {}, onRegister: () => {}, onLogin: () => {}, onPointOfSale: () => {}, Glass: AppGlass };
export const A = () => <><ChivoWelcome Player={ExpoVideoPlayer} {...p} /><ChivoWelcome Player={ReactNativeVideoPlayer} {...p} /></>;
