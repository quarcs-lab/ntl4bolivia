// The content of the AI & LLMs page (/ai/, English only), shared by the page and its Markdown copy (/ai/index.md).

export const WHEEL = 'ntl4bolivia_mcp-2.2.0-py3-none-any.whl';

export type Install = { client: string; where?: string; code: string; lang: 'sh' | 'json' };
export const installs = (site: string): Install[] => {
  const wheel = `${site}mcp/${WHEEL}`;
  const cfg = (key: string, extra = '') => JSON.stringify({ [key]: { ntl4bolivia: { ...(extra ? { type: extra } : {}), command: 'uvx', args: ['--from', wheel, 'ntl4bolivia-mcp'] } } }, null, 2);
  return [
    { client: 'Claude Code', code: `claude mcp add ntl4bolivia -- uvx --from ${wheel} ntl4bolivia-mcp`, lang: 'sh' },
    { client: 'Claude Desktop', where: 'Settings → Developer → Edit config (claude_desktop_config.json)', code: cfg('mcpServers'), lang: 'json' },
    { client: 'Cursor', where: '.cursor/mcp.json in a project, or ~/.cursor/mcp.json', code: cfg('mcpServers'), lang: 'json' },
    { client: 'VS Code', where: '.vscode/mcp.json', code: cfg('servers', 'stdio'), lang: 'json' },
    { client: 'From a clone of the repository', code: 'git clone https://github.com/quarcs-lab/ntl4bolivia\nuv run --directory ntl4bolivia/mcp ntl4bolivia-mcp', lang: 'sh' },
  ];
};

export type Prompt = { title: string; text: string; needs: 'any' | 'mcp' };
export const PROMPTS: { audience: string; lead: string; prompts: Prompt[] }[] = [
  {
    audience: 'Researchers',
    lead: 'With the MCP server, the assistant computes from the data; without it, give it llms-full.txt and the API.',
    prompts: [
      { title: 'Growth with the right dataset', needs: 'mcp', text: 'Using the NTL4Bolivia tools, how much did night lights grow in El Alto and in Santa Cruz de la Sierra from 2013 to 2024? Use the dataset and statistic the evaluation recommends for growth within an era, report log changes, name the dataset, statistic and version, and list the caveats.' },
      { title: 'A change across the seam, honestly', needs: 'mcp', text: 'With NTL4Bolivia, estimate the change in night lights for the department of Potosí from 1993 to 2024. The span crosses the VIIRS-like seam: use the growth tool with the plain mean, report the 95 % interval and say whether the evaluation validates this use. Then try the share of lit land and explain why the server refuses it.' },
      { title: 'SQL on the panels', needs: 'mcp', text: 'With NTL4Bolivia, list the tables, then write and run one SQL query that gives, for each department, the median 2013–2024 log change of ntl_mean in viirs-like-original among units lit in both years, with the number of units. Show the query.' },
      { title: 'Light and the census', needs: 'mcp', text: 'In NTL4Bolivia, how strongly does night light track census electrification across municipalities within departments in 2012 and 2024? Compare the plain mean and the PW mean with the evaluation’s C5 values, then try ntl_p99 and say that it was not evaluated.' },
      { title: 'Which dataset for my regression?', needs: 'any', text: 'I want to regress municipal poverty on night lights in Bolivia, 2001–2012, using NTL4Bolivia. Read https://quarcs-lab.github.io/ntl4bolivia/llms-full.txt, tell me which dataset and statistic to use and why, and what to watch for (the seam, zeros, the January 2017 step).' },
    ],
  },
  {
    audience: 'Students and teachers',
    lead: 'The PRIMER and EXERCISES of each dataset are written for beginners; the assistant can quote them.',
    prompts: [
      { title: 'Why the seam matters', needs: 'any', text: 'Using https://quarcs-lab.github.io/ntl4bolivia/llms-full.txt, explain to first-year students why NTL4Bolivia never reports a 1992–2024 growth rate for the original datasets. Use one number from the findings and keep it under 200 words.' },
      { title: 'Plain mean or population-weighted?', needs: 'any', text: 'Explain the difference between a plain mean and a population-weighted mean of night lights, with the example of Bolivia in 2024 from the NTL4Bolivia findings (https://quarcs-lab.github.io/ntl4bolivia/findings/index.md). When would a student pick each?' },
      { title: 'A class exercise', needs: 'mcp', text: 'With the NTL4Bolivia tools, prepare a 30-minute class exercise: students pick a municipality, read its profile, compute its growth within each era in viirs-like-original (ntl_mean), and explain one caveat. Give the steps and an answer key for Sucre.' },
      { title: 'Which statistic tells what?', needs: 'mcp', text: 'With the NTL4Bolivia tools, for La Paz and El Alto in 2024, compare the plain mean, the PW mean, the maximum, the share of lit land and the share of people in lit pixels (viirs-like-original). Explain in plain words what each statistic says about the two municipalities.' },
      { title: 'Check my understanding', needs: 'any', text: 'Quiz me with five questions on the NTL4Bolivia findings (https://quarcs-lab.github.io/ntl4bolivia/findings/index.md): the seam, zeros in DMSP-like, partial years, the evaluation’s recommendation, and the reharmonized intervals. Give feedback after each answer.' },
    ],
  },
  {
    audience: 'Developers and agents',
    lead: 'Everything is static: plain GET requests, no key, CORS open. The OpenAPI file describes every path.',
    prompts: [
      { title: 'A small dashboard', needs: 'any', text: 'Build a single-page web app that fetches https://quarcs-lab.github.io/ntl4bolivia/api/v2/datasets/viirs-like-original/aggregates.json, lets the user pick a statistic, and plots each department’s value 2013–2024 (the VIIRS era only), with the dataset id, statistic, version and citation under the chart.' },
      { title: 'A Python client', needs: 'any', text: 'Read https://quarcs-lab.github.io/ntl4bolivia/api/v2/openapi.json and write a small typed Python client for the NTL4Bolivia API, with a function that returns one unit’s series of one statistic in one dataset as a pandas DataFrame and refuses a growth rate across the seam on an original dataset.' },
      { title: 'An agent workflow', needs: 'mcp', text: 'Using the NTL4Bolivia MCP tools, find the ten municipalities whose light grew fastest in 2014–2024 in dmsp-like-original (ntl_mean), then for each read its census electrification in 2012 and 2024, and return a JSON list with the dataset, statistic, version and caveats.' },
    ],
  },
];

