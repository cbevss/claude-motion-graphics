import {Composition, registerRoot} from 'remotion';
import {GridSpot} from '../advanced/GridSpot.jsx';
import landscape from '../advanced/landscape.resolved.json';
import {LowerThird} from '../basic/LowerThird.jsx';
import lowerThird from '../basic/cues.resolved.json';
import {Callout} from '../intermediate/Callout.jsx';
import {CalloutGsap} from '../intermediate/CalloutGsap.jsx';
import {StatCounter} from '../intermediate/StatCounter.jsx';
import callout from '../intermediate/callout.resolved.json';
import data from '../intermediate/stat.data.json';
import stat from '../intermediate/stat.resolved.json';

const timing = (resolved) => ({fps: resolved.fps, durationInFrames: resolved.durationInFrames});
const calloutProps = {title: 'Sealed gimbal', detail: 'Rated for driving rain', transparent: false};
const spotProps = {headline: 'Four ridges, one season', stat: '64 km restored in 2025', focusIndex: 5, transparent: false};

const Root = () => (
  <>
    <Composition id="LowerThird" component={LowerThird} width={1920} height={1080} {...timing(lowerThird)}
      defaultProps={{name: 'Mara Ellison', role: 'Lead Surveyor', preset: 'ebu-r95-graphics', transparent: false}} />
    <Composition id="Callout" component={Callout} width={1920} height={1080} {...timing(callout)} defaultProps={calloutProps} />
    <Composition id="CalloutGsap" component={CalloutGsap} width={1920} height={1080} {...timing(callout)} defaultProps={calloutProps} />
    <Composition id="StatCounter" component={StatCounter} width={1920} height={1080} {...timing(stat)}
      defaultProps={{...data, transparent: false}} />
    <Composition id="GridSpot" component={GridSpot} width={1920} height={1080} {...timing(landscape)} defaultProps={spotProps} />
    <Composition id="GridSpotVertical" component={GridSpot} width={1080} height={1920} {...timing(landscape)} defaultProps={spotProps} />
  </>
);

registerRoot(Root);
