import React from 'react';
import Video, { ViewType } from 'react-native-video';
import type { WelcomePlayerProps } from '../types';

/** Adapter for react-native-video v6. Delete ExpoVideoPlayer.tsx if you use this one. */
export function ReactNativeVideoPlayer({ source, style, onFirstFrame, onTime, onEnd, onError }: WelcomePlayerProps) {
  return (
    <Video
      source={source}
      style={style}
      resizeMode="cover"
      muted
      repeat={false}
      controls={false}
      disableFocus // Android: never takes audio focus
      mixWithOthers="mix" // iOS: never interrupts the person's music
      viewType={ViewType.TEXTURE} // Android: lets the still and the glass tray sit over the video
      progressUpdateInterval={50}
      onReadyForDisplay={onFirstFrame}
      onProgress={({ currentTime }) => onTime(currentTime * 1000)}
      onEnd={onEnd}
      onError={onError}
    />
  );
}
