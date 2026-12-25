// Client-side English Read-Aloud Pronunciation & Reading-Skills Guide
// Surfaces syllable stress, silent-letter alerts, and pronunciation respellings
// directly on challenging words in the live PDF viewer.

export const TRICKY_WORDS = {
  // Silent letters & famous English pronunciation traps
  subtle: { guide: 'SUT-ul', tip: 'Silent "b" — say SUT-ul', priority: 3 },
  subtlety: { guide: 'SUT-ul-tee', tip: 'Silent "b" · 3 syllables', priority: 3 },
  subtleties: { guide: 'SUT-ul-teez', tip: 'Silent "b" · 3 syllables', priority: 3 },
  paradigm: { guide: 'PAIR-uh-dime', tip: 'Silent "g" — ends like "dime"', priority: 3 },
  paradigms: { guide: 'PAIR-uh-dimez', tip: 'Silent "g" — ends like "dimez"', priority: 3 },
  mnemonic: { guide: 'neh-MON-ik', tip: 'Silent leading "m"', priority: 3 },
  gauge: { guide: 'GAYJ', tip: 'Silent "u" — rhymes with "page"', priority: 3 },
  debt: { guide: 'DET', tip: 'Silent "b" — rhymes with "met"', priority: 3 },
  doubt: { guide: 'DOWT', tip: 'Silent "b" — rhymes with "out"', priority: 3 },
  receipt: { guide: 'ri-SEET', tip: 'Silent "p"', priority: 3 },
  indict: { guide: 'in-DYTE', tip: 'Silent "c" — rhymes with "night"', priority: 3 },
  colonel: { guide: 'KUR-nul', tip: 'Pronounced like "kernel"', priority: 3 },
  pseudocode: { guide: 'SOO-doh-kohd', tip: 'Silent leading "p"', priority: 3 },
  pseudo: { guide: 'SOO-doh', tip: 'Silent leading "p"', priority: 3 },
  psychology: { guide: 'sy-KOL-uh-jee', tip: 'Silent leading "p"', priority: 3 },
  knack: { guide: 'NAK', tip: 'Silent "k"', priority: 3 },
  wrestle: { guide: 'RES-ul', tip: 'Silent "w" and "t"', priority: 3 },
  chaos: { guide: 'KAY-os', tip: '"ch" sounds like "k" · 2 syllables', priority: 3 },
  chaotic: { guide: 'kay-OT-ik', tip: '"ch" sounds like "k" · stress on OT', priority: 3 },
  archive: { guide: 'AR-kyve', tip: '"ch" sounds like "k"', priority: 3 },
  schema: { guide: 'SKEE-muh', tip: '"ch" sounds like "k"', priority: 3 },
  schemas: { guide: 'SKEE-muhz', tip: '"ch" sounds like "k"', priority: 3 },
  architecture: { guide: 'AR-ki-tek-cher', tip: '"ch" sounds like "k" · stress on AR', priority: 3 },
  architectural: { guide: 'ar-ki-TEK-cher-ul', tip: 'Stress shifts to TEK', priority: 3 },
  hierarchy: { guide: 'HIGH-uh-rar-kee', tip: '"ch" sounds like "k" · 4 syllables', priority: 3 },
  hierarchical: { guide: 'high-uh-RAR-ki-kul', tip: 'Stress on RAR', priority: 3 },
  asynchronous: { guide: 'ay-SINK-ruh-nus', tip: '"ch" = "k" · stress on SINK', priority: 3 },
  synchronous: { guide: 'SINK-ruh-nus', tip: '"ch" = "k" · stress on SINK', priority: 3 },
  cache: { guide: 'KASH', tip: 'Pronounced like "cash"', priority: 3 },
  caching: { guide: 'KASH-ing', tip: 'Pronounced like "cashing"', priority: 3 },
  queue: { guide: 'KYOO', tip: 'Pronounced just like the letter "Q"', priority: 3 },
  queues: { guide: 'KYOOZ', tip: 'Pronounced like "cues"', priority: 3 },
  facade: { guide: 'fuh-SAHD', tip: 'Soft "c" = "s" · stress on SAHD', priority: 3 },
  epitome: { guide: 'eh-PIT-uh-mee', tip: '4 syllables — final "e" is pronounced', priority: 3 },
  catastrophe: { guide: 'kuh-TAS-truh-fee', tip: '4 syllables — final "e" is pronounced', priority: 3 },
  catastrophic: { guide: 'kat-uh-STROF-ik', tip: 'Stress on STROF', priority: 3 },
  hyperbole: { guide: 'hy-PER-buh-lee', tip: '4 syllables — final "e" is pronounced', priority: 3 },
  albeit: { guide: 'awl-BEE-it', tip: '3 syllables — stress on BEE', priority: 3 },
  caveat: { guide: 'KAV-ee-at', tip: '3 syllables — stress on KAV', priority: 3 },
  awry: { guide: 'uh-RYE', tip: 'Stress on RYE (rhymes with "try")', priority: 3 },
  niche: { guide: 'NEESH', tip: 'Soft "ch" = "sh" (rhymes with "quiche")', priority: 3 },
  daemon: { guide: 'DEE-mun', tip: 'Pronounced like "demon"', priority: 3 },
  chassis: { guide: 'SHAS-ee', tip: '"ch" = "sh", silent final "s"', priority: 3 },
  genre: { guide: 'ZHAHN-ruh', tip: 'Soft French "g" sound', priority: 3 },
  colleague: { guide: 'KOL-eeg', tip: 'Silent "-ue" at the end', priority: 3 },
  vague: { guide: 'VAYG', tip: 'Silent "-ue" — rhymes with "page"', priority: 3 },
  plague: { guide: 'PLAYG', tip: 'Silent "-ue" — rhymes with "vague"', priority: 3 },
  rogue: { guide: 'ROHG', tip: 'Silent "-ue" — rhymes with "vogue"', priority: 3 },
  fatigue: { guide: 'fuh-TEEG', tip: 'Stress on TEEG, silent "-ue"', priority: 3 },
  opaque: { guide: 'oh-PAYK', tip: '"-que" = "k" · stress on PAYK', priority: 3 },
  technique: { guide: 'tek-NEEK', tip: '"-que" = "k" · stress on NEEK', priority: 3 },
  critique: { guide: 'kri-TEEK', tip: '"-que" = "k" · stress on TEEK', priority: 3 },
  thorough: { guide: 'THUR-oh', tip: '"-ough" sounds like "oh"', priority: 3 },
  thoroughly: { guide: 'THUR-oh-lee', tip: '"-ough" sounds like "oh"', priority: 3 },
  although: { guide: 'awl-THOH', tip: '"-ough" sounds like "oh"', priority: 2 },
  throughout: { guide: 'throo-OWT', tip: '"-ough" sounds like "oo"', priority: 2 },
  drought: { guide: 'DROWT', tip: '"-ough" rhymes with "out"', priority: 3 },
  wrought: { guide: 'RAWT', tip: 'Silent "w" — rhymes with "bought"', priority: 3 },
  bureaucracy: { guide: 'byoo-ROK-ruh-see', tip: '4 syllables · stress on ROK', priority: 3 },
  maintenance: { guide: 'MAYN-tuh-nuns', tip: '3 syllables — not "main-TAIN-ance"', priority: 3 },
  mischievous: { guide: 'MIS-chi-vus', tip: '3 syllables — stress on MIS', priority: 3 },
  vulnerable: { guide: 'VUL-ner-uh-bul', tip: 'Pronounce the "l" clearly · stress on VUL', priority: 3 },
  conscientious: { guide: 'kon-shee-EN-shus', tip: '4 syllables · stress on EN', priority: 3 },
  miscellaneous: { guide: 'mis-uh-LAY-nee-us', tip: '5 syllables · stress on LAY', priority: 3 },
  phenomenon: { guide: 'fi-NOM-uh-non', tip: '4 syllables · stress on NOM', priority: 3 },
  phenomena: { guide: 'fi-NOM-uh-nuh', tip: 'Plural of phenomenon · stress on NOM', priority: 3 },
  dichotomy: { guide: 'dy-KOT-uh-mee', tip: '"ch" = "k" · stress on KOT', priority: 3 },
  corollaries: { guide: 'KOR-uh-lair-eez', tip: 'Stress on KOR', priority: 3 },
  corollary: { guide: 'KOR-uh-lair-ee', tip: 'Stress on KOR', priority: 3 },
  anecdote: { guide: 'AN-ik-doht', tip: '3 syllables · stress on AN', priority: 3 },
  chronicle: { guide: 'KRON-i-kul', tip: '"ch" = "k" · stress on KRON', priority: 3 },
  rhetoric: { guide: 'RET-uh-rik', tip: 'Silent "h" · stress on RET', priority: 3 },
  aesthetic: { guide: 'es-THET-ik', tip: 'Starts with "es-" · stress on THET', priority: 3 },
  stochastic: { guide: 'stoh-KAS-tik', tip: '"ch" = "k" · stress on KAS', priority: 3 },

  // Software engineering & Pragmatic Programmer core vocabulary
  orthogonality: { guide: 'or-tho-go-NAL-i-ty', tip: '6 syllables · main stress on NAL', priority: 3 },
  orthogonal: { guide: 'or-THOG-uh-nul', tip: '4 syllables · stress on THOG', priority: 3 },
  reversibility: { guide: 'ri-ver-suh-BIL-i-tee', tip: '6 syllables · stress on BIL', priority: 3 },
  reversible: { guide: 'ri-VER-suh-bul', tip: '4 syllables · stress on VER', priority: 3 },
  pragmatic: { guide: 'prag-MAT-ik', tip: '3 syllables · stress on MAT', priority: 3 },
  pragmatism: { guide: 'PRAG-muh-tiz-um', tip: '4 syllables · stress on PRAG', priority: 3 },
  entropy: { guide: 'EN-truh-pee', tip: '3 syllables · stress on EN', priority: 3 },
  inexorable: { guide: 'in-EK-sur-uh-bul', tip: '5 syllables · stress on EK', priority: 3 },
  heuristic: { guide: 'hyoo-RIS-tik', tip: '3 syllables · stress on RIS', priority: 3 },
  heuristics: { guide: 'hyoo-RIS-tiks', tip: '3 syllables · stress on RIS', priority: 3 },
  implicit: { guide: 'im-PLIS-it', tip: '3 syllables · stress on PLIS', priority: 3 },
  explicit: { guide: 'ek-SPLIS-it', tip: '3 syllables · stress on SPLIS', priority: 3 },
  ubiquitous: { guide: 'yoo-BIK-wi-tus', tip: '4 syllables · stress on BIK', priority: 3 },
  ubiquity: { guide: 'yoo-BIK-wi-tee', tip: '4 syllables · stress on BIK', priority: 3 },
  idempotent: { guide: 'eye-DEM-puh-tunt', tip: '4 syllables · stress on DEM', priority: 3 },
  idempotency: { guide: 'eye-DEM-puh-tun-see', tip: '5 syllables · stress on DEM', priority: 3 },
  deterministic: { guide: 'di-ter-mi-NIS-tik', tip: '5 syllables · stress on NIS', priority: 3 },
  determine: { guide: 'di-TER-min', tip: 'Ends in "-min" (not "-mine")', priority: 3 },
  algorithm: { guide: 'AL-guh-rith-um', tip: '4 syllables · stress on AL', priority: 2 },
  encapsulation: { guide: 'en-kap-syoo-LAY-shun', tip: '5 syllables · stress on LAY', priority: 2 },
  polymorphism: { guide: 'pol-ee-MOR-fiz-um', tip: '5 syllables · stress on MOR', priority: 3 },
  abstraction: { guide: 'ab-STRAK-shun', tip: '"-tion" = "shun" · stress on STRAK', priority: 2 },
  decoupling: { guide: 'dee-KUP-ling', tip: '"ou" sounds like "uh" (KUP)', priority: 3 },
  coupling: { guide: 'KUP-ling', tip: '"ou" sounds like "uh" (KUP)', priority: 3 },
  cohesion: { guide: 'koh-HEE-zhun', tip: '"-sion" = "zhun" · stress on HEE', priority: 3 },
  resilient: { guide: 'ri-ZIL-yunt', tip: '3 syllables · stress on ZIL', priority: 3 },
  resilience: { guide: 'ri-ZIL-yuns', tip: '3 syllables · stress on ZIL', priority: 3 },
  immutable: { guide: 'im-MYOO-tuh-bul', tip: '4 syllables · stress on MYOO', priority: 3 },
  ephemeral: { guide: 'ih-FEM-er-ul', tip: '"ph" = "f" · stress on FEM', priority: 3 },
  concurrency: { guide: 'kun-KUR-un-see', tip: '4 syllables · stress on KUR', priority: 2 },
  parallelism: { guide: 'PAIR-uh-lel-iz-um', tip: '5 syllables · stress on PAIR', priority: 2 },
  latency: { guide: 'LAY-tun-see', tip: '3 syllables · stress on LAY', priority: 2 },
  throughput: { guide: 'THROO-put', tip: '"-ough" sounds like "oo"', priority: 3 },
  amortized: { guide: 'AM-or-tyzd', tip: '3 syllables · stress on AM', priority: 3 },
  deprecated: { guide: 'DEP-ri-kay-tid', tip: '4 syllables · stress on DEP', priority: 3 },
  deprecate: { guide: 'DEP-ri-kayt', tip: '3 syllables · stress on DEP', priority: 3 },
  obsolete: { guide: 'ob-suh-LEET', tip: '3 syllables · stress on LEET', priority: 3 },
  verbose: { guide: 'ver-BOHS', tip: 'Stress on BOHS', priority: 2 },
  arbitrary: { guide: 'AR-bi-trer-ee', tip: '4 syllables · stress on AR', priority: 3 },
  ambiguous: { guide: 'am-BIG-yoo-us', tip: '4 syllables · stress on BIG', priority: 3 },
  ambiguity: { guide: 'am-bi-GYOO-i-tee', tip: '5 syllables · stress on GYOO', priority: 3 },
  analogous: { guide: 'uh-NAL-uh-gus', tip: '4 syllables · stress on NAL', priority: 3 },
  analogy: { guide: 'uh-NAL-uh-jee', tip: '4 syllables · stress on NAL', priority: 3 },
  homogeneous: { guide: 'hoh-muh-JEE-nee-us', tip: '5 syllables · stress on JEE', priority: 3 },
  heterogeneous: { guide: 'het-er-uh-JEE-nee-us', tip: '6 syllables · stress on JEE', priority: 3 },
  pervasive: { guide: 'per-VAY-siv', tip: '3 syllables · stress on VAY', priority: 3 },
  insidious: { guide: 'in-SID-ee-us', tip: '4 syllables · stress on SID', priority: 3 },
  intricate: { guide: 'IN-tri-kit', tip: 'Ends in "-kit" · stress on IN', priority: 3 },
  inevitable: { guide: 'in-EV-i-tuh-bul', tip: '5 syllables · stress on EV', priority: 3 },
  indispensable: { guide: 'in-di-SPEN-suh-bul', tip: '5 syllables · stress on SPEN', priority: 3 },
  inadvertent: { guide: 'in-ad-VER-tunt', tip: '4 syllables · stress on VER', priority: 3 },
  mitigate: { guide: 'MIT-i-gayt', tip: '3 syllables · stress on MIT', priority: 3 },
  nuance: { guide: 'NOO-ahns', tip: '2 syllables · stress on NOO', priority: 3 },
  nuanced: { guide: 'NOO-ahnst', tip: '2 syllables · stress on NOO', priority: 3 },
  obfuscate: { guide: 'OB-fus-kayt', tip: '3 syllables · stress on OB', priority: 3 },
  panacea: { guide: 'pan-uh-SEE-uh', tip: '4 syllables · stress on SEE', priority: 3 },
  plausible: { guide: 'PLAW-zuh-bul', tip: '3 syllables · stress on PLAW', priority: 3 },
  precarious: { guide: 'pri-KAIR-ee-us', tip: '4 syllables · stress on KAIR', priority: 3 },
  preclude: { guide: 'pri-KLOOD', tip: '2 syllables · stress on KLOOD', priority: 3 },
  proliferate: { guide: 'pruh-LIF-uh-rayt', tip: '4 syllables · stress on LIF', priority: 3 },
  quintessential: { guide: 'kwin-ti-SEN-shul', tip: '4 syllables · stress on SEN', priority: 3 },
  reconcile: { guide: 'REK-un-syle', tip: '3 syllables · ends like "smile"', priority: 3 },
  requisite: { guide: 'REK-wi-zit', tip: '3 syllables · stress on REK', priority: 3 },
  prerequisite: { guide: 'pree-REK-wi-zit', tip: '4 syllables · stress on REK', priority: 3 },
  rudimentary: { guide: 'roo-di-MEN-tuh-ree', tip: '5 syllables · stress on MEN', priority: 3 },
  salient: { guide: 'SAY-lee-unt', tip: '3 syllables · stress on SAY', priority: 3 },
  scrutinize: { guide: 'SKROO-ti-nyz', tip: '3 syllables · stress on SKROO', priority: 3 },
  spurious: { guide: 'SPYOOR-ee-us', tip: '3 syllables · stress on SPYOOR', priority: 3 },
  stringent: { guide: 'STRIN-junt', tip: 'Soft "g" = "j" · stress on STRIN', priority: 3 },
  succinct: { guide: 'suk-SINKT', tip: '2 syllables · stress on SINKT', priority: 3 },
  superfluous: { guide: 'soo-PER-floo-us', tip: '4 syllables · stress on PER', priority: 3 },
  susceptible: { guide: 'suh-SEP-ti-bul', tip: '4 syllables · stress on SEP', priority: 3 },
  tacit: { guide: 'TAS-it', tip: 'Soft "c" = "s" · stress on TAS', priority: 3 },
  tangible: { guide: 'TAN-juh-bul', tip: 'Soft "g" = "j" · stress on TAN', priority: 3 },
  transient: { guide: 'TRAN-shunt', tip: '2–3 syllables · stress on TRAN', priority: 3 },
  unanimous: { guide: 'yoo-NAN-uh-mus', tip: '4 syllables · stress on NAN', priority: 3 },
  unprecedented: { guide: 'un-PRES-i-den-tid', tip: '5 syllables · stress on PRES', priority: 3 },
  viable: { guide: 'VY-uh-bul', tip: '3 syllables · stress on VY', priority: 3 },
  volatile: { guide: 'VOL-uh-tul', tip: '3 syllables · stress on VOL', priority: 3 },
  idiomatic: { guide: 'id-ee-uh-MAT-ik', tip: '5 syllables · stress on MAT', priority: 3 },
  idiosyncratic: { guide: 'id-ee-oh-sin-KRAT-ik', tip: '6 syllables · stress on KRAT', priority: 3 },
  monolithic: { guide: 'mon-uh-LITH-ik', tip: '4 syllables · stress on LITH', priority: 3 },
  hypothesis: { guide: 'hy-POTH-uh-sis', tip: '4 syllables · stress on POTH', priority: 3 },
  empirical: { guide: 'em-PEER-i-kul', tip: '4 syllables · stress on PEER', priority: 3 },
  diagnostic: { guide: 'dy-ug-NOS-tik', tip: '4 syllables · stress on NOS', priority: 3 },
  ergonomic: { guide: 'er-guh-NOM-ik', tip: '4 syllables · stress on NOM', priority: 3 },
  metaphor: { guide: 'MET-uh-for', tip: '"ph" = "f" · stress on MET', priority: 3 },
  prototype: { guide: 'PROH-tuh-type', tip: '3 syllables · stress on PROH', priority: 2 },
  trajectory: { guide: 'truh-JEK-tuh-ree', tip: '4 syllables · stress on JEK', priority: 3 },
  canonical: { guide: 'kuh-NON-i-kul', tip: '4 syllables · stress on NON', priority: 3 },
  invariant: { guide: 'in-VAIR-ee-unt', tip: '4 syllables · stress on VAIR', priority: 3 },
  invariants: { guide: 'in-VAIR-ee-unts', tip: '4 syllables · stress on VAIR', priority: 3 },
  predicate: { guide: 'PRED-i-kit', tip: 'Noun/adj ends "-kit"; verb ends "-kayt"', priority: 3 },
  deteriorate: { guide: 'di-TEER-ee-uh-rayt', tip: '5 syllables · stress on TEER', priority: 3 },
  extrapolate: { guide: 'ik-STRAP-uh-layt', tip: '4 syllables · stress on STRAP', priority: 3 },
  interpolate: { guide: 'in-TER-puh-layt', tip: '4 syllables · stress on TER', priority: 3 },
  orchestrate: { guide: 'OR-ki-strayt', tip: '"ch" = "k" · stress on OR', priority: 3 },
  simultaneous: { guide: 'sy-mul-TAY-nee-us', tip: '5 syllables · stress on TAY', priority: 3 },
  simultaneously: { guide: 'sy-mul-TAY-nee-us-lee', tip: '6 syllables · stress on TAY', priority: 3 },
  exacerbate: { guide: 'ig-ZAS-er-bayt', tip: '4 syllables · stress on ZAS', priority: 3 },
  specifically: { guide: 'spi-SIF-ik-lee', tip: '4 syllables · stress on SIF', priority: 2 },
  necessarily: { guide: 'nes-uh-SAIR-uh-lee', tip: '5 syllables · stress on SAIR', priority: 2 },
  maintainability: { guide: 'mayn-tay-nuh-BIL-i-tee', tip: '6 syllables · stress on BIL', priority: 2 },
  interoperability: { guide: 'in-ter-op-er-uh-BIL-i-tee', tip: '8 syllables · stress on BIL', priority: 2 },
  infrastructure: { guide: 'IN-fruh-struk-cher', tip: '4 syllables · stress on IN', priority: 2 },
  indices: { guide: 'IN-di-seez', tip: 'Plural of index · stress on IN', priority: 3 },
  matrices: { guide: 'MAY-tri-seez', tip: 'Plural of matrix · stress on MAY', priority: 3 },
  vertices: { guide: 'VER-ti-seez', tip: 'Plural of vertex · stress on VER', priority: 3 },
  criteria: { guide: 'kry-TEER-ee-uh', tip: 'Plural · stress on TEER', priority: 3 },
  criterion: { guide: 'kry-TEER-ee-un', tip: 'Singular · stress on TEER', priority: 3 },
  consensus: { guide: 'kun-SEN-sus', tip: '3 syllables · stress on SEN', priority: 2 },
  dilemma: { guide: 'di-LEM-uh', tip: '3 syllables · stress on LEM', priority: 2 },
  recursive: { guide: 'ri-KUR-siv', tip: '3 syllables · stress on KUR', priority: 2 },
  iterative: { guide: 'IT-er-uh-tiv', tip: '4 syllables · stress on IT', priority: 2 },
  asymptotic: { guide: 'as-im-TOT-ik', tip: 'Silent "p" · stress on TOT', priority: 3 },
  logarithmic: { guide: 'log-uh-RITH-mik', tip: '4 syllables · stress on RITH', priority: 3 },
  semantic: { guide: 'si-MAN-tik', tip: '3 syllables · stress on MAN', priority: 2 },
  syntactic: { guide: 'sin-TAK-tik', tip: '3 syllables · stress on TAK', priority: 2 },
};

