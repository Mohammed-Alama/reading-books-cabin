import { PdfViewer } from '/assets/pdf-viewer.js';

const el = {
  bookSelect: document.getElementById('bookSelect'),
  sessionInput: document.getElementById('sessionInput'),
  sessionDatalist: document.getElementById('sessionDatalist'),
  chapterSelect: document.getElementById('chapterSelect'),
  prevPageBtn: document.getElementById('prevPageBtn'),
  nextPageBtn: document.getElementById('nextPageBtn'),
  pageInput: document.getElementById('pageInput'),
  pageCountLabel: document.getElementById('pageCountLabel'),
  zoomOutBtn: document.getElementById('zoomOutBtn'),
  zoomResetBtn: document.getElementById('zoomResetBtn'),
  zoomInBtn: document.getElementById('zoomInBtn'),
  spotlightBtn: document.getElementById('spotlightBtn'),
  spotlightOverlay: document.getElementById('spotlightOverlay'),
  spotlightTopMask: document.getElementById('spotlightTopMask'),
  spotlightBand: document.getElementById('spotlightBand'),
  spotlightBottomMask: document.getElementById('spotlightBottomMask'),
  activeReaderPill: document.getElementById('activeReaderPill'),
  activeReaderName: document.getElementById('activeReaderName'),
  headerTimerBtn: document.getElementById('headerTimerBtn'),
  headerTimerDot: document.getElementById('headerTimerDot'),
  headerTimerLabel: document.getElementById('headerTimerLabel'),
  zenBtn: document.getElementById('zenBtn'),
  sidebarToggleBtn: document.getElementById('sidebarToggleBtn'),
  pdfStage: document.getElementById('pdfStage'),
  pdfPageHost: document.getElementById('pdfPageHost'),
  pdfCanvas: document.getElementById('pdfCanvas'),
  textLayer: document.getElementById('textLayer'),
  highlightLayer: document.getElementById('highlightLayer'),
  missingPdfBanner: document.getElementById('missingPdfBanner'),
  missingPdfText: document.getElementById('missingPdfText'),
  pdfLoadingBanner: document.getElementById('pdfLoadingBanner'),
  wordsCountBadge: document.getElementById('wordsCountBadge'),
  capturesFileHint: document.getElementById('capturesFileHint'),
  manualAddWordBtn: document.getElementById('manualAddWordBtn'),
  wordsEmptyState: document.getElementById('wordsEmptyState'),
  wordsList: document.getElementById('wordsList'),
  cardsThisChapterOnly: document.getElementById('cardsThisChapterOnly'),
  cardsChapterFilterLabel: document.getElementById('cardsChapterFilterLabel'),
  miniCardCounter: document.getElementById('miniCardCounter'),
  miniCardEmpty: document.getElementById('miniCardEmpty'),
  miniCardStage: document.getElementById('miniCardStage'),
  miniCardBox: document.getElementById('miniCardBox'),
  miniCardBadge: document.getElementById('miniCardBadge'),
  miniCardFaceHint: document.getElementById('miniCardFaceHint'),
  miniCardQuestion: document.getElementById('miniCardQuestion'),
  miniCardBack: document.getElementById('miniCardBack'),
  miniCardAnswer: document.getElementById('miniCardAnswer'),
  miniCardDiscussion: document.getElementById('miniCardDiscussion'),
  miniPrevBtn: document.getElementById('miniPrevBtn'),
  miniFlipBtn: document.getElementById('miniFlipBtn'),
  miniNextBtn: document.getElementById('miniNextBtn'),
  sidebarTimerDisplay: document.getElementById('sidebarTimerDisplay'),
  timerToggleBtn: document.getElementById('timerToggleBtn'),
  timerResetBtn: document.getElementById('timerResetBtn'),
  muteTimerBtn: document.getElementById('muteTimerBtn'),
  currentReaderLabel: document.getElementById('currentReaderLabel'),
  nextReaderBtn: document.getElementById('nextReaderBtn'),
  readersInput: document.getElementById('readersInput'),
  capturePopover: document.getElementById('capturePopover'),
  popTerm: document.getElementById('popTerm'),
  popPos: document.getElementById('popPos'),
  popIpa: document.getElementById('popIpa'),
  popListenBtn: document.getElementById('popListenBtn'),
  popCloseBtn: document.getElementById('popCloseBtn'),
  popMeaning: document.getElementById('popMeaning'),
  popArabic: document.getElementById('popArabic'),
  popNoteInput: document.getElementById('popNoteInput'),
  popCaptureBtn: document.getElementById('popCaptureBtn'),
  popDeleteBtn: document.getElementById('popDeleteBtn'),
  toast: document.getElementById('toast'),
};