export const SESSION = [
  ['You', 'Which dataset should I use for growth in El Alto since 2013, and how much did it grow?'],
  ['Assistant → get_recommendation(purpose="growth within an era")', '`viirs-like-original/ntl_mean` (VIIRS-like): the original dataset’s plain mean, decided by the frozen tie-breaker.'],
  ['Assistant → growth(dataset="viirs-like-original", statistic="ntl_mean", start=2013, end=2024, unit="El Alto")', 'log change and percent change, dataset_used, statistic, caveats (the January 2017 step), sources, cite'],
  ['Assistant', 'El Alto’s light rose by about +0.55 log points (≈ +73 %) from 2013 to 2024 in viirs-like-original, ntl_mean, NTL4Bolivia 2.2. In January 2017 the VIIRS input changed; the brightest fifth, El Alto’s, stepped up by about +0.09 log points then. Cite: …'],
];

export const apiExamples = (site: string) => ({
  curl: `curl ${site}api/v2/units/BO-04-17-02.json`,
  python: `import pandas as pd, requests
api = "${site}api/v2/"
units = pd.DataFrame(requests.get(api + "units.json").json()["units"])
y = requests.get(api + "datasets/viirs-like-original/years/2024.json").json()
cs = pd.DataFrame(y["rows"], columns=y["fields"])        # 343 units x every statistic
top = cs.nsmallest(10, "rank_ntl_mean")[["name", "dept", "ntl_mean", "ntl_max", "share_lit"]]
panel = pd.read_csv("${site}data/viirs-like-original/data/panel.csv", dtype={"geo_id": str, "ine_mun_id": str})`,
  r: `library(jsonlite)
api <- "${site}api/v2/"
u <- fromJSON(paste0(api, "units/BO-04-17-02.json"))
u$datasets[["viirs-like-original"]]$statistics$ntl_mean   # 1992-2024
y <- fromJSON(paste0(api, "datasets/viirs-like-original/years/2024.json"))
cs <- setNames(as.data.frame(y$rows), y$fields)
panel <- read.csv("${site}data/viirs-like-original/data/panel.csv", colClasses = c(geo_id = "character", ine_mun_id = "character"))`,
  js: `const api = "${site}api/v2/";
const a = await (await fetch(api + "datasets/viirs-like-original/aggregates.json")).json();
console.log(a.zones.map((z) => [z.name, z.values.ntl_mean.at(-1)]));`,
});