const COMMON_LONG_SKIP = new Set([
  'something', 'everything', 'anything', 'everyone', 'someone', 'sometimes', 'somewhere',
  'different', 'important', 'following', 'including', 'beginning', 'generally', 'typically',
  'basically', 'actually', 'probably', 'certainly', 'currently', 'recently', 'directly',
  'quickly', 'usually', 'already', 'another', 'because', 'between', 'through', 'without',
  'however', 'instead', 'whether', 'nothing', 'machine', 'program', 'programs', 'software',
  'computer', 'computers', 'developer', 'developers', 'engineer', 'engineers', 'projects',
  'problems', 'solution', 'solutions', 'business', 'customer', 'customers', 'question',
  'questions', 'practice', 'language', 'languages', 'function', 'functions', 'variable',
  'variables', 'database', 'databases', 'building', 'creating', 'changing', 'thinking',
  'learning', 'teaching', 'reading', 'writing', 'working', 'testing', 'running', 'chapter',
  'section', 'sections', 'example', 'examples', 'feature', 'features', 'version', 'versions',
  'company', 'companies', 'process', 'processes', 'service', 'services', 'network', 'networks',
  'manager', 'managers', 'support', 'default', 'remember', 'consider', 'continue', 'possible',
  'available', 'understand', 'experience', 'information', 'application', 'applications',
  'development', 'environment', 'requirements', 'performance', 'management', 'production',
  'technology', 'everything', 'themselves', 'throughout', 'understand', 'particular',
]);

