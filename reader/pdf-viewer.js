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

export class PdfViewer {
  constructor({ hostEl, canvasEl, textLayerEl, highlightLayerEl }) {
    this.hostEl = hostEl;
    this.canvasEl = canvasEl;
    this.textLayerEl = textLayerEl;
    this.highlightLayerEl = highlightLayerEl;
    this.pdfDoc = null;
    this.currentPage = 1;
    this.scale = 1.25;
    this.renderSeq = 0;
    this.activeRenderTask = null;
  }

  async loadDocument(pdfUrl) {
    const pdfjsLib = await loadPdfJs();
    if (this.pdfDoc) {
      try {
        await this.pdfDoc.destroy();
      } catch (_) {}
      this.pdfDoc = null;
    }
    const loadingTask = pdfjsLib.getDocument({
      url: pdfUrl,
      disableRange: false,
      disableStream: false,
    });
    this.pdfDoc = await loadingTask.promise;
    return this.pdfDoc.numPages;
  }

  get numPages() {
    return this.pdfDoc ? this.pdfDoc.numPages : 0;
  }

  async computeFitWidthScale(pageNum, availableWidth) {
    if (!this.pdfDoc) return 1.25;
    const page = await this.pdfDoc.getPage(pageNum);
    const baseViewport = page.getViewport({ scale: 1.0 });
    const target = Math.max(360, availableWidth - 48);
    return Math.max(0.75, Math.min(2.25, Number((target / baseViewport.width).toFixed(2))));
  }

  async renderPage(pageNum, scale, capturesForPage = [], onHighlightClick = null) {
    if (!this.pdfDoc) return;
    const clampedPage = Math.max(1, Math.min(this.pdfDoc.numPages, pageNum));
    this.currentPage = clampedPage;
    this.scale = scale;

    const seq = ++this.renderSeq;
    if (this.activeRenderTask) {
      try {
        this.activeRenderTask.cancel();
      } catch (_) {}
      this.activeRenderTask = null;
    }

    const pdfjsLib = await loadPdfJs();
    const page = await this.pdfDoc.getPage(clampedPage);
    if (seq !== this.renderSeq) return;

    const viewport = page.getViewport({ scale });
    const dpr = Math.min(window.devicePixelRatio || 1, 2);

    this.hostEl.style.width = `${Math.floor(viewport.width)}px`;
    this.hostEl.style.height = `${Math.floor(viewport.height)}px`;

    this.canvasEl.width = Math.floor(viewport.width * dpr);
    this.canvasEl.height = Math.floor(viewport.height * dpr);
    this.canvasEl.style.width = `${Math.floor(viewport.width)}px`;
    this.canvasEl.style.height = `${Math.floor(viewport.height)}px`;

    const ctx = this.canvasEl.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const renderTask = page.render({ canvasContext: ctx, viewport });
    this.activeRenderTask = renderTask;
    try {
      await renderTask.promise;
    } catch (err) {
      if (err && err.name === 'RenderingCancelledException') return;
      throw err;
    }
    if (seq !== this.renderSeq) return;

    // Render aligned selectable TextLayer
    this.textLayerEl.innerHTML = '';
    this.textLayerEl.style.setProperty('--scale-factor', String(viewport.scale));
    const textContent = await page.getTextContent();
    if (seq !== this.renderSeq) return;

    const textLayer = new pdfjsLib.TextLayer({
      textContentSource: textContent,
      container: this.textLayerEl,
      viewport,
    });
    await textLayer.render();
    if (seq !== this.renderSeq) return;

    this.renderHighlights(capturesForPage, onHighlightClick);
  }

  renderHighlights(capturesForPage = [], onHighlightClick = null) {
    this.highlightLayerEl.innerHTML = '';
    for (const item of capturesForPage) {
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
        if (onHighlightClick) {
          box.addEventListener('click', (ev) => {
            ev.stopPropagation();
            onHighlightClick(item, box.getBoundingClientRect());
          });
        }
        this.highlightLayerEl.appendChild(box);
      }
    }
  }

  getSelectionPayload() {
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed || sel.rangeCount === 0) return null;
    const raw = sel.toString().replace(/\s+/g, ' ').trim();
    if (!raw || raw.length > 80) return null;

    const range = sel.getRangeAt(0);
    if (!this.textLayerEl.contains(range.commonAncestorContainer)) return null;

    const hostRect = this.hostEl.getBoundingClientRect();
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
    return { term: raw, rects, clientRect, fallbackContext };
  }
}
