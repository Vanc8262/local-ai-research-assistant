/* The words of an answer as the page shows them, for a line of the notes. Its source marks are left out: a line goes back
   to the model among other passages, where the same number is another source. */

/** Around the numbers of one [1, 2], and on a drawn formula, which holds what the model wrote for it. */
export const MARKS = "source-marks";
const WHOLE = `.${MARKS}, [data-raw]`; // taken whole or not at all

const INLINE = new Set(["STRONG", "EM", "DEL", "CODE", "SPAN", "SUP", "BUTTON"]); // the rest stands apart from the text around it
const MARK = "\0"; // never in an answer: the parser of Markdown replaces it
const RUN = `${MARK}(?:\\s*,?\\s*${MARK})*`;
const IN_BRACKETS = new RegExp(`\\(\\s*${RUN}\\s*\\)`, "g");
const IN_TEXT = new RegExp(`\\s*${RUN}\\s*`, "g");

/** The words in a range of an answer, or in all of it. */
export function wordsOf(answer: Element, range?: Range): string {
  const part = document.createRange();
  part.selectNodeContents(answer);
  if (range) {
    const around = (node: Node) => (node instanceof Element ? node : node.parentElement!).closest(WHOLE);
    const first = around(range.startContainer);
    const last = around(range.endContainer);
    if (first) part.setStartBefore(first);
    else part.setStart(range.startContainer, range.startOffset);
    if (last) part.setEndAfter(last);
    else if (answer.contains(range.endContainer)) part.setEnd(range.endContainer, range.endOffset);
  }
  return textIn(part.cloneContents()).replace(IN_BRACKETS, MARK)
    .replace(IN_TEXT, (run, at: number, all: string) => (/\s/.test(run) && !/^[.,;:!?)\]]/.test(all.charAt(at + run.length)) ? " " : ""));
}

function textIn(node: Node): string {
  if (!(node instanceof Element)) return node.hasChildNodes() ? [...node.childNodes].map(textIn).join("") : node.textContent ?? "";
  if (node.classList.contains(MARKS)) return MARK;
  const text = node.getAttribute("data-raw") ?? [...node.childNodes].map(textIn).join("");
  return INLINE.has(node.tagName) ? text : ` ${text} `;
}