const PATTERN_TIPS = [
  { re: /tion$/i, tip: '"-tion" sounds like "shun"' },
  { re: /sion$/i, tip: '"-sion" sounds like "zhun" / "shun"' },
  { re: /cious$|tious$/i, tip: 'Ending sounds like "shus"' },
  { re: /ough/i, tip: 'Watch "-ough" vowel sound — check audio' },
  { re: /ph/i, tip: '"ph" sounds like "f"' },
  { re: /^kn/i, tip: 'Silent leading "k"' },
  { re: /^wr/i, tip: 'Silent leading "w"' },
  { re: /^ps/i, tip: 'Silent leading "p"' },
  { re: /gue$/i, tip: 'Silent "-ue" at the end' },
  { re: /que$/i, tip: '"-que" sounds like "k"' },
  { re: /ility$/i, tip: 'Stress falls on the syllable right before "-ity"' },
  { re: /ology$/i, tip: 'Stress falls on "-OL-uh-jee"' },
  { re: /ical$/i, tip: 'Stress falls just before "-ical"' },
];

/**
 * Lightweight heuristic English syllable splitter for reading-aloud pacing.
 */
export function splitSyllables(word) {
  const w = String(word || '').toLowerCase().replace(/[^a-z]/g, '');
  if (w.length <= 4) return [w];

  const vowels = 'aeiouy';
  const isV = (ch) => vowels.includes(ch);
  const parts = [];
  let start = 0;

  for (let i = 1; i < w.length - 1; i++) {
    const prev = w[i - 1];
    const curr = w[i];
    const next = w[i + 1];
    // Split V-C-V before consonant (e.g. re-ver-si-bi-li-ty)
    if (!isV(curr) && isV(prev) && isV(next) && i - start >= 2) {
      // Keep common digraphs together
      const pair = prev + curr;
      const nextPair = curr + next;
      if (!['ch', 'sh', 'th', 'ph', 'wh', 'ck', 'ng', 'qu'].includes(nextPair) && pair !== 'qu') {
        parts.push(w.slice(start, i));
        start = i;
        continue;
      }
    }
    // Split between two consonants V-C-C-V (e.g. prag-mat-ic)
    if (!isV(curr) && !isV(next) && isV(prev) && i + 2 < w.length && isV(w[i + 2])) {
      const cluster = curr + next;
      if (['ch', 'sh', 'th', 'ph', 'wh', 'tr', 'dr', 'pr', 'br', 'cr', 'gr', 'fr', 'pl', 'bl', 'cl', 'gl', 'fl', 'st', 'sp', 'sk', 'sm', 'sn', 'sw', 'qu'].includes(cluster)) {
        if (i - start >= 2) {
          parts.push(w.slice(start, i));
          start = i;
        }
      } else {
        parts.push(w.slice(start, i + 1));
        start = i + 1;
      }
    }
  }
  const tail = w.slice(start);
  if (tail) {
    // Merge trailing silent 'e' fragment back into previous syllable
    if (parts.length > 0 && (tail === 'e' || tail === 'es' || tail === 'ed' && !/[td]$/.test(parts[parts.length - 1]))) {
      parts[parts.length - 1] += tail;
    } else {
      parts.push(tail);
    }
  }
  return parts.filter(Boolean);
}

