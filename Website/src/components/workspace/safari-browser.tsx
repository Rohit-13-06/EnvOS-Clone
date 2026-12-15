"use client";

import React from "react";
import {
  LightweightBrowser,
  LightweightBrowserProps,
} from "./lightweight-browser";

export interface SafariBrowserProps extends LightweightBrowserProps {}

/**
 * SafariBrowser wrapper upgraded to Lightweight Browser architecture.
 * Re-exported for backwards compatibility.
 */
export function SafariBrowser(props: SafariBrowserProps) {
  return <LightweightBrowser {...props} />;
}

export default SafariBrowser;
