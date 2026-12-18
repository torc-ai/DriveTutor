import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {clamp} from './components';
import {Examples6} from './Examples6';
import {Distill4} from './Distill4';
import {Stage4} from './Stage4';
import {C, FX} from './theme';
import {END, TITLE} from './timeline4';

// Depth layers behind everything: a heavily blurred road frame drifting slowly (parallax), a faint dot grid that
// moves at a different rate, and a vignette.
const Background: React.FC = () => {
  const f = useCurrentFrame();
  const drift = f / END;
  const imgOp = FX.bgImgOpacity * interpolate(f, [0, 30, TITLE.start - 20, TITLE.start], [0.1, 0.16, 0.16, 0.05], clamp);
  return (
    <AbsoluteFill style={{background: C.bg, overflow: 'hidden'}}>
      <Img
        src={staticFile('img/cam_front.jpg')}
        style={{position: 'absolute', left: -200, top: -100, width: 1480, height: 1550, objectFit: 'cover', filter: 'blur(48px) saturate(0.6)', opacity: imgOp, transform: `translate(${-60 * drift}px, ${-90 * drift}px) scale(${1.1 + 0.1 * drift})`}}
      />
      <div style={{position: 'absolute', inset: -200, ...FX.bgTexture, transform: `translate(${-30 * drift * FX.bgDrift}px, ${-160 * drift * FX.bgDrift}px)`}} />
      <div style={{position: 'absolute', inset: 0, background: FX.vignette}} />
    </AbsoluteFill>
  );
};

export const Teaser: React.FC = () => (
  <AbsoluteFill style={{background: C.bg}}>
    <Background />
    {/* r20: prompt + skills content shifted 100 px down and distill 40 px, for balanced top/bottom margins in the 1350 frame */}
    {/* r24: the r23 opening card was removed */}
    <AbsoluteFill style={{transform: 'translateY(100px)'}}>
      <Stage4 />
    </AbsoluteFill>
    <AbsoluteFill style={{transform: 'translateY(40px)'}}>
      <Distill4 />
    </AbsoluteFill>
    <Examples6 />
    {/* r14: end card (Title4) removed */}
  </AbsoluteFill>
);