export const CONFUSION_PAIRS = {
  affect: 'affect (verb: to influence) vs effect (noun: the result)',
  effect: 'effect (noun: the result) vs affect (verb: to influence)',
  principle: 'principle (a rule/truth) vs principal (main/head)',
  principal: 'principal (main/most important) vs principle (a core rule)',
  ensure: 'ensure (make certain) vs insure (financial insurance) vs assure (reassure a person)',
  insure: 'insure (buy insurance) vs ensure (make certain)',
  assure: 'assure (promise/reassure someone) vs ensure (guarantee an outcome)',
  loose: 'loose (not tight, /luːs/) vs lose (fail to keep, /luːz/)',
  lose: 'lose (misplace/fail, /luːz/) vs loose (not tight, /luːs/)',
  complement: 'complement (completes/enhances) vs compliment (praise)',
  compliment: 'compliment (praise) vs complement (pairs well with)',
  precede: 'precede (come before) vs proceed (continue forward)',
  proceed: 'proceed (move forward) vs precede (come before)',
  imply: 'imply (speaker hints it) vs infer (listener concludes it)',
  infer: 'infer (deduce from clues) vs imply (suggest indirectly)',
  discrete: 'discrete (separate/distinct units) vs discreet (careful/private)',
  discreet: 'discreet (tactful/quiet) vs discrete (distinct/separate)',
  advice: 'advice (noun: guidance, /s/) vs advise (verb: to recommend, /z/)',
  advise: 'advise (verb: recommend, /z/) vs advice (noun: guidance, /s/)',
  adapt: 'adapt (adjust to change) vs adopt (choose & take on)',
  adopt: 'adopt (take on/use) vs adapt (modify to fit)',
  allude: 'allude (refer indirectly) vs elude (escape/evade)',
  elude: 'elude (evade/escape) vs allude (hint at)',
  elicit: 'elicit (draw out a response) vs illicit (illegal)',
  eminent: 'eminent (respected/famous) vs imminent (about to happen)',
  imminent: 'imminent (happening very soon) vs eminent (distinguished)',
  farther: 'farther (physical distance) vs further (abstract degree/more)',
  further: 'further (additional/abstract) vs farther (physical distance)',
  stationary: 'stationary (not moving) vs stationery (paper/pens)',
  wary: 'wary (cautious) vs weary (exhausted/tired)',
  weary: 'weary (tired) vs wary (cautious/alert)',
  flout: 'flout (openly disobey a rule) vs flaunt (show off)',
  flaunt: 'flaunt (show off) vs flout (ignore/break a rule)',
  cache: 'cache (/kæʃ/ temporary fast store) vs cash (money)',
  queue: 'queue (/kjuː/ waiting line) vs cue (signal/prompt)',
  cite: 'cite (quote/reference) vs site (location/website) vs sight (vision)',
  peak: 'peak (highest point) vs peek (quick glance) vs pique (spark interest)',
  waive: 'waive (give up a right/rule) vs wave (hand gesture/ocean)',
  prescribe: 'prescribe (recommend a rule/fix) vs proscribe (forbid)',
  proscribe: 'proscribe (ban/forbid) vs prescribe (recommend)',
  perspective: 'perspective (point of view) vs prospective (future/potential)',
  prospective: 'prospective (potential/upcoming) vs perspective (viewpoint)',
  historic: 'historic (famous/momentous) vs historical (related to history)',
  tortuous: 'tortuous (full of twists/complex) vs torturous (painful)',
};

