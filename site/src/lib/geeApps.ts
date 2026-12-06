// The Google Earth Engine apps, one per dataset (gee-apps/ in the repository): four annual, two monthly (2.1). Each is the script
// gee-apps/<dataset>.js, published from the Earth Engine Code Editor under the Cloud project below (the
// owner's apps project; the data assets live in ee-carlosmendez777) as "ntl4bolivia-<dataset>". An app reads
// its language from the URL fragment (#lang=es).
import type { DatasetId } from './eras';
import type { MonthlyId } from './periods';
type AppId = DatasetId | MonthlyId;
import type { Lang } from './format';

export const GEE_PROJECT = 'carlos-mendez';
export const geeAppName = (ds: AppId) => `ntl4bolivia-${ds}`;
export const geeAppUrl = (ds: AppId, lang: Lang = 'en') =>
  `https://${GEE_PROJECT}.projects.earthengine.app/view/${geeAppName(ds)}${lang === 'es' ? '#lang=es' : ''}`;
export const geeScriptUrl = (ds: AppId) => `https://github.com/quarcs-lab/ntl4bolivia/blob/main/gee-apps/${ds}.js`;
export const GEE_FOLDER = 'https://github.com/quarcs-lab/ntl4bolivia/tree/main/gee-apps';