const viewer = new PdfViewer({
  hostEl: el.pdfPageHost,
  canvasEl: el.pdfCanvas,
  textLayerEl: el.textLayer,
  highlightLayerEl: el.highlightLayer,
});

const appState = {
  tracks: [],
  activeTrack: null,
  sessionId: '02-chapter-2',
  page: 1,
  scale: 1.25,
  pdfTheme: 'dark',
  captures: [],
  allCards: [],
  filteredCards: [],
  cardIndex: 0,
  cardFlipped: false,
  spotlightOn: false,
  spotlightY: 260,
  readers: [],
  activeReaderIdx: 0,
  popoverPayload: null,
  popoverAudioUrl: '',
};

let timerDuration = 300;
let timerRemaining = 300;
let timerInterval = null;
let timerRunning = false;
let timerMuted = false;
let stateSaveTimer = null;
let toastTimer = null;

function showToast(msg) {
  el.toast.textContent = msg;
  el.toast.classList.remove('opacity-0');
  el.toast.classList.add('opacity-100');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    el.toast.classList.remove('opacity-100');
    el.toast.classList.add('opacity-0');
  }, 2200);
}

function escapeHtml(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function sanitizeSessionId(raw) {
  const cleaned = String(raw || '')
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9-]+/g, '-')
    .replace(/^-+|-+$/g, '');
  return cleaned || '01-session';
}

async function apiJson(url, options = {}) {
  const resp = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  });
  const data = await resp.json();
  if (!resp.ok) {
    throw new Error(data.error || `Request failed (${resp.status})`);
  }
  return data;
}

function scheduleStateSave() {
  clearTimeout(stateSaveTimer);
  stateSaveTimer = setTimeout(() => {
    if (!appState.activeTrack) return;
    apiJson('/api/state', {
      method: 'POST',
      body: JSON.stringify({
        book: appState.activeTrack.slug,
        session: appState.sessionId,
        page: appState.page,
        zoom: appState.scale,
        pdfTheme: appState.pdfTheme,
        readers: appState.readers,
        activeReaderIdx: appState.activeReaderIdx,
      }),
    }).catch(() => {});
  }, 400);
}

// =========================================================================
// PRONUNCIATION (Audio MP3 -> Web Speech API fallback)
// =========================================================================
function pronounce(term, audioUrl = '') {
  if (audioUrl) {
    try {
      const audio = new Audio(audioUrl);
      audio.play().catch(() => speakFallback(term));
      return;
    } catch (_) {}
  }
  speakFallback(term);
}

function speakFallback(term) {
  if (!('speechSynthesis' in window)) {
    showToast('Speech synthesis unavailable in this browser');
    return;
  }
  window.speechSynthesis.cancel();
  const utt = new SpeechSynthesisUtterance(term);
  utt.lang = 'en-US';
  utt.rate = 0.92;
  window.speechSynthesis.speak(utt);
}

// =========================================================================
// PDF THEME & SPOTLIGHT
// =========================================================================
function applyPdfTheme(theme) {
  appState.pdfTheme = theme;
  el.pdfCanvas.classList.remove('pdf-theme-paper', 'pdf-theme-sepia', 'pdf-theme-dark');
  el.pdfCanvas.classList.add(`pdf-theme-${theme}`);
  document.querySelectorAll('.pdf-theme-btn').forEach((btn) => {
    if (btn.dataset.pdfTheme === theme) {
      btn.className = 'pdf-theme-btn px-2 py-1 rounded-md font-semibold bg-jb-amber text-[#16171a] transition';
    } else {
      btn.className = 'pdf-theme-btn px-2 py-1 rounded-md font-medium text-jb-muted hover:text-jb-bright transition';
    }
  });
  scheduleStateSave();
}

function updateSpotlightPosition(centerY) {
  const bandHeight = 92;
  const clampedY = Math.max(64, Math.min(window.innerHeight - 40, centerY));
  appState.spotlightY = clampedY;
  const top = Math.max(0, clampedY - bandHeight / 2);
  el.spotlightTopMask.style.height = `${top}px`;
  el.spotlightBand.style.top = `${top}px`;
  el.spotlightBand.style.height = `${bandHeight}px`;
  el.spotlightBottomMask.style.top = `${top + bandHeight}px`;
}

function toggleSpotlight() {
  appState.spotlightOn = !appState.spotlightOn;
  el.spotlightOverlay.classList.toggle('hidden', !appState.spotlightOn);
  el.spotlightBtn.classList.toggle('border-jb-amber', appState.spotlightOn);
  el.spotlightBtn.classList.toggle('text-jb-amber', appState.spotlightOn);
  if (appState.spotlightOn) {
    updateSpotlightPosition(appState.spotlightY);
    showToast('Reading Spotlight ON (move cursor or Shift+↑/↓)');
  }
}