export const SOFTWARE_MEANINGS = {
  abstraction: 'Hiding low-level details behind a simpler interface.',
  artifact: 'A concrete build output (binary, bundle, container image) from CI/build.',
  assertion: 'A runtime check stating a condition that must be true; fails loudly if broken.',
  backpressure: 'Flow control where a slow consumer signals a producer to slow down.',
  boilerplate: 'Repetitive setup code required by a tool/framework with little business logic.',
  bottleneck: 'The single slowest stage or resource capping overall system throughput.',
  brittle: 'Code or tests that break easily when unrelated or minor changes happen.',
  broker: 'A messaging intermediary (Kafka/RabbitMQ) routing events between services.',
  cache: 'A fast temporary store holding results to avoid repeating expensive work.',
  cohesion: 'How closely related the responsibilities inside one module are.',
  contract: 'Explicit preconditions, postconditions, and invariants between caller and provider.',
  coupling: 'How tightly modules depend on each other; low coupling keeps changes isolated.',
  daemon: 'A long-running background service process without direct user interaction.',
  deadlock: 'A standstill where tasks wait forever on locks held by each other.',
  decoupling: 'Separating modules behind clean boundaries so changes do not ripple.',
  deprecated: 'Still works for now, but discouraged and scheduled for future removal.',
  deterministic: 'Always yields the exact same output for the same input.',
  encapsulation: 'Bundling data and behavior while restricting outside access to internal state.',
  entropy: 'Software rot — gradual buildup of disorder and debt when small bugs go unfixed.',
  ephemeral: 'Short-lived by design (temporary containers/tokens) and safe to recreate.',
  facade: 'A simplified front-door API hiding a complex subsystem behind it.',
  fixture: 'A repeatable baseline dataset or state prepared before tests run.',
  garbage: 'Allocated memory no longer reachable and ready for automatic reclamation.',
  harness: 'Scaffolding code/tools built to run, test, or benchmark a module in isolation.',
  heuristic: 'A practical shortcut rule giving a good-enough answer fast.',
  idempotent: 'Safe to retry — running the request twice has the same effect as once.',
  idempotency: 'Repeating the exact same operation produces the same final state as once.',
  immutable: 'State that cannot be changed in place; updates create a new copy.',
  invariant: 'A condition that must always hold true before and after every operation.',
  latency: 'Time a single request waits before receiving a response.',
  marshalling: 'Converting in-memory structures into a wire/storage format and back.',
  middleware: 'Request/response interceptors handling cross-cutting tasks (auth, logging).',
  mock: 'A test double verifying that a unit called a collaborator as expected.',
  monolith: 'An application built and deployed as a single unified unit.',
  observability: 'Diagnosing internal system health purely from logs, metrics, and traces.',
  opaque: 'Intentionally hidden internals (e.g., opaque token) so implementation can change.',
  orthogonal: 'Independent — changing one piece has zero side effects on unrelated pieces.',
  orthogonality: 'Component independence so changes stay localized and low-risk.',
  payload: 'The actual business data carried inside a request or event.',
  polymorphism: 'Using different concrete types interchangeably through one shared interface.',
  prototype: 'A quick, disposable experiment built to test an assumption, then discarded.',
  queue: 'A FIFO buffer decoupling producers from consumers to smooth spikes.',
  refactor: 'Restructuring code for clarity without changing observable behavior.',
  refactoring: 'Improving internal structure step by step while preserving behavior.',
  regression: 'A previously working feature breaking after a new change.',
  reversibility: 'Keeping architecture choices behind abstractions so you can swap tools later.',
  sandbox: 'A restricted environment isolating untrusted or experimental code.',
  schema: 'The formal contract defining tables, field types, and constraints.',
  serialization: 'Encoding structured objects into bytes/JSON for storage or network transport.',
  shard: 'A horizontal slice of a database stored on a separate machine to scale.',
  stale: 'Cached or replicated data that no longer reflects the latest write.',
  stub: 'A minimal test double returning canned data in place of a real dependency.',
  throughput: 'Total volume of requests, bytes, or jobs processed per unit of time.',
  tracer: 'A thin working end-to-end slice proving architecture across all layers early.',
};

