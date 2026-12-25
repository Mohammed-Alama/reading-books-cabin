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

/**
 * Analyze an English word and return a read-aloud hint object, or null if it's an everyday word.
 */
export function getWordReadingHint(rawWord, glossaryMap = null) {
  const cleaned = String(rawWord || '').trim().replace(/^[^A-Za-z]+|[^A-Za-z]+$/g, '');
  if (cleaned.length < 4 || /[^A-Za-z]/.test(cleaned)) return null;
  const lower = cleaned.toLowerCase();

  // 1. Track's curated glossary.json takes top priority
  if (glossaryMap && glossaryMap.has(lower)) {
    const g = glossaryMap.get(lower);
    const guide = g.syllables || splitSyllables(cleaned).join('·');
    return {
      word: cleaned,
      guide,
      ipa: g.ipa || '',
      arabicHint: g.arabicHint || '',
      tip: g.simpleMeaning || 'Curated cabin vocabulary',
      tier: 'tricky', // shows inline ruby pronunciation pill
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
    return {
      word: cleaned,
      guide: hit.guide,
      ipa: '',
      arabicHint: '',
      tip: hit.tip,
      tier: hit.priority >= 3 ? 'tricky' : 'syllable',
      priority: hit.priority,
    };
  }

  // 3. Auto-detect long multi-syllable or tricky-pattern words (>= 9 letters)
  if (cleaned.length < 9 || COMMON_LONG_SKIP.has(lower)) return null;
  // Ignore ALL-CAPS acronyms or URLs
  if (cleaned === cleaned.toUpperCase()) return null;

  const syl = splitSyllables(cleaned);
  if (syl.length < 3) return null;

  const matchedPattern = PATTERN_TIPS.find((p) => p.re.test(lower));
  return {
    word: cleaned,
    guide: syl.join('·'),
    ipa: '',
    arabicHint: '',
    tip: matchedPattern
      ? `${syl.length} syllables · ${matchedPattern.tip}`
      : `${syl.length} syllables — pace slowly by chunk`,
    tier: 'syllable',
    priority: matchedPattern ? 2 : 1,
  };
}