// =========================================================================
// BOOK, CHAPTER, PAGE & CAPTURES LOADING
// =========================================================================
function inferChapterForPage(track, page) {
  const chapters = track?.chapters || [];
  for (const ch of chapters) {
    if (ch.startPage && ch.endPage && page >= ch.startPage && page <= ch.endPage) {
      return ch.number;
    }
  }
  return track?.currentChapter || 1;
}

function defaultSessionForTrack(track) {
  const chNum = track.currentChapter || 1;
  const padded = String(chNum).padStart(2, '0');
  return `${padded}-chapter-${chNum}`;
}

async function selectTrack(slug, savedState = {}) {
  const track = appState.tracks.find((t) => t.slug === slug) || appState.tracks[0];
  if (!track) return;
  appState.activeTrack = track;
  el.bookSelect.value = track.slug;

  // Populate chapters
  const chapters = track.chapters || [];
  el.chapterSelect.innerHTML = chapters.length
    ? chapters.map((c) => `<option value="${c.startPage || 1}">Ch ${c.number}: ${escapeHtml(c.title)} (p.${c.startPage || '?'})</option>`).join('')
    : '<option value="1">Chapter 1</option>';

  // Populate session datalist
  const suggested = defaultSessionForTrack(track);
  const allSessions = [...new Set([...(track.sessions || []), suggested])];
  el.sessionDatalist.innerHTML = allSessions.map((s) => `<option value="${escapeHtml(s)}"></option>`).join('');

  const sameBookSaved = savedState.book === track.slug;
  appState.sessionId = sanitizeSessionId(sameBookSaved && savedState.session ? savedState.session : suggested);
  el.sessionInput.value = appState.sessionId;

  const currentChObj = chapters.find((c) => c.number === track.currentChapter);
  const initialPage = sameBookSaved && savedState.page ? Number(savedState.page) : (currentChObj?.startPage || 1);
  appState.page = Math.max(1, initialPage);
  appState.scale = sameBookSaved && savedState.zoom ? Number(savedState.zoom) : appState.scale;

  await Promise.all([loadSessionCaptures(), loadTrackCards()]);

  if (!track.pdfAvailable) {
    el.pdfPageHost.classList.add('hidden');
    el.pdfLoadingBanner.classList.add('hidden');
    el.missingPdfBanner.classList.remove('hidden');
    el.missingPdfText.textContent = `Expected local PDF at "${track.localPdf || `books/${track.slug}.pdf`}". Place the PDF inside books/ and refresh.`;
    el.pageCountLabel.textContent = '0';
    return;
  }

  el.missingPdfBanner.classList.add('hidden');
  el.pdfPageHost.classList.add('hidden');
  el.pdfLoadingBanner.classList.remove('hidden');

  try {
    const numPages = await viewer.loadDocument(`/api/tracks/${encodeURIComponent(track.slug)}/pdf`);
    el.pageCountLabel.textContent = String(numPages);
    appState.page = Math.min(appState.page, numPages);
    el.pdfLoadingBanner.classList.add('hidden');
    el.pdfPageHost.classList.remove('hidden');
    await renderCurrentPage();
  } catch (err) {
    el.pdfLoadingBanner.classList.add('hidden');
    el.missingPdfBanner.classList.remove('hidden');
    el.missingPdfText.textContent = `Could not render PDF: ${err.message}`;
  }
}

async function renderCurrentPage() {
  if (!appState.activeTrack || !viewer.numPages) return;
  closePopover();
  el.pageInput.value = String(appState.page);
  el.zoomResetBtn.textContent = `${Math.round(appState.scale * 100)}%`;

  const chNum = inferChapterForPage(appState.activeTrack, appState.page);
  const chObj = (appState.activeTrack.chapters || []).find((c) => c.number === chNum);
  if (chObj && chObj.startPage) {
    el.chapterSelect.value = String(chObj.startPage);
  }
  el.cardsChapterFilterLabel.textContent = `Chapter ${chNum} only`;
  refreshMiniCards();

  const pageCaptures = appState.captures.filter((c) => c.page === appState.page);
  await viewer.renderPage(appState.page, appState.scale, pageCaptures, openExistingCapturePopover);
  scheduleStateSave();
}

async function loadSessionCaptures() {
  if (!appState.activeTrack) return;
  el.capturesFileHint.textContent = `sessions/${appState.sessionId}/captures.json`;
  const data = await apiJson(
    `/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/sessions/${encodeURIComponent(appState.sessionId)}/captures`
  );
  appState.captures = data.captures || [];
  renderWordsList();
  if (viewer.numPages) {
    const pageCaptures = appState.captures.filter((c) => c.page === appState.page);
    viewer.renderHighlights(pageCaptures, openExistingCapturePopover);
  }
}