// Common English idioms & phrasal verbs in technical books with plain + Egyptian/Arabic glosses
export const IDIOMS_LIST = [
  { phrase: 'rule of thumb', meaning: 'A practical rough guideline based on experience, not an exact formula.', arabic: 'قاعدة تقريبية / بالتقريب من الخبرة' },
  { phrase: 'silver bullet', meaning: 'A magical one-size-fits-all fix (usually doesn’t exist in software).', arabic: 'حل سحري لكل المشاكل' },
  { phrase: 'boils down to', meaning: 'Reduces to the single most important point.', arabic: 'الخلاصة في النهاية / يتلخص في' },
  { phrase: 'boil down to', meaning: 'Reduce to the single most important point.', arabic: 'يتلخص في / الخلاصة' },
  { phrase: 'at odds with', meaning: 'In conflict or disagreement with something.', arabic: 'على خلاف مع / متعارض مع' },
  { phrase: 'cut corners', meaning: 'Take shortcuts that sacrifice quality to save time or effort.', arabic: 'يستسهل / يختصر على حساب الجودة' },
  { phrase: 'cutting corners', meaning: 'Taking shortcuts that sacrifice quality to save time.', arabic: 'الاستسهال على حساب الجودة' },
  { phrase: 'in the long run', meaning: 'Over a long period of time; eventually.', arabic: 'على المدى الطويل' },
  { phrase: 'take for granted', meaning: 'Assume something will always work without appreciating or checking it.', arabic: 'يعتبره أمر مُسلَّم به' },
  { phrase: 'taken for granted', meaning: 'Assumed to be true or guaranteed without questioning.', arabic: 'مُسلَّم به بدون مراجعة' },
  { phrase: 'bite the bullet', meaning: 'Accept and do a painful, unavoidable task right away.', arabic: 'يواجه الصعب ويخلّصه' },
  { phrase: 'out of the box', meaning: 'Ready to work immediately with default setup, no extra config.', arabic: 'جاهز للعمل مباشرة بدون إعدادات' },
  { phrase: 'under the hood', meaning: 'Inside the hidden internal implementation.', arabic: 'من جوه / في التفاصيل الداخلية' },
  { phrase: 'edge case', meaning: 'An unusual boundary condition that happens at extreme inputs.', arabic: 'حالة طرفية / استثنائية' },
  { phrase: 'edge cases', meaning: 'Unusual boundary conditions at extreme or rare inputs.', arabic: 'حالات طرفية / استثنائية' },
  { phrase: 'sanity check', meaning: 'A quick basic test to confirm an idea or result isn’t obviously wrong.', arabic: 'فحص سريع للتأكد إن المنطق سليم' },
  { phrase: 'on the fly', meaning: 'Dynamically while running, without stopping or pre-computing.', arabic: 'أثناء التشغيل / لحظيًا' },
  { phrase: 'from scratch', meaning: 'Starting completely from zero with nothing prebuilt.', arabic: 'من الصفر' },
  { phrase: 'back of the envelope', meaning: 'A rough, quick calculation done in minutes.', arabic: 'حسبة سريعة وتقريبية' },
  { phrase: 'in a nutshell', meaning: 'Summarized briefly in just a few words.', arabic: 'باختصار شديد / في كلمتين' },
  { phrase: 'grain of salt', meaning: 'With healthy skepticism — don’t accept it blindly.', arabic: 'بشيء من الشك / متصدّقش عمياني' },
  { phrase: 'double-edged sword', meaning: 'Something with both strong benefits and serious downsides.', arabic: 'سلاح ذو حدين' },
  { phrase: 'low-hanging fruit', meaning: 'The easiest wins you can achieve quickly with little effort.', arabic: 'مكاسب سريعة وسهلة' },
  { phrase: 'reinvent the wheel', meaning: 'Waste time rebuilding something that already exists and works well.', arabic: 'يعيد اختراع العجلة' },
  { phrase: 'slippery slope', meaning: 'A small bad step that triggers a chain of worse consequences.', arabic: 'منحدر خطر / أول الغيث السيء' },
  { phrase: 'red herring', meaning: 'A misleading clue that distracts you from the real root cause.', arabic: 'تشتيت / دليل مضلل' },
  { phrase: 'rabbit hole', meaning: 'A deep tangent that eats hours away from the original task.', arabic: 'دوامة تفاصيل تضيّع الوقت' },
  { phrase: 'broken window', meaning: 'A small left-unfixed flaw that signals neglect and invites more rot.', arabic: 'شباك مكسور (إهمال بسيط يجرّ إهمال أكبر)' },
  { phrase: 'broken windows', meaning: 'Small unfixed flaws that breed carelessness across a codebase.', arabic: 'النوافذ المكسورة (تراكم الإهمال)' },
  { phrase: 'boiling frog', meaning: 'Gradual decay you fail to notice until it is too late.', arabic: 'تدهور تدريجي لا نلاحظه إلا متأخرًا' },
  { phrase: 'stone soup', meaning: 'Starting with a small working catalyst so others join and build together.', arabic: 'بداية بسيطة تشجّع الكل يشارك' },
  { phrase: 'tracer bullet', meaning: 'A thin working end-to-end code slice giving fast real feedback.', arabic: 'نموذج حي كامل من أول خطوة لآخرها' },
  { phrase: 'tracer bullets', meaning: 'Working end-to-end vertical slices built early for real feedback.', arabic: 'شرائح عمل كاملة للتجربة المبكرة' },
  { phrase: 'rubber duck', meaning: 'Explaining a bug step by step aloud until you spot the answer yourself.', arabic: 'شرح المشكلة بصوت عالٍ لاكتشاف الحل' },
  { phrase: 'technical debt', meaning: 'Future rework cost created by shipping a quick-and-dirty shortcut now.', arabic: 'ديون تقنية (تكلفة اختصارات مؤقتة)' },
  { phrase: 'scope creep', meaning: 'Requirements slowly expanding beyond the agreed plan.', arabic: 'توسّع المتطلبات بشكل غير منضبط' },
  { phrase: 'happy path', meaning: 'The ideal default scenario where nothing fails or throws errors.', arabic: 'المسار المثالي بدون أخطاء' },
  { phrase: 'fail fast', meaning: 'Detect and report errors immediately instead of hiding bad state.', arabic: 'اكتشف الفشل فورًا ولا تخفيه' },
  { phrase: 'the bottom line', meaning: 'The final, decisive takeaway or outcome.', arabic: 'الخلاصة / بيت القصيد' },
  { phrase: 'at the end of the day', meaning: 'Ultimately, when everything is considered.', arabic: 'في نهاية المطاف' },
  { phrase: 'by and large', meaning: 'Generally speaking; on the whole.', arabic: 'بشكل عام / على وجه العموم' },
  { phrase: 'for the sake of', meaning: 'For the purpose or benefit of.', arabic: 'من أجل / حفاظًا على' },
  { phrase: 'in light of', meaning: 'Taking this new fact or context into consideration.', arabic: 'في ضوء / بناءً على' },
  { phrase: 'in the wake of', meaning: 'Immediately following (usually a major event or change).', arabic: 'في أعقاب / بعد حدوث' },
  { phrase: 'as a matter of fact', meaning: 'Actually; in reality (often adding emphasis).', arabic: 'في الواقع / في الحقيقة' },
  { phrase: 'first and foremost', meaning: 'Most importantly, before anything else.', arabic: 'أولًا وقبل كل شيء' },
  { phrase: 'more often than not', meaning: 'Usually; in most cases.', arabic: 'في أغلب الأحيان' },
  { phrase: 'sooner or later', meaning: 'Eventually; inevitably at some point.', arabic: 'عاجلًا أم آجلًا' },
  { phrase: 'time and again', meaning: 'Repeatedly; over and over.', arabic: 'مرارًا وتكرارًا' },
  { phrase: 'up and running', meaning: 'Installed, configured, and actively working.', arabic: 'شغّال وجاهز تمامًا' },
  { phrase: 'trial and error', meaning: 'Testing approaches and learning from mistakes until one works.', arabic: 'بالتجربة والخطأ' },
  { phrase: 'wear and tear', meaning: 'Gradual damage from normal everyday use.', arabic: 'الاستهلاك والتآكل الطبيعي' },
  { phrase: 'hand in hand', meaning: 'Closely connected and happening together.', arabic: 'يدًا بيد / متلازمان' },
  { phrase: 'state of the art', meaning: 'The most modern and advanced level currently available.', arabic: 'أحدث ما توصل إليه العلم/التقنية' },
  { phrase: 'second nature', meaning: 'A habit so well practiced that you do it automatically.', arabic: 'عادة تلقائية / طبع ثانٍ' },
  { phrase: 'turn a blind eye', meaning: 'Deliberately ignore a known problem.', arabic: 'يغض الطرف / يتجاهل المشكلة عمدًا' },
  { phrase: 'trade-off', meaning: 'A balance where gaining one quality means giving up some of another.', arabic: 'مقايضة / موازنة بين المزايا والعيوب' },
  { phrase: 'trade-offs', meaning: 'Balances where improving one property costs another.', arabic: 'مقايضات / موازنات تصميمية' },
  { phrase: 'trade off', meaning: 'Give up one benefit in exchange for another.', arabic: 'يوازن / يقايض بين خيارين' },
  { phrase: 'get rid of', meaning: 'Remove or eliminate something unwanted.', arabic: 'يتخلص من' },
  { phrase: 'come up with', meaning: 'Invent, propose, or discover an idea or solution.', arabic: 'يبتكر / يتوصل إلى فكرة' },
  { phrase: 'figure out', meaning: 'Work through a problem until you understand or solve it.', arabic: 'يفهم / يستنتج الحل' },
  { phrase: 'iron out', meaning: 'Smooth away small remaining bugs or disagreements.', arabic: 'يحل المشاكل البسيطة المتبقية' },
  { phrase: 'fall back on', meaning: 'Rely on a backup plan when the primary option fails.', arabic: 'يلجأ للخطة البديلة' },
  { phrase: 'pay off', meaning: 'Deliver worthwhile results later for effort invested now.', arabic: 'يؤتي ثماره' },
  { phrase: 'rule out', meaning: 'Eliminate as a possibility.', arabic: 'يستبعد تمامًا' },
  { phrase: 'pin down', meaning: 'Identify or define something precisely.', arabic: 'يحدد بدقة' },
  { phrase: 'zero in on', meaning: 'Focus tightly on the exact cause or target.', arabic: 'يركّز بدقة على' },
];

