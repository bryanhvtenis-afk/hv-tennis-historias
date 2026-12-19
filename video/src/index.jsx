import React from "react";
import { Composition, registerRoot } from "remotion";
import { ejemplo } from "./Historia.jsx";
import { Guion } from "./Guion.jsx";
import { duracionTotal } from "./plan.js";

const Root = () => (
  <Composition
    id="Historia"
    component={Guion}
    durationInFrames={300}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={ejemplo}
    calculateMetadata={({ props }) => ({ durationInFrames: duracionTotal(props) })}
  />
);

registerRoot(Root);
