import { findIdiomsInText, getWordReadingHint, splitSyllables } from '/assets/word-hints.js';

const PDFJS_VERSION = '4.10.38';
const PDFJS_CDN = `https://cdn.jsdelivr.net/npm/pdfjs-dist@${PDFJS_VERSION}/build/pdf.min.mjs`;
const PDFJS_WORKER = `https://cdn.jsdelivr.net/npm/pdfjs-dist@${PDFJS_VERSION}/build/pdf.worker.min.mjs`;

let pdfjsLibPromise = null;

async function loadPdfJs() {
  if (!pdfjsLibPromise) {
    pdfjsLibPromise = import(PDFJS_CDN).then((mod) => {
      mod.GlobalWorkerOptions.workerSrc = PDFJS_WORKER;
      return mod;
    });
  }
  return pdfjsLibPromise;
}

/**
 * Virtualized continuous-scroll PDF.js viewer.
 * Creates lightweight page slots for the entire book so users can scroll smoothly
 * across pages while only keeping nearby pages rendered on canvas.
 */
export class PdfViewer {
  constructor({ stageEl, pagesContainerEl, onVisiblePageChange, onHighlightClick, onCardAnchorClick, onHintClick, onWordHintHover, onWordHintLeave, onWordHintSpeak, onPdfLinkClick }) {
    this.stageEl = stageEl;
    this.pagesContainerEl = pagesContainerEl;
    this.onVisiblePageChange = onVisiblePageChange;
    this.onHighlightClick = onHighlightClick;
    this.onCardAnchorClick = onCardAnchorClick;
    this.onHintClick = onHintClick;
    this.onWordHintHover = onWordHintHover;
    this.onWordHintLeave = onWordHintLeave;
    this.onWordHintSpeak = onWordHintSpeak;
    this.onPdfLinkClick = onPdfLinkClick;

    this.pdfDoc = null;
    this.currentPage = 1;
    this.scale = 1.25;
    this.baseWidth = 612;
    this.baseHeight = 792;
    this.slots = new Map();
    this.capturesByPage = new Map();
    this.cardAnchorsByPage = new Map();
    this.hintsByPage = new Map();
    this.glossaryMap = new Map();
    this.seenWordsMap = new Map(); // lowerTerm -> earliest capture across book sessions
    this.hintLevel = 'b1';
    this.autoHoverCoach = false; // Default: calm Key-E on-demand mode (no noisy popups while moving mouse)
    this.activeCardId = null;
    this.pulsingCardId = null;
    this.previewSelection = null; // { page, rects }
    this.hoveredWordHintKey = null;
    this.observer = null;
    this.scrollRaf = null;
    this.loadGeneration = 0;

    this.pagesContainerEl.addEventListener('mousemove', (ev) => {
      if (!this.autoHoverCoach) return;
      if (document.body.classList.contains('hints-hidden')) {
        if (this.hoveredWordHintKey) {
          this.hoveredWordHintKey = null;
          if (this.onWordHintLeave) this.onWordHintLeave();
        }
        return;
      }
      const slotEl = ev.target.closest('.pdf-page-slot');
      if (!slotEl) {
        if (this.hoveredWordHintKey) {
          this.hoveredWordHintKey = null;
          if (this.onWordHintLeave) this.onWordHintLeave();
        }
        return;
      }
      const p = Number(slotEl.dataset.page);
      const slot = this.slots.get(p);
      if (!slot || !slot.wordHints || !slot.wordHints.length) return;
      const hostRect = slotEl.getBoundingClientRect();
      if (!hostRect.width || !hostRect.height) return;
      const nx = (ev.clientX - hostRect.left) / hostRect.width;
      const ny = (ev.clientY - hostRect.top) / hostRect.height;

      const hit = slot.wordHints.find(
        (h) => nx >= h.x - 0.004 && nx <= h.x + h.w + 0.004 && ny >= h.y - 0.008 && ny <= h.y + h.h + 0.008
      );
      if (hit) {
        const key = `${p}:${hit.word}:${hit.x.toFixed(3)}:${hit.y.toFixed(3)}`;
        if (key !== this.hoveredWordHintKey) {
          this.hoveredWordHintKey = key;
          if (this.onWordHintHover) {
            const anchorRect = {
              left: hostRect.left + hit.x * hostRect.width,
              top: hostRect.top + hit.y * hostRect.height,
              right: hostRect.left + (hit.x + hit.w) * hostRect.width,
              bottom: hostRect.top + (hit.y + hit.h) * hostRect.height,
              width: hit.w * hostRect.width,
              height: hit.h * hostRect.height,
            };
            const hasHintAbove = slot.wordHints.some(
              (other) =>
                other !== hit &&
                other.y < hit.y &&
                hit.y - (other.y + other.h) < 0.055 &&
                !(other.x + other.w < hit.x - 0.04 || other.x > hit.x + hit.w + 0.04)
            );
            this.onWordHintHover(hit, anchorRect, { key, hasHintAbove });
          }
        }
      } else if (this.hoveredWordHintKey) {
        this.hoveredWordHintKey = null;
        if (this.onWordHintLeave) this.onWordHintLeave();
      }
    });

    this.pagesContainerEl.addEventListener('mouseleave', () => {
      if (this.hoveredWordHintKey) {
        this.hoveredWordHintKey = null;
        if (this.onWordHintLeave) this.onWordHintLeave();
      }
    });

    this.stageEl.addEventListener('scroll', () => {
      if (this.scrollRaf) return;
      this.scrollRaf = requestAnimationFrame(() => {
        this.scrollRaf = null;
        this._updateMostVisiblePage();
      });
    }, { passive: true });
  }

  get numPages() {
    return this.pdfDoc ? this.pdfDoc.numPages : 0;
  }

  async loadDocument(pdfUrl, initialScale = 1.25, initialPage = 1) {
    const gen = ++this.loadGeneration;
    this._teardownSlots();

    const pdfjsLib = await loadPdfJs();
    if (this.pdfDoc) {
      try { await this.pdfDoc.destroy(); } catch (_) {}
      this.pdfDoc = null;
    }

    const loadingTask = pdfjsLib.getDocument({
      url: pdfUrl,
      disableRange: false,
      disableStream: false,
    });
    const doc = await loadingTask.promise;
    if (gen !== this.loadGeneration) {
      try { await doc.destroy(); } catch (_) {}
      return 0;
    }

    this.pdfDoc = doc;
    this.scale = initialScale;
    const firstPage = await doc.getPage(Math.min(Math.max(1, initialPage), doc.numPages));
    const vp = firstPage.getViewport({ scale: 1.0 });
    this.baseWidth = vp.width;
    this.baseHeight = vp.height;

    this._buildAllSlots();
    const targetPage = Math.max(1, Math.min(doc.numPages, initialPage));
    this.currentPage = targetPage;
    this.scrollToPage(targetPage, 'auto');
    await this.renderPage(targetPage);
    if (targetPage < doc.numPages) {
      this.renderPage(targetPage + 1).catch(() => {});
    }
    return doc.numPages;
  }