const IDIOM_REGEX = new RegExp(
  `\\b(${IDIOMS_LIST.map((i) => i.phrase.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).sort((a, b) => b.length - a.length).join('|')})\\b`,
  'gi'
);
const IDIOM_MAP = new Map(IDIOMS_LIST.map((i) => [i.phrase.toLowerCase(), i]));

export function findIdiomsInText(text) {
  if (!text || text.length < 6) return [];
  const hits = [];
  IDIOM_REGEX.lastIndex = 0;
  let m;
  while ((m = IDIOM_REGEX.exec(text)) !== null) {
    const entry = IDIOM_MAP.get(m[0].toLowerCase());
    if (!entry) continue;
    hits.push({
      phrase: m[0],
      start: m.index,
      end: m.index + m[0].length,
      meaning: entry.meaning,
      arabic: entry.arabic,
    });
  }
  return hits;
}

export function lookupClientSoftwareMeaning(rawWord) {
  const lower = String(rawWord || '').trim().toLowerCase().replace(/^[^a-z]+|[^a-z]+$/g, '');
  if (!lower) return '';
  if (SOFTWARE_MEANINGS[lower]) return SOFTWARE_MEANINGS[lower];
  for (const suf of ['s', 'es', 'ed', 'ing']) {
    if (lower.endsWith(suf) && lower.length > suf.length + 3) {
      const stem = lower.slice(0, -suf.length);
      if (SOFTWARE_MEANINGS[stem]) return SOFTWARE_MEANINGS[stem];
      if (SOFTWARE_MEANINGS[`${stem}e`]) return SOFTWARE_MEANINGS[`${stem}e`];
    }
  }
  return '';
}

