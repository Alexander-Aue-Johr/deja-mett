/** Runtime tests consume the same build projection as the browser.
 * Canonical-file tests still read data/ directly. Run the Python build first.
 */
import {readFileSync} from 'node:fs';

export function readCatalogue(){
 return JSON.parse(readFileSync(new URL('../../web/data/catalog.json',import.meta.url),'utf8'));
}
