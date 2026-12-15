"use client";

import React from "react";
import {
  LightweightBrowser,
  LightweightBrowserProps,
} from "./lightweight-browser";

export interface ChromeBrowserProps extends LightweightBrowserProps {}

/**
 * ChromeBrowser wrapper upgraded to Lightweight Browser architecture.
 * Re-exported for backwards compatibility.
 */
export function ChromeBrowser(props: ChromeBrowserProps) {
  return <LightweightBrowser {...props} />;
}

export default ChromeBrowser;
