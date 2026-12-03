import './artifact.css';
import { render } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { setDataBase, getJSON, loadMeta, loadCore, loadAgg, loadGeo, type Meta } from '../src/lib/data';
import { setLinker, setPreview, type Route } from '../src/lib/links';
import { buildProfile } from '../src/lib/profile';
import type { Lang } from '../src/lib/format';
import Header from '../src/components/Header';
import Footer from '../src/components/Footer';
import HomeView from '../src/components/HomeView';
import Explorer from '../src/components/Explorer';
import ProfileView from '../src/components/ProfileView';
import StoryView from '../src/components/StoryView';
import DataView from '../src/components/DataView';
import { WhichMeasure, CiteView, AboutView } from '../src/components/SmallViews';
import GlossaryView from '../src/components/GlossaryView';
import RankingsView from '../src/components/RankingsView';
import CompareView from '../src/components/CompareView';
import ValidationView from '../src/components/ValidationView';
import AnomaliesView from '../src/components/AnomaliesView';

setDataBase('./app-data/v1/');
setPreview(true);
setLinker((r: Route, _lang: Lang, a?: string) => {
  switch (r) {
    case 'home': return '#home';
    case 'explore': return '#explore';
    case 'municipality': return a === '020101' ? '#la-paz' : `#m-${a}`;
    case 'learn': case 'story': return '#learn';
    case 'which': return '#which-measure';
    case 'data': return a === 'dmsp-like' ? '#data-dmsp' : a === 'shared' ? '#data-shared' : '#data';
    case 'docs': return '#docs';
    default: return `#${r}`;
  }
});
const SITE = 'https://quarcs-lab.github.io/ntl4bolivia';

function useJSON<T>(p: string | null) {
  const [v, setV] = useState<T | null>(null);
  useEffect(() => { setV(null); if (p) getJSON<T>(p).then(setV).catch(() => setV(null)); }, [p]);
  return v;
}

function Profile({ lang, id }: { lang: Lang; id: string }) {
  const [p, setP] = useState<any>(null);
  const [meta, setMeta] = useState<Meta | null>(null);
  useEffect(() => {
    setP(null);
    Promise.all([loadMeta(), loadCore('viirs'), loadCore('dmsp'), loadAgg('viirs'), loadAgg('dmsp'), getJSON<any>('units.json'), loadGeo()])
      .then(([m, cv, cd, av, ad, units, topo]) => { setMeta(m); setP(buildProfile(id, m, { viirs: cv, dmsp: cd }, { viirs: av, dmsp: ad }, units[id], topo)); });
  }, [id]);
  if (!p || !meta) return <div class="card p-10 mt-8 text-center text-ink-2 animate-pulse">Loading…</div>;
  return <ProfileView key={id} lang={lang} p={p} measures={meta.measures} unitsText={meta.units_text} preview />;
}

function Docs({ lang }: { lang: Lang }) {
  const es = lang === 'es';
  const docs = [['Data guide', 'DATA_GUIDE.md'], ['Data and methods', 'METHODS.md'], ['Quality and limitations', 'QUALITY.md'], ['Replication', 'REPLICATION.md'],
    ['Pipeline reference (Earth Engine)', 'README.md'], ['Primer: remote sensing from zero', 'PRIMER.md'], ['Exercises (lab sheet)', 'EXERCISES.md'],
    ['Audit', 'AUDIT.md'], ['Claims register', 'CLAIMS.md'], ['Decision log', 'DECISIONS.md'], ['Changelog', 'CHANGELOG.md']];
  return (
    <div class="pt-10 max-w-[900px]">
      <h1 class="text-[36px] font-semibold tracking-tight">{es ? 'Documentación' : 'Documentation'}</h1>
      <p class="mt-3 text-ink-2">{es
        ? 'En el sitio, cada documento del pipeline se publica completo (fórmulas incluidas) para ambas series: 22 páginas con índice lateral y tabla de contenidos. Esta vista previa no las incluye; esta es la lista.'
        : 'On the site, every pipeline document is rendered in full (formulas included) for both series: 22 pages with a side menu and a table of contents. This preview leaves them out; here is the list.'}</p>
      <ul class="mt-6 card divide-y divide-white/[.06]">
        {docs.map(([t, f]) => <li class="px-5 py-3 flex justify-between gap-3"><span>{t}</span><span class="text-ink-3 text-[12.5px] font-mono">{f}</span></li>)}
      </ul>
      <a class="btn mt-6" href="#learn">{es ? 'Empezar por la historia' : 'Start with the story'} →</a>
    </div>
  );
}