async function loadTrackCards() {
  if (!appState.activeTrack) return;
  const data = await apiJson(`/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/cards`);
  appState.allCards = data.cards || [];
  refreshMiniCards();
}

// =========================================================================
// FLOATING WORD-CAPTURE & LOOKUP POPOVER
// =========================================================================
function positionPopover(anchorRect) {
  const pop = el.capturePopover;
  pop.classList.remove('hidden');
  const popRect = pop.getBoundingClientRect();
  const margin = 12;
  let left = anchorRect.left + anchorRect.width / 2 - popRect.width / 2;
  left = Math.max(margin, Math.min(window.innerWidth - popRect.width - margin, left));
  let top = anchorRect.top - popRect.height - 10;
  if (top < 64) {
    top = Math.min(window.innerHeight - popRect.height - margin, anchorRect.bottom + 10);
  }
  pop.style.left = `${Math.round(left)}px`;
  pop.style.top = `${Math.round(top)}px`;
}

function closePopover() {
  el.capturePopover.classList.add('hidden');
  appState.popoverPayload = null;
  appState.popoverAudioUrl = '';
}

async function openCapturePopover({ term, rects, clientRect, fallbackContext = '', existingCapture = null }) {
  appState.popoverPayload = { term, rects, fallbackContext, existingCapture };
  appState.popoverAudioUrl = '';

  el.popTerm.textContent = term;
  el.popPos.classList.add('hidden');
  el.popIpa.textContent = 'Looking up pronunciation...';
  el.popMeaning.textContent = 'Checking glossary & dictionary...';
  el.popArabic.classList.add('hidden');
  el.popNoteInput.value = existingCapture ? (existingCapture.note || '') : '';
  el.popCaptureBtn.textContent = existingCapture ? '💾 Update Note (Enter)' : '✨ Capture Word (Enter)';
  el.popDeleteBtn.classList.toggle('hidden', !existingCapture);

  positionPopover(clientRect);

  try {
    const slug = appState.activeTrack ? appState.activeTrack.slug : '';
    const info = await apiJson(`/api/lookup?book=${encodeURIComponent(slug)}&word=${encodeURIComponent(term)}`);
    if (!appState.popoverPayload || appState.popoverPayload.term !== term) return;
    appState.popoverAudioUrl = info.audioUrl || '';
    el.popIpa.textContent = info.ipa || (info.source === 'offline' ? 'Click Listen for browser pronunciation' : '');
    if (info.partOfSpeech) {
      el.popPos.textContent = info.partOfSpeech;
      el.popPos.classList.remove('hidden');
    }
    if (info.meaning) {
      el.popMeaning.textContent = info.meaning;
    } else {
      el.popMeaning.textContent = 'Quick lookup unavailable (idiom or offline) — click Listen or add your own note.';
    }
    if (info.arabicHint) {
      el.popArabic.textContent = info.arabicHint;
      el.popArabic.classList.remove('hidden');
    }
  } catch (_) {
    el.popIpa.textContent = 'Offline — click Listen for browser speech';
    el.popMeaning.textContent = 'Ready to capture with full book sentence context.';
  }
}

function openExistingCapturePopover(item, rect) {
  openCapturePopover({
    term: item.term,
    rects: item.rects || [],
    clientRect: rect,
    fallbackContext: item.contextSentence || '',
    existingCapture: item,
  });
}

async function submitPopoverCapture() {
  const payload = appState.popoverPayload;
  if (!payload || !appState.activeTrack) return;

  const note = el.popNoteInput.value.trim();
  try {
    if (payload.existingCapture) {
      const cid = encodeURIComponent(payload.existingCapture.id);
      const res = await apiJson(
        `/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/sessions/${encodeURIComponent(appState.sessionId)}/captures/${cid}`,
        { method: 'PATCH', body: JSON.stringify({ note }) }
      );
      const idx = appState.captures.findIndex((c) => c.id === res.capture.id);
      if (idx >= 0) appState.captures[idx] = res.capture;
      showToast(`Updated "${res.capture.term}"`);
    } else {
      const res = await apiJson(
        `/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/sessions/${encodeURIComponent(appState.sessionId)}/captures`,
        {
          method: 'POST',
          body: JSON.stringify({
            term: payload.term,
            page: appState.page,
            contextSentence: payload.fallbackContext || '',
            note,
            rects: payload.rects || [],
          }),
        }
      );
      const idx = appState.captures.findIndex((c) => c.id === res.capture.id);
      if (idx >= 0) appState.captures[idx] = res.capture;
      else appState.captures.push(res.capture);
      showToast(`Captured "${res.capture.term}" → captures.json`);
    }

    renderWordsList();
    const pageCaptures = appState.captures.filter((c) => c.page === appState.page);
    viewer.renderHighlights(pageCaptures, openExistingCapturePopover);
    window.getSelection()?.removeAllRanges();
    closePopover();
  } catch (err) {
    showToast(`Save failed: ${err.message}`);
  }
}

