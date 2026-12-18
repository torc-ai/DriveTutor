import React from 'react';
import {Composition} from 'remotion';
import {Teaser} from './Teaser';
import {HarnessRoadFail, HarnessRoadSuccess, HarnessWhy, HR_FAIL_FRAMES, HR_H, HR_SUCCESS_FRAMES, HR_W, HW_FPS, HW_FRAMES, HW_H, HW_W} from './HarnessWhy';
import {DistillAnim, DA_FPS, DA_FRAMES, DA_H, DA_W} from './DistillAnim';
import {H, W} from './theme';
import {FPS} from './timeline';
import {END} from './timeline4';

// Revision 3 composition (round-2 source: src_r2/, round 1: src_r1/).
// HarnessWhy: the project page's "Why a driving harness" figure as a looping video.
// DistillAnim: the project page's teacher-student distillation figure, animated.
export const Root: React.FC = () => (
  <>
    <Composition id="Teaser" component={Teaser} durationInFrames={END} fps={FPS} width={W} height={H} />
    <Composition id="HarnessWhy" component={HarnessWhy} durationInFrames={HW_FRAMES} fps={HW_FPS} width={HW_W} height={HW_H} />
    {/* HarnessWhy's two roads on their own, for the skill discovery figure's Failures and Experiment boxes. */}
    <Composition id="HarnessRoadFail" component={HarnessRoadFail} durationInFrames={HR_FAIL_FRAMES} fps={HW_FPS} width={HR_W} height={HR_H} />
    <Composition id="HarnessRoadSuccess" component={HarnessRoadSuccess} durationInFrames={HR_SUCCESS_FRAMES} fps={HW_FPS} width={HR_W} height={HR_H} />
    <Composition id="DistillAnim" component={DistillAnim} durationInFrames={DA_FRAMES} fps={DA_FPS} width={DA_W} height={DA_H} />
  </>
);
