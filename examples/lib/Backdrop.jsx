import {AbsoluteFill} from 'remotion';

// A procedural stand-in for footage. Pass transparent to render the graphics alone.
export const Backdrop = ({transparent = false}) =>
  transparent ? null : (
    <AbsoluteFill
      style={{
        background:
          'radial-gradient(120% 90% at 70% 20%, #3d5a6c 0%, #22333f 45%, #101820 100%)',
      }}
    />
  );