async function deleteCaptureById(captureId) {
  if (!appState.activeTrack) return;
  try {
    await apiJson(
      `/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/sessions/${encodeURIComponent(appState.sessionId)}/captures/${encodeURIComponent(captureId)}`,
      { method: 'DELETE' }
    );
    appState.captures = appState.captures.filter((c) => c.id !== captureId);
    renderWordsList();
    const pageCaptures = appState.captures.filter((c) => c.page === appState.page);
    viewer.renderHighlights(pageCaptures, openExistingCapturePopover);
    closePopover();
    showToast('Capture removed');
  } catch (err) {
    showToast(`Delete failed: ${err.message}`);
  }
}

// =========================================================================
// SIDEBAR: WORDS LIST
// =========================================================================
function renderWordsList() {
  el.wordsCountBadge.textContent = String(appState.captures.length);
  el.wordsEmptyState.classList.toggle('hidden', appState.captures.length > 0);
  const items = [...appState.captures].reverse();
  el.wordsList.innerHTML = items.map((c) => `
    <article class="rounded-xl bg-jb-elevated border border-jb-border p-3 space-y-2">
      <div class="flex items-start justify-between gap-2">
        <button data-jump-page="${c.page}" class="text-left group">
          <span class="text-sm font-bold text-jb-bright group-hover:text-jb-amber transition">${escapeHtml(c.term)}</span>
          <span class="ml-1.5 px-1.5 py-0.5 rounded text-[10px] font-mono bg-jb-surface border border-jb-border text-jb-muted">p.${c.page}</span>
        </button>
        <div class="flex items-center gap-1 shrink-0">
          <button data-speak-term="${escapeHtml(c.term)}" title="Pronounce" class="px-2 py-1 rounded-md bg-jb-surface border border-jb-border hover:border-jb-amber text-[11px] text-jb-amber">🔊</button>
          <button data-del-id="${escapeHtml(c.id)}" title="Delete capture" class="px-2 py-1 rounded-md bg-jb-surface border border-jb-border hover:border-jb-rose text-[11px] text-jb-muted hover:text-jb-rose">✕</button>
        </div>
      </div>
      ${c.contextSentence ? `<p class="text-[11px] italic text-jb-text line-clamp-2">“${escapeHtml(c.contextSentence)}”</p>` : ''}
      ${c.note ? `<p class="text-[11px] text-jb-teal font-medium">Note: ${escapeHtml(c.note)}</p>` : ''}
    </article>
  `).join('');

  el.wordsList.querySelectorAll('[data-jump-page]').forEach((btn) => {
    btn.addEventListener('click', () => {
      appState.page = Number(btn.dataset.jumpPage);
      renderCurrentPage();
    });
  });
  el.wordsList.querySelectorAll('[data-speak-term]').forEach((btn) => {
    btn.addEventListener('click', () => pronounce(btn.dataset.speakTerm));
  });
  el.wordsList.querySelectorAll('[data-del-id]').forEach((btn) => {
    btn.addEventListener('click', () => deleteCaptureById(btn.dataset.delId));
  });
}

// =========================================================================
// SIDEBAR: CHAPTER FLASHCARDS
// =========================================================================
function refreshMiniCards() {
  const chNum = appState.activeTrack ? inferChapterForPage(appState.activeTrack, appState.page) : 1;
  const onlyCurrent = el.cardsThisChapterOnly.checked;
  appState.filteredCards = onlyCurrent
    ? appState.allCards.filter((c) => Number(c.chapter) === Number(chNum))
    : [...appState.allCards];
  appState.cardIndex = 0;
  appState.cardFlipped = false;
  renderMiniCard();
}

function renderMiniCard() {
  const total = appState.filteredCards.length;
  el.miniCardCounter.textContent = total ? `${appState.cardIndex + 1} / ${total}` : '0 / 0';
  el.miniCardEmpty.classList.toggle('hidden', total > 0);
  el.miniCardStage.classList.toggle('hidden', total === 0);
  if (!total) return;

  const card = appState.filteredCards[appState.cardIndex];
  const tipPrefix = card.tipNumber ? `TIP ${card.tipNumber} · ` : '';
  el.miniCardBadge.textContent = `${tipPrefix}CH ${card.chapter} · ${(card.cardStyle || 'concept').toUpperCase()}`;
  el.miniCardQuestion.textContent = card.question;
  el.miniCardAnswer.textContent = card.answer;
  el.miniCardDiscussion.textContent = card.discussion || 'How does this apply to your work?';
  el.miniCardBack.classList.toggle('hidden', !appState.cardFlipped);
  el.miniCardFaceHint.textContent = appState.cardFlipped ? 'Showing answer' : 'Click to flip';
}

