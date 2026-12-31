import "@fontsource/figtree/400.css";
import "@fontsource/figtree/600.css";
import "katex/dist/katex.min.css";
import "./theme.css";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./App";
import { takeKeyFromAddress } from "./pageKey";

takeKeyFromAddress();
createRoot(document.getElementById("root")!).render(<StrictMode><App /></StrictMode>);
