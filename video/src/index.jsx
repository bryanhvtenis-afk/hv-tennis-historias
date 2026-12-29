import React from "react";
import { Composition, registerRoot } from "remotion";
import { ejemplo } from "./Historia.jsx";
import { Guion } from "./Guion.jsx";
import { duracionTotal } from "./plan.js";
import { Repost } from "./Repost.jsx";

const Root = () => (
  <>
  <Composition
    id="Repost"
    component={Repost}
    durationInFrames={450}
    fps={30}
    width={1080}
    height={1920}
    defaultProps={{ gancho: "", cta: "", cta_accion: "", duracion: 15 }}
    calculateMetadata={({ props }) => ({ durationInFrames: Math.round(Math.min(15, props.duracion || 15) * 30) })}
  />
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
  </>
);

registerRoot(Root);