// =========================================================================
// SIDEBAR: DISCUSSION TIMER & READ-ALOUD TURN QUEUE
// =========================================================================
function formatTime(sec) {
  return `${String(Math.floor(sec / 60)).padStart(2, '0')}:${String(sec % 60).padStart(2, '0')}`;
}

function updateTimerUI() {
  const text = formatTime(timerRemaining);
  el.headerTimerLabel.textContent = text;
  el.sidebarTimerDisplay.textContent = text;
  el.timerToggleBtn.textContent = timerRunning ? 'Pause Timer' : 'Start Timer';
  el.headerTimerDot.className = timerRunning
    ? 'w-2 h-2 rounded-full bg-jb-teal animate-pulse'
    : 'w-2 h-2 rounded-full bg-jb-muted';
}

function playChime() {
  if (timerMuted) return;
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const now = ctx.currentTime;
    [523.25, 659.25, 783.99].forEach((freq, i) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, now + i * 0.14);
      gain.gain.setValueAtTime(0.08, now + i * 0.14);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + i * 0.14 + 0.75);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now + i * 0.14);
      osc.stop(now + i * 0.14 + 0.8);
    });
  } catch (_) {}
}

function toggleTimer() {
  if (timerRunning) {
    clearInterval(timerInterval);
    timerRunning = false;
  } else {
    if (timerRemaining <= 0) timerRemaining = timerDuration;
    timerRunning = true;
    timerInterval = setInterval(() => {
      timerRemaining--;
      if (timerRemaining <= 0) {
        timerRemaining = 0;
        clearInterval(timerInterval);
        timerRunning = false;
        playChime();
        showToast('⏰ Discussion time is up!');
      }
      updateTimerUI();
    }, 1000);
  }
  updateTimerUI();
}

function renderReadersUI() {
  const hasReaders = appState.readers.length > 0;
  if (hasReaders) {
    appState.activeReaderIdx = appState.activeReaderIdx % appState.readers.length;
    const active = appState.readers[appState.activeReaderIdx];
    el.currentReaderLabel.textContent = active;
    el.activeReaderName.textContent = active;
  } else {
    el.currentReaderLabel.textContent = 'Add names below';
    el.activeReaderName.textContent = 'Set readers';
  }
}

function nextReader() {
  if (!appState.readers.length) {
    switchSidebarTab('session');
    document.body.classList.remove('sidebar-collapsed', 'zen-mode');
    el.readersInput.focus();
    return;
  }
  appState.activeReaderIdx = (appState.activeReaderIdx + 1) % appState.readers.length;
  renderReadersUI();
  scheduleStateSave();
  showToast(`Next reader: ${appState.readers[appState.activeReaderIdx]}`);
}

function switchSidebarTab(tabName) {
  const map = { words: el.tabWords, cards: el.tabCards, session: el.tabSession };
  Object.entries(map).forEach(([k, node]) => node.classList.toggle('hidden', k !== tabName));
  document.querySelectorAll('.sidebar-tab').forEach((btn) => {
    const active = btn.dataset.tab === tabName;
    btn.classList.toggle('border-jb-amber', active);
    btn.classList.toggle('text-jb-amber', active);
    btn.classList.toggle('border-transparent', !active);
    btn.classList.toggle('text-jb-muted', !active);
  });
}

