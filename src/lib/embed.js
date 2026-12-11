// On veganbullerbyn.de the app sits in an iframe whose height follows the content: the WordPress page
// measures our document and sets the frame to that height, and the frame itself never scrolls.
// Three things break because of that:
//   - The page's script sets the frame to 0 px before it measures, on every change inside the app.
//     For that moment the page is shorter, the browser clamps the scroll position and the visitor
//     jumps up (seen on the live page, December 2026);
//   - position: fixed pop-ups are centred on the whole (tall) frame, often far off screen;
//   - window.scrollTo() does nothing, so after a tap the visitor stays at the bottom of the app.
// When the page around us is on the same origin (it is: /tiere-erkennungsapp/ on the same domain) we can
// reach it. We size the frame ourselves (height and min-height, so the 0 px moment has no effect),
// publish the visible part of the frame as --vp-top / --vp-h (used by .overlay in style.css) and scroll
// the page around us instead of our own window. Elsewhere (GitHub Pages, opened directly) nothing changes.

function findFrame() {
  try {
    if (window.self === window.top) return null;
    const frame = window.frameElement; // null when the parent is another origin
    if (!frame) return null;
    void window.parent.document.body; // throws when we may not read it
    return frame;
  } catch {
    return null;
  }
}

const frame = findFrame();

export function startEmbed() {
  if (!frame) return;
  const root = document.documentElement;
  const page = window.parent;
  root.classList.add('is-embedded');

  // Keep the frame exactly as tall as the app. The min-height is what matters: the page's own script
  // may set height to 0 px for a moment, the min-height keeps the page from getting shorter meanwhile.
  // Our observers are created before the page's (it adds its own on load), so they run first.
  const app = document.getElementById('app');
  const fit = () => {
    const height = Math.ceil(app.getBoundingClientRect().height);
    if (!height) return;
    const px = `${height}px`;
    if (frame.style.minHeight !== px) frame.style.minHeight = px;
    if (frame.style.height !== px) frame.style.height = px;
  };
  if ('ResizeObserver' in window) new ResizeObserver(fit).observe(app);
  window.addEventListener('load', fit);

  let raf = 0;
  const update = () => {
    raf = 0;
    const rect = frame.getBoundingClientRect();
    const top = Math.max(0, -rect.top);
    const bottom = Math.min(rect.height, page.innerHeight - rect.top);
    root.style.setProperty('--vp-top', `${Math.round(top)}px`);
    root.style.setProperty('--vp-h', `${Math.round(Math.max(240, bottom - top))}px`);
  };
  const schedule = () => {
    if (!raf) raf = page.requestAnimationFrame(update);
  };
  page.addEventListener('scroll', schedule, { passive: true });
  page.addEventListener('resize', schedule);
  // the frame's height changes whenever our content does
  if ('ResizeObserver' in window) new ResizeObserver(schedule).observe(frame);

  // On every change inside the app (a pop-up opening, a new question): fit the frame, and know where
  // the visitor is looking before the pop-up is painted.
  new MutationObserver(() => {
    fit();
    update();
  }).observe(document.body, { childList: true, subtree: true, attributes: true });
  update();
}

/** Bring the top of the app into view: our own window normally, the page around us in the iframe. */
export function scrollAppTop() {
  if (!frame) {
    window.scrollTo({ top: 0, behavior: 'smooth' });
    return;
  }
  const rect = frame.getBoundingClientRect();
  // only when the visitor has scrolled past the top of the app; leave room for the site's header
  if (rect.top < 0) {
    window.parent.scrollTo({ top: window.parent.scrollY + rect.top - 90, behavior: 'smooth' });
  }
}