function App() {
  const read = () => (location.hash.replace(/^#/, '') || 'home');
  const [route, setRoute] = useState(read());
  const [lang, setLang] = useState<Lang>('en');
  useEffect(() => { const f = () => { setRoute(read()); window.scrollTo(0, 0); }; window.addEventListener('hashchange', f); return () => window.removeEventListener('hashchange', f); }, []);
  useEffect(() => { document.documentElement.lang = lang; document.getElementById('boot')?.remove(); }, [lang]);
  const meta = useJSON<Meta>('meta.json');
  const story = useJSON<any>(route === 'learn' ? 'story.json' : null);
  const glossary = useJSON<any>(route === 'glossary' ? 'glossary.json' : null);
  const catalog = useJSON<any>(route.startsWith('data') || route === 'about' ? 'catalog.json' : null);
  const unit = route === 'la-paz' ? '020101' : route.startsWith('m-') ? route.slice(2) : null;
  const active: Route | undefined = route === 'home' ? 'home' : route === 'explore' ? 'explore' : unit ? 'municipality'
    : route === 'learn' || route === 'which-measure' || route === 'glossary' ? 'learn' : route.startsWith('data') ? 'data' : route === 'docs' ? 'docs' : (route as Route);
  let view;
  if (route === 'home') view = <HomeView lang={lang} />;
  else if (route === 'explore') view = <><div class="pt-6 pb-4"><h1 class="text-[28px] font-semibold tracking-tight">{lang === 'es' ? 'Explorar el mapa' : 'Explore the map'}</h1></div><Explorer lang={lang} urlState={false} /></>;
  else if (unit && /^\d{6}$/.test(unit)) view = <Profile lang={lang} id={unit} />;
  else if (route === 'learn') view = story ? <StoryView lang={lang} n={story} /> : null;
  else if (route === 'which-measure') view = meta ? <WhichMeasure lang={lang} measures={meta.measures} /> : null;
  else if (route === 'glossary') view = glossary ? <GlossaryView lang={lang} entries={glossary} /> : null;
  else if (route.startsWith('data')) view = catalog ? <DataView lang={lang} ds={route === 'data-dmsp' ? 'dmsp-like' : route === 'data-shared' ? 'shared' : 'viirs-like'} files={catalog.files} siteUrl={SITE} dataBase="" preview /> : null;
  else if (route === 'docs') view = <Docs lang={lang} />;
  else if (route === 'cite') view = <CiteView lang={lang} />;
  else if (route === 'rankings') view = <RankingsView lang={lang} />;
  else if (route === 'compare') view = <CompareView lang={lang} />;
  else if (route === 'validation') view = <ValidationView lang={lang} />;
  else if (route === 'anomalies') view = <AnomaliesView lang={lang} />;
  else if (route === 'about') view = <AboutView lang={lang} built={catalog?.built} />;
  else view = <HomeView lang={lang} />;
  return (
    <>
      <Header lang={lang} active={active} onLang={() => setLang(lang === 'en' ? 'es' : 'en')} />
      <main class={`mx-auto px-4 ${['explore', 'home', 'learn', 'rankings', 'compare', 'validation', 'anomalies'].includes(route) || route.startsWith('data') ? 'max-w-[1400px]' : 'max-w-[1200px]'}`}>{view}</main>
      <Footer lang={lang} />
    </>
  );
}

render(<App />, document.getElementById('app')!);
