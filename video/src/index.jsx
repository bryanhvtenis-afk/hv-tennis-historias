import React from "react";
import { Composition, registerRoot } from "remotion";
import { Historia, ejemplo } from "./Historia.jsx";

const Root = () => (
  <Composition
    id="Historia"
    component={Historia}
    durationInFrames={300}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={ejemplo}
  />
);

registerRoot(Root);
