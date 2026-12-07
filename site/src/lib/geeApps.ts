// The Google Earth Engine apps (gee-apps/ in the repository): one per dataset, four annual and two monthly (2.1), and a viewer
// of NASA's Black Marble daily night lights. Each is the script gee-apps/<id>.js, published from the Earth Engine Code Editor
// under the Cloud project below (the owner's apps project; the data assets live in ee-carlosmendez777) as "ntl4bolivia-<id>".
// An app reads its language from the URL fragment (#lang=es).
import type { DatasetId } from './eras';
import type { MonthlyId } from './periods';
/** The daily app: NASA's Black Marble daily night lights (VNP46A2), not one of the datasets. */
export const DAILY_APP = 'black-marble-daily' as const;
type AppId = DatasetId | MonthlyId | typeof DAILY_APP;
/** The daily app's source in the Earth Engine catalog. */
export const DAILY_CATALOG = 'https://developers.google.com/earth-engine/datasets/catalog/NASA_VIIRS_002_VNP46A2';
import type { Lang } from './format';

export const GEE_PROJECT = 'carlos-mendez';
export const geeAppName = (ds: AppId) => `ntl4bolivia-${ds}`;
export const geeAppUrl = (ds: AppId, lang: Lang = 'en') =>
  `https://${GEE_PROJECT}.projects.earthengine.app/view/${geeAppName(ds)}${lang === 'es' ? '#lang=es' : ''}`;
export const geeScriptUrl = (ds: AppId) => `https://github.com/quarcs-lab/ntl4bolivia/blob/main/gee-apps/${ds}.js`;
export const GEE_FOLDER = 'https://github.com/quarcs-lab/ntl4bolivia/tree/main/gee-apps';
