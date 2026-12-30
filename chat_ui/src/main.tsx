import "@fontsource/ibm-plex-sans/400.css";
import "@fontsource/ibm-plex-sans/600.css";
import "./theme.css";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./App";
import { takeKeyFromAddress } from "./pageKey";

takeKeyFromAddress();
createRoot(document.getElementById("root")!).render(<StrictMode><App /></StrictMode>);