export function lookupConfusionTip(rawWord) {
  const lower = String(rawWord || '').trim().toLowerCase().replace(/^[^a-z]+|[^a-z]+$/g, '');
  if (!lower) return '';
  return CONFUSION_PAIRS[lower] || '';
}

/**
 * Analyze an English word and return a read-aloud hint object, or null if it's an everyday word.
 * @param {string} rawWord
 * @param {Map|null} glossaryMap
 * @param {'a1'|'b1'|'c1'} hintLevel - CEFR hint density dial
 */
export function getWordReadingHint(rawWord, glossaryMap = null, hintLevel = 'b1') {
  const cleaned = String(rawWord || '').trim().replace(/^[^A-Za-z]+|[^A-Za-z]+$/g, '');
  if (cleaned.length < 4 || /[^A-Za-z]/.test(cleaned)) return null;
  const lower = cleaned.toLowerCase();
  const level = hintLevel === 'a1' || hintLevel === 'c1' ? hintLevel : 'b1';
  const techMeaning = lookupClientSoftwareMeaning(cleaned);
  const confusionTip = lookupConfusionTip(cleaned);

  // 1. Track's curated glossary.json takes top priority
  if (glossaryMap && glossaryMap.has(lower)) {
    const g = glossaryMap.get(lower);
    const guide = g.syllables || splitSyllables(cleaned).join('·');
    return {
      kind: 'word',
      word: cleaned,
      guide,
      ipa: g.ipa || '',
      arabicHint: g.arabicHint || '',
      techMeaning,
      confusionTip,
      tip: g.simpleMeaning || 'Curated cabin vocabulary',
      tier: 'tricky',
      priority: 4,
    };
  }

  // 2. Built-in Tricky Pronunciation Dictionary (exact or simple plural/past stem)
  const hit =
    TRICKY_WORDS[lower] ||
    (lower.endsWith('s') && TRICKY_WORDS[lower.slice(0, -1)]) ||
    (lower.endsWith('es') && TRICKY_WORDS[lower.slice(0, -2)]) ||
    (lower.endsWith('d') && TRICKY_WORDS[lower.slice(0, -1)]) ||
    (lower.endsWith('ed') && TRICKY_WORDS[lower.slice(0, -2)]);

  if (hit) {
    // In C1 Focus mode, skip everyday priority <= 2 words; keep only genuine pronunciation traps (priority 3)
    if (level === 'c1' && (hit.priority || 0) < 3) {
      return null;
    }
    return {
      kind: 'word',
      word: cleaned,
      guide: hit.guide,
      ipa: '',
      arabicHint: '',
      techMeaning,
      confusionTip,
      tip: hit.tip,
      tier: hit.priority >= 3 ? 'tricky' : 'syllable',
      priority: hit.priority,
    };
  }

  // 3. Commonly confused sound-alikes or key software-meaning words
  if (confusionTip) {
    const syl = splitSyllables(cleaned);
    return {
      kind: 'word',
      word: cleaned,
      guide: syl.length > 1 ? syl.join('·') : cleaned.toLowerCase(),
      ipa: '',
      arabicHint: '',
      techMeaning,
      confusionTip,
      tip: 'Watch out for this commonly confused pair',
      tier: 'syllable',
      priority: 2.5,
    };
  }

  // In C1 Focus mode, stop here (only idioms, seen-before, glossary, priority-3 traps & sound-alikes)
  if (level === 'c1') return null;

  if (techMeaning) {
    const syl = splitSyllables(cleaned);
    return {
      kind: 'word',
      word: cleaned,
      guide: syl.length > 1 ? syl.join('·') : cleaned.toLowerCase(),
      ipa: '',
      arabicHint: '',
      techMeaning,
      confusionTip: '',
      tip: 'Software engineering term',
      tier: 'syllable',
      priority: 2.2,
    };
  }

  // 4. Auto-detect multi-syllable words (A1/A2 assists >= 6 letters / 2+ syllables; B1/B2 assists >= 10 letters / 3+ syllables)
  const minLen = level === 'a1' ? 6 : 10;
  const minSyl = level === 'a1' ? 2 : 3;
  if (cleaned.length < minLen || COMMON_LONG_SKIP.has(lower)) return null;
  if (cleaned === cleaned.toUpperCase()) return null;

  const syl = splitSyllables(cleaned);
  if (syl.length < minSyl) return null;

  const matchedPattern = PATTERN_TIPS.find((p) => p.re.test(lower));
  return {
    kind: 'word',
    word: cleaned,
    guide: syl.join('·'),
    ipa: '',
    arabicHint: '',
    techMeaning: '',
    confusionTip: '',
    tip: matchedPattern
      ? `${syl.length} syllables · ${matchedPattern.tip}`
      : `${syl.length} syllables — pace slowly by chunk`,
    tier: 'syllable',
    priority: matchedPattern ? 2 : 1,
  };
}
