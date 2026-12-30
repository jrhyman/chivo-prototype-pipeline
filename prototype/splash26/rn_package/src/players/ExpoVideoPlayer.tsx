import React from 'react';
import { useEventListener } from 'expo';
import { useVideoPlayer, VideoView } from 'expo-video';
import type { WelcomePlayerProps } from '../types';

/** Adapter for expo-video. Delete ReactNativeVideoPlayer.tsx if you use this one. */
export function ExpoVideoPlayer({ source, style, onFirstFrame, onTime, onEnd, onError }: WelcomePlayerProps) {
  const player = useVideoPlayer(source, (p) => {
    p.loop = false;
    p.muted = true;
    p.audioMixingMode = 'mixWithOthers'; // never interrupts the person's music
    p.timeUpdateEventInterval = 0.05;
    p.play();
  });
  useEventListener(player, 'timeUpdate', ({ currentTime }) => onTime(currentTime * 1000));
  useEventListener(player, 'playToEnd', () => onEnd());
  useEventListener(player, 'statusChange', ({ status }) => {
    if (status === 'error') onError();
  });
  return (
    <VideoView
      player={player}
      style={style}
      contentFit="cover"
      nativeControls={false}
      surfaceType="textureView" // Android: lets the still and the glass tray sit over the video
      onFirstFrameRender={onFirstFrame}
    />
  );
}
