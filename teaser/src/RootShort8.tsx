import React from 'react';
import {Composition} from 'remotion';
import {Short8, SHORT8_END} from './Short8';
import {H, W} from './theme';

export const RootShort8: React.FC = () => <Composition id="Short8" component={Short8} durationInFrames={SHORT8_END} fps={30} width={W} height={H} />;