// =========================================================================
// EVENT BINDINGS
// =========================================================================
function bindEvents() {
  el.bookSelect.addEventListener('change', () => selectTrack(el.bookSelect.value));

  el.sessionInput.addEventListener('change', () => {
    appState.sessionId = sanitizeSessionId(el.sessionInput.value);
    el.sessionInput.value = appState.sessionId;
    loadSessionCaptures();
    scheduleStateSave();
    showToast(`Active session: ${appState.sessionId}`);
  });

  el.chapterSelect.addEventListener('change', () => {
    appState.page = Number(el.chapterSelect.value) || 1;
    renderCurrentPage();
  });

  el.prevPageBtn.addEventListener('click', () => {
    if (appState.page > 1) {
      appState.page--;
      renderCurrentPage();
    }
  });
  el.nextPageBtn.addEventListener('click', () => {
    if (viewer.numPages && appState.page < viewer.numPages) {
      appState.page++;
      renderCurrentPage();
    }
  });
  el.pageInput.addEventListener('change', () => {
    const target = Number(el.pageInput.value);
    if (target >= 1 && target <= viewer.numPages) {
      appState.page = target;
      renderCurrentPage();
    } else {
      el.pageInput.value = String(appState.page);
    }
  });

  el.zoomOutBtn.addEventListener('click', () => {
    appState.scale = Math.max(0.75, Number((appState.scale - 0.15).toFixed(2)));
    renderCurrentPage();
  });
  el.zoomInBtn.addEventListener('click', () => {
    appState.scale = Math.min(2.25, Number((appState.scale + 0.15).toFixed(2)));
    renderCurrentPage();
  });
  el.zoomResetBtn.addEventListener('click', async () => {
    appState.scale = await viewer.computeFitWidthScale(appState.page, el.pdfStage.clientWidth);
    renderCurrentPage();
  });

  document.querySelectorAll('.pdf-theme-btn').forEach((btn) => {
    btn.addEventListener('click', () => applyPdfTheme(btn.dataset.pdfTheme));
  });

  el.spotlightBtn.addEventListener('click', toggleSpotlight);
  el.pdfStage.addEventListener('mousemove', (ev) => {
    if (appState.spotlightOn) updateSpotlightPosition(ev.clientY);
  });

  el.zenBtn.addEventListener('click', () => {
    document.body.classList.toggle('zen-mode');
    showToast(document.body.classList.contains('zen-mode') ? 'Zen Mode ON (F to exit)' : 'Zen Mode OFF');
  });
  el.sidebarToggleBtn.addEventListener('click', () => {
    document.body.classList.remove('zen-mode');
    document.body.classList.toggle('sidebar-collapsed');
  });

  document.querySelectorAll('.sidebar-tab').forEach((btn) => {
    btn.addEventListener('click', () => switchSidebarTab(btn.dataset.tab));
  });

  // PDF text selection -> floating capture popover
  const handleTextSelection = () => {
    setTimeout(() => {
      const selPayload = viewer.getSelectionPayload();
      if (!selPayload) return;
      openCapturePopover(selPayload);
    }, 20);
  };
  el.textLayer.addEventListener('mouseup', handleTextSelection);
  el.textLayer.addEventListener('dblclick', handleTextSelection);

  el.manualAddWordBtn.addEventListener('click', () => {
    const word = window.prompt('Enter an English word or idiom to capture on this page:');
    if (!word || !word.trim()) return;
    openCapturePopover({
      term: word.trim(),
      rects: [],
      clientRect: el.manualAddWordBtn.getBoundingClientRect(),
      fallbackContext: '',
    });
  });

  el.popListenBtn.addEventListener('click', () => {
    if (appState.popoverPayload) pronounce(appState.popoverPayload.term, appState.popoverAudioUrl);
  });
  el.popCloseBtn.addEventListener('click', closePopover);
  el.popCaptureBtn.addEventListener('click', submitPopoverCapture);
  el.popDeleteBtn.addEventListener('click', () => {
    if (appState.popoverPayload?.existingCapture) {
      deleteCaptureById(appState.popoverPayload.existingCapture.id);
    }
  });
  el.popNoteInput.addEventListener('keydown', (ev) => {
    if (ev.key === 'Enter') {
      ev.preventDefault();
      submitPopoverCapture();
    } else if (ev.key === 'Escape') {
      closePopover();
    }
  });

  // Close popover on outside click
  document.addEventListener('mousedown', (ev) => {
    if (el.capturePopover.classList.contains('hidden')) return;
    if (el.capturePopover.contains(ev.target) || el.textLayer.contains(ev.target)) return;
    if (ev.target.closest('.capture-highlight')) return;
    closePopover();
  });

  // Mini Flashcards
  el.cardsThisChapterOnly.addEventListener('change', refreshMiniCards);
  const flipMini = () => {
    appState.cardFlipped = !appState.cardFlipped;
    renderMiniCard();
  };
  el.miniCardBox.addEventListener('click', flipMini);
  el.miniFlipBtn.addEventListener('click', flipMini);
  el.miniPrevBtn.addEventListener('click', () => {
    if (!appState.filteredCards.length) return;
    appState.cardIndex = (appState.cardIndex - 1 + appState.filteredCards.length) % appState.filteredCards.length;
    appState.cardFlipped = false;
    renderMiniCard();
  });
  el.miniNextBtn.addEventListener('click', () => {
    if (!appState.filteredCards.length) return;
    appState.cardIndex = (appState.cardIndex + 1) % appState.filteredCards.length;
    appState.cardFlipped = false;
    renderMiniCard();
  });

  // Timer
  el.headerTimerBtn.addEventListener('click', toggleTimer);
  el.timerToggleBtn.addEventListener('click', toggleTimer);
  el.timerResetBtn.addEventListener('click', () => {
    clearInterval(timerInterval);
    timerRunning = false;
    timerRemaining = timerDuration;
    updateTimerUI();
  });
  el.muteTimerBtn.addEventListener('click', () => {
    timerMuted = !timerMuted;
    el.muteTimerBtn.textContent = timerMuted ? '🔕 Muted' : '🔔 Sound On';
  });
  document.querySelectorAll('.timer-preset-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      clearInterval(timerInterval);
      timerRunning = false;
      timerDuration = Number(btn.dataset.mins) * 60;
      timerRemaining = timerDuration;
      document.querySelectorAll('.timer-preset-btn').forEach((b) => {
        const active = b === btn;
        b.className = active
          ? 'timer-preset-btn py-1.5 rounded-lg text-xs font-mono border border-jb-teal bg-teal-500/15 text-jb-teal font-semibold'
          : 'timer-preset-btn py-1.5 rounded-lg text-xs font-mono border border-jb-border bg-jb-surface hover:border-jb-teal text-jb-bright';
      });
      updateTimerUI();
    });
  });

  // Readers
  el.activeReaderPill.addEventListener('click', nextReader);
  el.nextReaderBtn.addEventListener('click', nextReader);
  el.readersInput.addEventListener('input', () => {
    appState.readers = el.readersInput.value
      .split(/[\n,]+/)
      .map((s) => s.trim())
      .filter(Boolean);
    renderReadersUI();
    scheduleStateSave();
  });

  // Keyboard shortcuts
  document.addEventListener('keydown', (ev) => {
    if (!el.capturePopover.classList.contains('hidden')) {
      if (ev.key === 'Escape') {
        closePopover();
        return;
      }
      if (ev.key === 'Enter' && document.activeElement !== el.popNoteInput) {
        ev.preventDefault();
        submitPopoverCapture();
        return;
      }
    }

    const tag = ev.target.tagName.toLowerCase();
    if (tag === 'input' || tag === 'textarea' || tag === 'select') return;

    if (ev.key === 'ArrowRight') {
      ev.preventDefault();
      if (viewer.numPages && appState.page < viewer.numPages) {
        appState.page++;
        renderCurrentPage();
      }
    } else if (ev.key === 'ArrowLeft') {
      ev.preventDefault();
      if (appState.page > 1) {
        appState.page--;
        renderCurrentPage();
      }
    } else if (ev.key === '+' || ev.key === '=') {
      appState.scale = Math.min(2.25, Number((appState.scale + 0.15).toFixed(2)));
      renderCurrentPage();
    } else if (ev.key === '-') {
      appState.scale = Math.max(0.75, Number((appState.scale - 0.15).toFixed(2)));
      renderCurrentPage();
    } else if (ev.key.toLowerCase() === 'l') {
      toggleSpotlight();
    } else if (ev.shiftKey && ev.key === 'ArrowUp' && appState.spotlightOn) {
      ev.preventDefault();
      updateSpotlightPosition(appState.spotlightY - 24);
    } else if (ev.shiftKey && ev.key === 'ArrowDown' && appState.spotlightOn) {
      ev.preventDefault();
      updateSpotlightPosition(appState.spotlightY + 24);
    } else if (ev.key.toLowerCase() === 't') {
      toggleTimer();
    } else if (ev.key.toLowerCase() === 'f') {
      document.body.classList.toggle('zen-mode');
    } else if (ev.key.toLowerCase() === 'b') {
      document.body.classList.remove('zen-mode');
      document.body.classList.toggle('sidebar-collapsed');
    }
  });
}

// =========================================================================
// BOOT
// =========================================================================
async function boot() {
  bindEvents();
  updateTimerUI();
  try {
    const data = await apiJson('/api/tracks');
    appState.tracks = data.tracks || [];
    const saved = data.state || {};

    el.bookSelect.innerHTML = appState.tracks
      .map((t) => `<option value="${escapeHtml(t.slug)}">${escapeHtml(t.title)}${t.pdfAvailable ? '' : ' (No PDF)'}</option>`)
      .join('');

    if (Array.isArray(saved.readers)) {
      appState.readers = saved.readers;
      appState.activeReaderIdx = Number(saved.activeReaderIdx || 0);
      el.readersInput.value = appState.readers.join('\n');
    }
    renderReadersUI();
    applyPdfTheme(saved.pdfTheme || 'dark');

    const defaultTrack =
      appState.tracks.find((t) => t.slug === saved.book) ||
      appState.tracks.find((t) => t.status === 'active') ||
      appState.tracks[0];
    if (defaultTrack) {
      await selectTrack(defaultTrack.slug, saved);
    }
  } catch (err) {
    showToast(`Failed to load Cabin tracks: ${err.message}`);
  }
}

boot();