  _teardownSlots() {
    if (this.observer) {
      this.observer.disconnect();
      this.observer = null;
    }
    this.slots.clear();
    this.pagesContainerEl.innerHTML = '';
  }

  _buildAllSlots() {
    this._teardownSlots();
    if (!this.pdfDoc) return;

    this.pagesContainerEl.style.setProperty('--pdf-scale', String(this.scale));
    const w = Math.floor(this.baseWidth * this.scale);
    const h = Math.floor(this.baseHeight * this.scale);
    const frag = document.createDocumentFragment();

    for (let p = 1; p <= this.pdfDoc.numPages; p++) {
      const slotEl = document.createElement('div');
      slotEl.className = 'pdf-page-slot';
      slotEl.dataset.page = String(p);
      slotEl.style.width = `${w}px`;
      slotEl.style.height = `${h}px`;

      const badge = document.createElement('span');
      badge.className = 'pdf-page-badge';
      badge.textContent = `p.${p}`;

      const placeholder = document.createElement('div');
      placeholder.className = 'pdf-page-placeholder';
      placeholder.textContent = `Page ${p}`;

      const canvas = document.createElement('canvas');
      const textLayer = document.createElement('div');
      textLayer.className = 'textLayer';
      const highlightLayer = document.createElement('div');
      highlightLayer.className = 'highlight-layer';
      const wordHintsLayer = document.createElement('div');
      wordHintsLayer.className = 'word-hints-layer';
      const linkLayer = document.createElement('div');
      linkLayer.className = 'link-layer';
      const hintsLayer = document.createElement('div');
      hintsLayer.className = 'hints-layer';

      slotEl.append(placeholder, canvas, textLayer, highlightLayer, wordHintsLayer, linkLayer, hintsLayer, badge);
      frag.appendChild(slotEl);

      this.slots.set(p, {
        el: slotEl,
        canvas,
        textLayer,
        highlightLayer,
        wordHintsLayer,
        linkLayer,
        hintsLayer,
        placeholder,
        wordHints: [],
        renderedScale: null,
        rendering: false,
      });
    }

    this.pagesContainerEl.appendChild(frag);

    this.observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            const p = Number(entry.target.dataset.page);
            this.renderPage(p).catch(() => {});
          }
        }
      },
      { root: this.stageEl, rootMargin: '900px 0px', threshold: 0.01 }
    );

    for (const slot of this.slots.values()) {
      this.observer.observe(slot.el);
    }
  }

  async setScale(newScale) {
    if (!this.pdfDoc) return;
    const anchorPage = this.currentPage;
    this.scale = Math.max(0.75, Math.min(2.5, Number(newScale.toFixed(2))));
    this.pagesContainerEl.style.setProperty('--pdf-scale', String(this.scale));

    const w = Math.floor(this.baseWidth * this.scale);
    const h = Math.floor(this.baseHeight * this.scale);

    for (const slot of this.slots.values()) {
      slot.renderedScale = null;
      slot.el.classList.remove('is-rendered');
      slot.el.style.width = `${w}px`;
      slot.el.style.height = `${h}px`;
      slot.canvas.width = 0;
      slot.canvas.height = 0;
      slot.textLayer.innerHTML = '';
      slot.highlightLayer.innerHTML = '';
      slot.wordHintsLayer.innerHTML = '';
      slot.wordHints = [];
      slot.linkLayer.innerHTML = '';
      slot.hintsLayer.innerHTML = '';
      slot.placeholder.style.display = 'flex';
    }

    this.scrollToPage(anchorPage, 'auto');
    await this.renderPage(anchorPage);
    if (anchorPage > 1) this.renderPage(anchorPage - 1).catch(() => {});
    if (anchorPage < this.pdfDoc.numPages) this.renderPage(anchorPage + 1).catch(() => {});
  }

  async computeFitWidthScale(pageNum, availableWidth) {
    if (!this.pdfDoc) return 1.25;
    const page = await this.pdfDoc.getPage(Math.min(Math.max(1, pageNum), this.pdfDoc.numPages));
    const baseViewport = page.getViewport({ scale: 1.0 });
    const target = Math.max(360, availableWidth - 56);
    return Math.max(0.75, Math.min(2.5, Number((target / baseViewport.width).toFixed(2))));
  }

  scrollToPage(pageNum, behavior = 'smooth') {
    if (!this.pdfDoc) return;
    const clamped = Math.max(1, Math.min(this.pdfDoc.numPages, pageNum));
    const slot = this.slots.get(clamped);
    if (!slot) return;
    this.currentPage = clamped;
    const top = Math.max(0, slot.el.offsetTop - 16);
    this.stageEl.scrollTo({ top, behavior });
    this.renderPage(clamped).catch(() => {});
    if (clamped < this.pdfDoc.numPages) {
      this.renderPage(clamped + 1).catch(() => {});
    }
    this._pruneDistantPages(clamped);
  }

  async renderPage(pageNum) {
    if (!this.pdfDoc) return;
    const slot = this.slots.get(pageNum);
    if (!slot) return;
    const targetScale = this.scale;
    const gen = this.loadGeneration;
    if (slot.rendering || slot.renderedScale === targetScale) return;

    slot.rendering = true;
    try {
      const pdfjsLib = await loadPdfJs();
      const page = await this.pdfDoc.getPage(pageNum);
      if (gen !== this.loadGeneration || this.scale !== targetScale) return;

      const viewport = page.getViewport({ scale: targetScale });
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const cssW = Math.floor(viewport.width);
      const cssH = Math.floor(viewport.height);

      slot.el.style.width = `${cssW}px`;
      slot.el.style.height = `${cssH}px`;
      slot.canvas.width = Math.floor(cssW * dpr);
      slot.canvas.height = Math.floor(cssH * dpr);
      slot.canvas.style.width = `${cssW}px`;
      slot.canvas.style.height = `${cssH}px`;

      const ctx = slot.canvas.getContext('2d');
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      await page.render({ canvasContext: ctx, viewport }).promise;
      if (gen !== this.loadGeneration || this.scale !== targetScale) return;

      slot.textLayer.innerHTML = '';
      slot.textLayer.style.setProperty('--scale-factor', String(viewport.scale));
      const textContent = await page.getTextContent();
      if (gen !== this.loadGeneration || this.scale !== targetScale) return;

      const textLayer = new pdfjsLib.TextLayer({
        textContentSource: textContent,
        container: slot.textLayer,
        viewport,
      });
      await textLayer.render();
      if (gen !== this.loadGeneration || this.scale !== targetScale) return;

      slot.renderedScale = targetScale;
      slot.placeholder.style.display = 'none';
      slot.el.classList.add('is-rendered');
      this._renderHighlightsForSlot(pageNum, slot);
      this._renderWordHintsForSlot(pageNum, slot);
      this._renderLinksForSlot(pageNum, page, viewport, slot, gen).catch(() => {});
      this._renderHintsAndAnchorsForSlot(pageNum, slot);
    } finally {
      slot.rendering = false;
    }
  }

  _pruneDistantPages(centerPage) {
    for (const [p, slot] of this.slots.entries()) {
      if (slot.renderedScale !== null && Math.abs(p - centerPage) > 8) {
        slot.renderedScale = null;
        slot.el.classList.remove('is-rendered');
        slot.canvas.width = 0;
        slot.canvas.height = 0;
        slot.textLayer.innerHTML = '';
        slot.highlightLayer.innerHTML = '';
        slot.wordHintsLayer.innerHTML = '';
        slot.wordHints = [];
        slot.linkLayer.innerHTML = '';
        slot.hintsLayer.innerHTML = '';
        slot.placeholder.style.display = 'flex';
      }
    }
  }

  _updateMostVisiblePage() {
    if (!this.pdfDoc || this.slots.size === 0) return;
    const targetY = this.stageEl.scrollTop + this.stageEl.clientHeight * 0.28;
    let bestPage = this.currentPage;
    let bestDist = Infinity;

    // Fast binary-ish scan around currentPage, falling back to full scan on large scrollbar drags
    for (const [p, slot] of this.slots.entries()) {
      const top = slot.el.offsetTop;
      const bottom = top + slot.el.offsetHeight;
      if (targetY >= top && targetY <= bottom) {
        bestPage = p;
        break;
      }
      const mid = (top + bottom) / 2;
      const dist = Math.abs(mid - targetY);
      if (dist < bestDist) {
        bestDist = dist;
        bestPage = p;
      }
    }

    if (bestPage !== this.currentPage) {
      this.currentPage = bestPage;
      this._pruneDistantPages(bestPage);
      if (this.onVisiblePageChange) this.onVisiblePageChange(bestPage);
    }
  }

  setCaptures(captures = []) {
    this.capturesByPage.clear();
    for (const item of captures) {
      const list = this.capturesByPage.get(item.page) || [];
      list.push(item);
      this.capturesByPage.set(item.page, list);
    }
    for (const [p, slot] of this.slots.entries()) {
      if (slot.renderedScale !== null) {
        this._renderHighlightsForSlot(p, slot);
      }
    }
  }

  async _resolveAnnotationTargetPage(dest) {
    if (!this.pdfDoc || !dest) return null;
    try {
      const explicit = typeof dest === 'string' ? await this.pdfDoc.getDestination(dest) : dest;
      if (!Array.isArray(explicit) || !explicit.length) return null;
      const ref = explicit[0];
      if (typeof ref === 'number') return ref + 1;
      if (ref && typeof ref === 'object') {
        const idx = await this.pdfDoc.getPageIndex(ref);
        return idx + 1;
      }
    } catch (_) {}
    return null;
  }

  async _renderLinksForSlot(pageNum, page, viewport, slot, gen) {
    slot.linkLayer.innerHTML = '';
    if (!this.pdfDoc || gen !== this.loadGeneration) return;
    let annotations = [];
    try {
      annotations = await page.getAnnotations({ intent: 'display' });
    } catch (_) {
      return;
    }
    if (gen !== this.loadGeneration || slot.renderedScale === null) return;

    const frag = document.createDocumentFragment();
    for (const ann of annotations) {
      if (!ann || ann.subtype !== 'Link' || !Array.isArray(ann.rect) || ann.rect.length !== 4) continue;
      const rect = viewport.convertToViewportRectangle(ann.rect);
      const left = Math.min(rect[0], rect[2]);
      const right = Math.max(rect[0], rect[2]);
      const top = Math.min(rect[1], rect[3]);
      const bottom = Math.max(rect[1], rect[3]);
      const w = right - left;
      const h = bottom - top;
      if (w < 4 || h < 4 || !viewport.width || !viewport.height) continue;

      const xPct = (left / viewport.width) * 100;
      const yPct = (top / viewport.height) * 100;
      const wPct = (w / viewport.width) * 100;
      const hPct = (h / viewport.height) * 100;

      const rawUrl = ann.url || ann.unsafeUrl || '';
      if (rawUrl && /^https?:\/\//i.test(rawUrl)) {
        const a = document.createElement('a');
        a.className = 'pdf-link-hotspot is-external';
        a.href = rawUrl;
        a.target = '_blank';
        a.rel = 'noopener noreferrer';
        a.style.left = `${xPct}%`;
        a.style.top = `${yPct}%`;
        a.style.width = `${wPct}%`;
        a.style.height = `${hPct}%`;
        a.title = `Open external link: ${rawUrl}`;
        a.addEventListener('mousedown', (ev) => ev.stopPropagation());
        a.addEventListener('click', (ev) => ev.stopPropagation());
        frag.appendChild(a);
        continue;
      }

      if (ann.dest) {
        const targetPage = await this._resolveAnnotationTargetPage(ann.dest);
        if (gen !== this.loadGeneration) return;
        if (!targetPage) continue;
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'pdf-link-hotspot is-internal';
        btn.style.left = `${xPct}%`;
        btn.style.top = `${yPct}%`;
        btn.style.width = `${wPct}%`;
        btn.style.height = `${hPct}%`;
        btn.dataset.targetPage = String(targetPage);
        btn.title = `Jump to p.${targetPage} (PDF link)`;
        btn.addEventListener('mousedown', (ev) => ev.stopPropagation());
        btn.addEventListener('click', (ev) => {
          ev.stopPropagation();
          ev.preventDefault();
          if (this.onPdfLinkClick) {
            this.onPdfLinkClick({ type: 'internal', targetPage, fromPage: pageNum });
          }
        });
        frag.appendChild(btn);
      }
    }

    if (gen === this.loadGeneration && slot.renderedScale !== null) {
      slot.linkLayer.appendChild(frag);
    }
  }

  setAutoHoverCoach(enabled) {
    this.autoHoverCoach = Boolean(enabled);
    if (!this.autoHoverCoach && this.hoveredWordHintKey) {
      this.hoveredWordHintKey = null;
      if (this.onWordHintLeave) this.onWordHintLeave();
    }
  }

  getWordHintAtPoint(clientX, clientY) {
    const elUnder = document.elementFromPoint(clientX, clientY);
    const slotEl = elUnder && elUnder.closest ? elUnder.closest('.pdf-page-slot') : null;
    if (!slotEl || !this.pagesContainerEl.contains(slotEl)) return null;

    const p = Number(slotEl.dataset.page);
    const slot = this.slots.get(p);
    if (!slot) return null;
    const hostRect = slotEl.getBoundingClientRect();
    if (!hostRect.width || !hostRect.height) return null;

    const nx = (clientX - hostRect.left) / hostRect.width;
    const ny = (clientY - hostRect.top) / hostRect.height;

    // 1. Check pre-computed hinted words / idioms / seen-before badges first
    const hit = (slot.wordHints || []).find(
      (h) => nx >= h.x - 0.008 && nx <= h.x + h.w + 0.008 && ny >= h.y - 0.01 && ny <= h.y + h.h + 0.01
    );
    if (hit) {
      const key = `${p}:${hit.word}:${hit.x.toFixed(3)}:${hit.y.toFixed(3)}`;
      const anchorRect = {
        left: hostRect.left + hit.x * hostRect.width,
        top: hostRect.top + hit.y * hostRect.height,
        right: hostRect.left + (hit.x + hit.w) * hostRect.width,
        bottom: hostRect.top + (hit.y + hit.h) * hostRect.height,
        width: hit.w * hostRect.width,
        height: hit.h * hostRect.height,
      };
      return { hit, anchorRect, meta: { key, hasHintAbove: false, pinned: true } };
    }

    // 2. Fallback: allow pressing E on ANY English word under the mouse cursor
    const pt = this.getCaretPoint(clientX, clientY);
    if (!pt) return null;
    const payload = this.buildRangePayload(pt, pt);
    if (!payload || !payload.term) return null;
    const cleanWord = payload.term.replace(/^[^A-Za-z]+|[^A-Za-z]+$/g, '');
    if (!cleanWord) return null;

    const computed = getWordReadingHint(cleanWord, this.glossaryMap, 'a1');
    const syl = splitSyllables(cleanWord);
    const dynamicHint = computed || {
      kind: 'word',
      word: cleanWord,
      guide: syl.length > 1 ? syl.join('·') : cleanWord.toLowerCase(),
      ipa: '',
      arabicHint: '',
      techMeaning: '',
      confusionTip: '',
      tip: syl.length > 1 ? `${syl.length} syllables — click word to see full dictionary + Arabic` : 'Click word to see full dictionary + Arabic',
      tier: 'syllable',
      priority: 1,
    };
    const r = payload.clientRect;
    return {
      hit: dynamicHint,
      anchorRect: {
        left: r.left,
        top: r.top,
        right: r.right,
        bottom: r.bottom,
        width: r.width,
        height: r.height,
      },
      meta: { key: `${p}:${cleanWord}:${Math.round(r.left)}:${Math.round(r.top)}`, hasHintAbove: false, pinned: true },
    };
  }

  setHintLevel(level = 'b1') {
    const normalized = level === 'a1' || level === 'c1' ? level : 'b1';
    this.hintLevel = normalized;
    for (const [pageNum, slot] of this.slots.entries()) {
      if (slot.renderedScale !== null) {
        this._renderWordHintsForSlot(pageNum, slot);
      }
    }
    return this.getWordHintCount(this.currentPage);
  }

  getWordHintCount(pageNum = this.currentPage) {
    const slot = this.slots.get(Number(pageNum));
    return slot && Array.isArray(slot.wordHints) ? slot.wordHints.length : 0;
  }

  getVisibleSnippet(pageNum = this.currentPage) {
    const slot = this.slots.get(Number(pageNum));
    if (!slot || !slot.textLayer) return '';
    const stageRect = this.stageEl.getBoundingClientRect();
    const lines = [];
    for (const span of slot.textLayer.querySelectorAll('span')) {
      const txt = (span.textContent || '').trim();
      if (txt.length < 4) continue;
      const r = span.getBoundingClientRect();
      if (r.bottom >= stageRect.top + 20 && r.top <= stageRect.bottom - 20) {
        lines.push(txt);
        if (lines.join(' ').length >= 130) break;
      }
    }
    return lines.join(' ').replace(/\s+/g, ' ').trim().slice(0, 160);
  }

  getPageScrollRatio(pageNum = this.currentPage) {
    const slot = this.slots.get(Number(pageNum));
    if (!slot || !slot.el) return 0;
    const slotTop = slot.el.offsetTop;
    const slotHeight = Math.max(1, slot.el.offsetHeight);
    const ratio = (this.stageEl.scrollTop - slotTop) / slotHeight;
    return Math.max(0, Math.min(1, Number(ratio.toFixed(4))));
  }

  scrollToPageRatio(pageNum, ratio = 0, behavior = 'auto') {
    const clamped = Math.max(1, Math.min(this.numPages || 1, Number(pageNum) || 1));
    const slot = this.slots.get(clamped);
    if (!slot) return;
    const r = Math.max(0, Math.min(0.95, Number(ratio) || 0));
    const top = Math.max(0, slot.el.offsetTop + slot.el.offsetHeight * r - 12);
    this.currentPage = clamped;
    this.stageEl.scrollTo({ top, behavior });
    this._scheduleVisibleRender();
  }

  setGlossary(entries = []) {
    this.glossaryMap.clear();
    for (const entry of entries) {
      const key = String(entry.term || '').trim().toLowerCase();
      if (key) this.glossaryMap.set(key, entry);
    }
    for (const [p, slot] of this.slots.entries()) {
      if (slot.renderedScale !== null) {
        this._renderWordHintsForSlot(p, slot);
      }
    }
  }

  setAllTrackCaptures(captures = []) {
    this.seenWordsMap.clear();
    for (const cap of captures) {
      const key = String(cap.term || '').trim().toLowerCase();
      if (!key || key.includes(' ')) continue;
      const existing = this.seenWordsMap.get(key);
      if (!existing || (Number(cap.page) || 99999) < (Number(existing.page) || 99999)) {
        this.seenWordsMap.set(key, cap);
      }
    }
    for (const [p, slot] of this.slots.entries()) {
      if (slot.renderedScale !== null) {
        this._renderWordHintsForSlot(p, slot);
      }
    }
  }

  _renderWordHintsForSlot(pageNum, slot) {
    slot.wordHintsLayer.innerHTML = '';
    slot.wordHints = [];
    const hostRect = slot.el.getBoundingClientRect();
    if (!hostRect.width || !hostRect.height) return;

    const currentPageCapturedTerms = new Set(
      (this.capturesByPage.get(pageNum) || []).map((c) => String(c.term || '').trim().toLowerCase())
    );
    const seenOnPage = new Set();
    const seenIdiomsOnPage = new Set();
    const candidates = [];
    const textBoxes = [];
    const wordRe = /[A-Za-z]{4,}/g;

    for (const span of slot.textLayer.querySelectorAll('span')) {
      const node = span.firstChild;
      if (!node || node.nodeType !== Node.TEXT_NODE) continue;
      const text = node.textContent || '';
      if (!text.trim()) continue;
      const sr = span.getBoundingClientRect();
      if (sr.width > 2 && sr.height > 2) {
        textBoxes.push({
          x: (sr.left - hostRect.left) / hostRect.width,
          y: (sr.top - hostRect.top) / hostRect.height,
          w: sr.width / hostRect.width,
          h: sr.height / hostRect.height,
        });
      }
      if (text.length < 4) continue;

      // 1. Scan for English Idioms & Phrasal Verbs
      for (const idiom of findIdiomsInText(text)) {
        const ikey = idiom.phrase.toLowerCase();
        if (seenIdiomsOnPage.has(ikey)) continue;
        const range = document.createRange();
        range.setStart(node, idiom.start);
        range.setEnd(node, idiom.end);
        const r = range.getBoundingClientRect();
        if (r.width < 18 || r.height < 6 || r.height > 44) continue;
        const x = (r.left - hostRect.left) / hostRect.width;
        const y = (r.top - hostRect.top) / hostRect.height;
        const w = r.width / hostRect.width;
        const h = r.height / hostRect.height;
        if (x < 0.03 || x + w > 0.97 || y < 0.05 || y + h > 0.95) continue;
        seenIdiomsOnPage.add(ikey);
        candidates.push({
          kind: 'idiom',
          word: idiom.phrase,
          guide: 'Idiom / Phrase',
          ipa: '',
          arabicHint: idiom.arabic,
          techMeaning: '',
          confusionTip: '',
          tip: idiom.meaning,
          tier: 'idiom',
          priority: 4.5,
          x, y, w, h,
        });
      }

      // 2. Scan individual words for Seen-Before Recall, Glossary, Tricky Pronunciation, Confusion Pairs & Tech Terms
      wordRe.lastIndex = 0;
      let match;
      while ((match = wordRe.exec(text)) !== null) {
        const raw = match[0];
        const lower = raw.toLowerCase();
        if (seenOnPage.has(lower)) continue;

        const seenCap = this.seenWordsMap.get(lower);
        const isCrossPageSeen =
          seenCap &&
          Number(seenCap.page) !== Number(pageNum) &&
          !currentPageCapturedTerms.has(lower);

        const baseHint = getWordReadingHint(raw, this.glossaryMap, this.hintLevel);
        if (!baseHint && !isCrossPageSeen) continue;

        const range = document.createRange();
        range.setStart(node, match.index);
        range.setEnd(node, match.index + raw.length);
        const r = range.getBoundingClientRect();
        if (r.width < 12 || r.height < 6 || r.height > 44) continue;

        const x = (r.left - hostRect.left) / hostRect.width;
        const y = (r.top - hostRect.top) / hostRect.height;
        const w = r.width / hostRect.width;
        const h = r.height / hostRect.height;
        if (x < 0.03 || x + w > 0.97 || y < 0.05 || y + h > 0.95) continue;

        seenOnPage.add(lower);
        if (isCrossPageSeen) {
          const seenLabel = seenCap.chapter ? `Ch ${seenCap.chapter}` : `p.${seenCap.page}`;
          candidates.push({
            kind: 'seen',
            word: raw,
            guide: (baseHint && baseHint.guide) || seenCap.syllables || raw,
            ipa: seenCap.ipa || (baseHint && baseHint.ipa) || '',
            arabicHint: seenCap.arabicHint || (baseHint && baseHint.arabicHint) || '',
            techMeaning: seenCap.techMeaning || (baseHint && baseHint.techMeaning) || '',
            confusionTip: (baseHint && baseHint.confusionTip) || '',
            tip: seenCap.meaning || (baseHint && baseHint.tip) || `Captured earlier in ${seenLabel} (p.${seenCap.page})`,
            seenMeta: `Seen in ${seenLabel} · p.${seenCap.page}`,
            seenChip: `↻ ${seenLabel}`,
            tier: 'seen',
            priority: 5,
            x, y, w, h,
          });
        } else {
          candidates.push({ ...baseHint, x, y, w, h });
        }
      }
    }

    if (!candidates.length) return;

    // Prioritize seen-before recall, idioms, curated glossary & tricky words; density scales sharply with CEFR hintLevel
    candidates.sort((a, b) => b.priority - a.priority || a.y - b.y);
    const maxHints = this.hintLevel === 'a1' ? 40 : this.hintLevel === 'c1' ? 6 : 14;
    const chosen = candidates.slice(0, maxHints);
    slot.wordHints = chosen;

    const placedRubies = [];
    const MAX_RUBIES = this.hintLevel === 'a1' ? 12 : this.hintLevel === 'c1' ? 4 : 6;
    const frag = document.createDocumentFragment();

    // Compute actual right edge of body text on this page so margin pills stay strictly in empty margin
    let bodyRightEdge = 0;
    for (const tb of textBoxes) {
      if (tb.y > 0.06 && tb.y < 0.94 && tb.x + tb.w < 0.96) {
        bodyRightEdge = Math.max(bodyRightEdge, tb.x + tb.w);
      }
    }
    const marginLeft = bodyRightEdge + 0.014;
    const marginWidth = Math.max(0, 0.985 - marginLeft);

    const overlapsText = (rx, ry, rw, rh) => {
      const padX = Math.max(0.006, 5 / Math.max(200, hostRect.width));
      const padY = Math.max(0.005, 5 / Math.max(200, hostRect.height));
      for (const tb of textBoxes) {
        if (
          rx - padX < tb.x + tb.w &&
          rx + rw + padX > tb.x &&
          ry - padY < tb.y + tb.h &&
          ry + rh + padY > tb.y
        ) {
          return true;
        }
      }
      return false;
    };

    const overlapsPlaced = (rx, ry, rw, rh) =>
      placedRubies.some(
        (p) => rx < p.x + p.w + 0.008 && rx + rw + 0.008 > p.x && ry < p.y + p.h + 0.006 && ry + rh + 0.006 > p.y
      );

    for (const item of chosen) {
      const mark = document.createElement('div');
      const tierCls =
        item.tier === 'seen'
          ? 'is-seen'
          : item.tier === 'idiom'
            ? 'is-idiom'
            : item.tier === 'tricky'
              ? 'is-tricky'
              : 'is-syllable';
      mark.className = `word-hint-mark ${tierCls}`;
      mark.style.left = `${item.x * 100}%`;
      mark.style.top = `${item.y * 100}%`;
      mark.style.width = `${item.w * 100}%`;
      mark.style.height = `${item.h * 100}%`;
      frag.appendChild(mark);

      // Float compact zoom-scaled ruby chip ONLY in genuinely empty whitespace (never overlapping ANY text!)
      const chipText = item.tier === 'seen' ? item.seenChip : item.tier === 'tricky' ? item.guide : '';
      if (chipText && placedRubies.length < MAX_RUBIES && item.y > 0.07) {
        const effScale = Math.max(0.65, Math.min(2.5, this.scale || 1));
        const chipPxH = Math.ceil(15 * effScale + 4);
        const chipPxW = Math.ceil((chipText.length * 5.8 + 14) * effScale);
        const chipH = chipPxH / Math.max(200, hostRect.height);
        const chipW = Math.min(0.28, chipPxW / Math.max(200, hostRect.width));
        const gapY = Math.max(0.004, 4 / Math.max(200, hostRect.height));

        // Candidate 1: Directly above word ONLY if empty gap exists above it (e.g., paragraph first line / heading)
        const aboveX = Math.max(0.03, Math.min(0.97 - chipW, item.x));
        const aboveY = item.y - chipH - gapY;
        // Candidate 2: Directly below word ONLY if empty gap exists below it (e.g., paragraph last line)
        const belowY = item.y + item.h + gapY;
        // Candidate 3: Right page margin aligned with THIS line's empty space (never clips or truncates!)
        let lineRightEdge = bodyRightEdge;
        const lineSpans = textBoxes.filter((tb) => tb.y < item.y + item.h + 0.015 && tb.y + tb.h > item.y - 0.015);
        if (lineSpans.length) {
          lineRightEdge = Math.max(...lineSpans.map((tb) => tb.x + tb.w));
        }
        const mLeft = Math.min(marginLeft, lineRightEdge + 0.012);
        const mAvailW = Math.max(0, 0.99 - mLeft);
        const mNeedsWrap = chipW > mAvailW && mAvailW >= 0.08;
        const mBoxW = Math.min(chipW, mAvailW);
        const mBoxH = mNeedsWrap ? chipH * 1.9 : chipH;

        const canPlaceAbove = aboveY > 0.04 && !overlapsText(aboveX, aboveY, chipW, chipH) && !overlapsPlaced(aboveX, aboveY, chipW, chipH);
        const canPlaceBelow = belowY + chipH < 0.96 && !overlapsText(aboveX, belowY, chipW, chipH) && !overlapsPlaced(aboveX, belowY, chipW, chipH);
        const canPlaceMargin =
          mAvailW >= 0.08 &&
          !overlapsText(mLeft, item.y, mBoxW, mBoxH) &&
          !overlapsPlaced(mLeft, item.y, mBoxW, mBoxH);

        let placement = null;
        if (canPlaceAbove) {
          placement = { x: aboveX, y: aboveY, w: chipW, h: chipH, mode: 'inline' };
        } else if (canPlaceBelow) {
          placement = { x: aboveX, y: belowY, w: chipW, h: chipH, mode: 'inline' };
        } else if (canPlaceMargin) {
          placement = { x: mLeft, y: item.y, w: mBoxW, h: mBoxH, maxW: mAvailW, mode: 'margin' };
        }

        if (placement) {
          placedRubies.push(placement);
          const ruby = document.createElement('button');
          ruby.type = 'button';
          ruby.className = `word-hint-ruby ${item.tier === 'seen' ? 'is-seen-ruby' : ''} ${placement.mode === 'margin' ? 'is-margin-ruby' : ''}`;
          ruby.style.left = `${placement.x * 100}%`;
          ruby.style.top = `${placement.y * 100}%`;
          if (placement.mode === 'margin') {
            ruby.style.maxWidth = `${(placement.maxW - 0.004) * 100}%`;
          }
          ruby.textContent = chipText;
          ruby.title = `${item.word}: ${item.seenMeta || item.guide} — Click to hear Google Voice`;
          ruby.addEventListener('mousedown', (ev) => ev.stopPropagation());
          ruby.addEventListener('click', (ev) => {
            ev.stopPropagation();
            if (this.onWordHintSpeak) this.onWordHintSpeak(item.word);
          });
          frag.appendChild(ruby);
        }
      }
    }

    slot.wordHintsLayer.appendChild(frag);
  }

  setCardsAndHints(cards = [], hints = [], activeCardId = null) {
    this.cardAnchorsByPage.clear();
    for (const card of cards) {
      if (!card.pdfAnchor || !card.pdfAnchor.page) continue;
      const p = Number(card.pdfAnchor.page);
      const list = this.cardAnchorsByPage.get(p) || [];
      list.push(card);
      this.cardAnchorsByPage.set(p, list);
    }
    this.hintsByPage.clear();
    for (const hint of hints) {
      const p = Number(hint.page);
      const list = this.hintsByPage.get(p) || [];
      list.push(hint);
      this.hintsByPage.set(p, list);
    }
    this.activeCardId = activeCardId;
    for (const [p, slot] of this.slots.entries()) {
      if (slot.renderedScale !== null) {
        this._renderHintsAndAnchorsForSlot(p, slot);
      }
    }
  }

  highlightCardAnchor(cardId, pageNum) {
    this.activeCardId = cardId;
    this.pulsingCardId = cardId;
    const slot = this.slots.get(pageNum);
    if (slot && slot.renderedScale !== null) {
      this._renderHintsAndAnchorsForSlot(pageNum, slot);
    }
    setTimeout(() => {
      if (this.pulsingCardId === cardId) {
        this.pulsingCardId = null;
        const s = this.slots.get(pageNum);
        if (s && s.renderedScale !== null) this._renderHintsAndAnchorsForSlot(pageNum, s);
      }
    }, 2400);
  }

  _renderHintsAndAnchorsForSlot(pageNum, slot) {
    slot.hintsLayer.innerHTML = '';

    // 1. Deterministic Card Anchor lines & clickable pins
    const cards = this.cardAnchorsByPage.get(pageNum) || [];
    for (const card of cards) {
      const anchor = card.pdfAnchor;
      const isActive = card.id === this.activeCardId;
      const isPulsing = card.id === this.pulsingCardId;
      let pinTopPct = 8;

      if (Array.isArray(anchor.rects) && anchor.rects.length > 0) {
        pinTopPct = Math.max(4, Math.min(90, anchor.rects[0].y * 100));
        for (const rect of anchor.rects) {
          const box = document.createElement('div');
          box.className =
            'card-anchor-highlight' +
            (isActive ? ' is-active' : '') +
            (isPulsing ? ' is-pulsing' : '');
          box.style.left = `${rect.x * 100}%`;
          box.style.top = `${rect.y * 100}%`;
          box.style.width = `${rect.w * 100}%`;
          box.style.height = `${rect.h * 100}%`;
          box.title = `Flashcard: ${card.tipNumber ? `Tip ${card.tipNumber} — ` : ''}${card.tipName}`;
          box.dataset.cardId = card.id;
          if (this.onCardAnchorClick) {
            box.addEventListener('click', (ev) => {
              ev.stopPropagation();
              this.onCardAnchorClick(card);
            });
          }
          slot.hintsLayer.appendChild(box);
        }
      }

      const pin = document.createElement('button');
      pin.type = 'button';
      pin.className = 'card-anchor-pin' + (isActive ? ' is-active' : '');
      pin.style.top = `${pinTopPct}%`;
      const shortLabel = card.tipNumber ? `Tip ${card.tipNumber}` : card.tipName.slice(0, 16);
      pin.textContent = `🃏 ${shortLabel}`;
      pin.title = `Open linked flashcard: ${card.tipName}`;
      pin.dataset.cardId = card.id;
      if (this.onCardAnchorClick) {
        pin.addEventListener('click', (ev) => {
          ev.stopPropagation();
          this.onCardAnchorClick(card);
        });
      }
      slot.hintsLayer.appendChild(pin);
    }

    // 2. Manual Facilitator Stops only (auto-generated section-swap pills removed to keep pages clean)
    const hints = (this.hintsByPage.get(pageNum) || []).filter((h) => h.kind !== 'swap');
    const kindIcon = { stop: '🛑', tip: '💡', question: '❓' };
    hints.forEach((hint, idx) => {
      const pill = document.createElement('button');
      pill.type = 'button';
      pill.className = `reading-hint-pill reading-hint-${hint.kind}`;
      const yPct = typeof hint.y === 'number' ? Math.max(1, Math.min(93, hint.y * 100)) : Math.min(90, 2 + idx * 6);
      pill.style.top = `${yPct}%`;
      pill.textContent = `${kindIcon[hint.kind] || '💡'} ${hint.title}`;
      pill.title = hint.body || hint.title;
      pill.dataset.hintId = hint.id;
      if (this.onHintClick) {
        pill.addEventListener('click', (ev) => {
          ev.stopPropagation();
          this.onHintClick(hint);
        });
      }
      slot.hintsLayer.appendChild(pill);
    });
  }

  _renderHighlightsForSlot(pageNum, slot) {
    slot.highlightLayer.innerHTML = '';
    const items = this.capturesByPage.get(pageNum) || [];
    for (const item of items) {
      if (!Array.isArray(item.rects) || item.rects.length === 0) continue;
      for (const rect of item.rects) {
        const box = document.createElement('div');
        box.className = 'capture-highlight' + (item.status === 'curated' ? ' is-curated' : '');
        box.style.left = `${rect.x * 100}%`;
        box.style.top = `${rect.y * 100}%`;
        box.style.width = `${rect.w * 100}%`;
        box.style.height = `${rect.h * 100}%`;
        box.title = `${item.term}${item.note ? ` — ${item.note}` : ''}`;
        box.dataset.captureId = item.id;
        if (this.onHighlightClick) {
          box.addEventListener('click', (ev) => {
            ev.stopPropagation();
            this.onHighlightClick(item, box.getBoundingClientRect());
          });
        }
        slot.highlightLayer.appendChild(box);
      }
    }
    if (this.previewSelection && this.previewSelection.page === pageNum) {
      for (const rect of this.previewSelection.rects) {
        const box = document.createElement('div');
        box.className = 'preview-selection-highlight';
        box.style.left = `${rect.x * 100}%`;
        box.style.top = `${rect.y * 100}%`;
        box.style.width = `${rect.w * 100}%`;
        box.style.height = `${rect.h * 100}%`;
        slot.highlightLayer.appendChild(box);
      }
    }
  }

  setPreviewSelection(pageNum, rects) {
    const prevPage = this.previewSelection ? this.previewSelection.page : null;
    this.previewSelection = pageNum && Array.isArray(rects) && rects.length ? { page: pageNum, rects } : null;
    if (prevPage && prevPage !== pageNum) {
      const oldSlot = this.slots.get(prevPage);
      if (oldSlot && oldSlot.renderedScale !== null) this._renderHighlightsForSlot(prevPage, oldSlot);
    }
    if (pageNum) {
      const slot = this.slots.get(pageNum);
      if (slot && slot.renderedScale !== null) this._renderHighlightsForSlot(pageNum, slot);
    }
  }

  clearPreviewSelection() {
    this.setPreviewSelection(null, []);
  }

  getCaretPoint(clientX, clientY) {
    let node = null;
    let offset = 0;
    if (typeof document.caretRangeFromPoint === 'function') {
      const r = document.caretRangeFromPoint(clientX, clientY);
      if (r) {
        node = r.startContainer;
        offset = r.startOffset;
      }
    } else if (typeof document.caretPositionFromPoint === 'function') {
      const pos = document.caretPositionFromPoint(clientX, clientY);
      if (pos) {
        node = pos.offsetNode;
        offset = pos.offset;
      }
    }
    if (!node || node.nodeType !== Node.TEXT_NODE) return null;
    const parentEl = node.parentElement;
    if (!parentEl || !parentEl.closest('.textLayer')) return null;
    const slotEl = parentEl.closest('.pdf-page-slot');
    if (!slotEl || !this.pagesContainerEl.contains(slotEl)) return null;
    return { node, offset, slotEl, page: Number(slotEl.dataset.page) || this.currentPage };
  }

  _wordBounds(text, offset) {
    const isWordChar = (ch) => /[A-Za-z0-9'\u2019-]/.test(ch);
    const len = text.length;
    if (!len) return null;
    let idx = Math.max(0, Math.min(len - 1, offset));
    if (!isWordChar(text[idx]) && idx > 0 && isWordChar(text[idx - 1])) {
      idx -= 1;
    }
    if (!isWordChar(text[idx])) return null;
    let start = idx;
    let end = idx + 1;
    while (start > 0 && isWordChar(text[start - 1])) start--;
    while (end < len && isWordChar(text[end])) end++;
    // Trim leading/trailing punctuation hyphens/apostrophes
    while (start < end && /['\u2019-]/.test(text[start])) start++;
    while (end > start && /['\u2019-]/.test(text[end - 1])) end--;
    return end > start ? { start, end } : null;
  }

  buildRangePayload(startPt, endPt) {
    if (!startPt) return null;
    const targetEnd = endPt && endPt.slotEl === startPt.slotEl ? endPt : startPt;
    const slotEl = startPt.slotEl;
    const range = document.createRange();

    const sameSpot = startPt.node === targetEnd.node && Math.abs(startPt.offset - targetEnd.offset) <= 1;
    if (sameSpot) {
      const bounds = this._wordBounds(startPt.node.textContent || '', startPt.offset);
      if (!bounds) return null;
      range.setStart(startPt.node, bounds.start);
      range.setEnd(startPt.node, bounds.end);
    } else {
      const probeA = document.createRange();
      probeA.setStart(startPt.node, startPt.offset);
      probeA.collapse(true);
      const probeB = document.createRange();
      probeB.setStart(targetEnd.node, targetEnd.offset);
      probeB.collapse(true);

      const forward = probeA.compareBoundaryPoints(Range.START_TO_START, probeB) <= 0;
      const first = forward ? startPt : targetEnd;
      const second = forward ? targetEnd : startPt;

      const firstBounds = this._wordBounds(first.node.textContent || '', first.offset);
      const secondBounds = this._wordBounds(second.node.textContent || '', second.offset);
      const sOff = firstBounds ? firstBounds.start : Math.min(first.offset, (first.node.textContent || '').length);
      const eOff = secondBounds ? secondBounds.end : Math.min(second.offset, (second.node.textContent || '').length);
      range.setStart(first.node, sOff);
      range.setEnd(second.node, eOff);
    }

    const raw = range.toString().replace(/\s+/g, ' ').trim().replace(/^[^A-Za-z0-9]+|[^A-Za-z0-9]+$/g, '');
    if (!raw || raw.length > 80) return null;

    const hostRect = slotEl.getBoundingClientRect();
    if (!hostRect.width || !hostRect.height) return null;

    const rects = [];
    for (const r of Array.from(range.getClientRects())) {
      if (r.width < 2 || r.height < 2) continue;
      const x = Math.max(0, Math.min(1, (r.left - hostRect.left) / hostRect.width));
      const y = Math.max(0, Math.min(1, (r.top - hostRect.top) / hostRect.height));
      const w = Math.max(0, Math.min(1 - x, r.width / hostRect.width));
      const h = Math.max(0, Math.min(1 - y, r.height / hostRect.height));
      if (w > 0 && h > 0) {
        rects.push({ x: Number(x.toFixed(4)), y: Number(y.toFixed(4)), w: Number(w.toFixed(4)), h: Number(h.toFixed(4)) });
      }
    }
    if (!rects.length) return null;

    const clientRect = range.getBoundingClientRect();
    const fallbackContext = (startPt.node.textContent || '').trim();
    return { term: raw, page: startPt.page, rects, clientRect, fallbackContext };
  }

  getSelectionPayload() {
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed || sel.rangeCount === 0) return null;
    const raw = sel.toString().replace(/\s+/g, ' ').trim();
    if (!raw || raw.length > 80) return null;

    const range = sel.getRangeAt(0);
    const containerNode =
      range.commonAncestorContainer.nodeType === Node.ELEMENT_NODE
        ? range.commonAncestorContainer
        : range.commonAncestorContainer.parentElement;
    const slotEl = containerNode ? containerNode.closest('.pdf-page-slot') : null;
    if (!slotEl || !this.pagesContainerEl.contains(slotEl)) return null;

    const page = Number(slotEl.dataset.page) || this.currentPage;
    const hostRect = slotEl.getBoundingClientRect();
    if (!hostRect.width || !hostRect.height) return null;

    const rects = [];
    for (const r of Array.from(range.getClientRects())) {
      if (r.width < 2 || r.height < 2) continue;
      const x = Math.max(0, Math.min(1, (r.left - hostRect.left) / hostRect.width));
      const y = Math.max(0, Math.min(1, (r.top - hostRect.top) / hostRect.height));
      const w = Math.max(0, Math.min(1 - x, r.width / hostRect.width));
      const h = Math.max(0, Math.min(1 - y, r.height / hostRect.height));
      if (w > 0 && h > 0) {
        rects.push({ x: Number(x.toFixed(4)), y: Number(y.toFixed(4)), w: Number(w.toFixed(4)), h: Number(h.toFixed(4)) });
      }
    }

    const clientRect = range.getBoundingClientRect();
    const fallbackContext = (range.startContainer.textContent || '').trim();
    return { term: raw, page, rects, clientRect, fallbackContext };
  }
}
