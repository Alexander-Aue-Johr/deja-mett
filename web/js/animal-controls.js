/** Animal filter markup. Selection and URL state remain in app.js. */
import {DE, escapeHTML as h, norm} from './model.js';
import {ANIMAL_SCHEME, ANIMAL_VIEW_LABELS, selectedAnimalClasses} from './animal-model.js';
import {taxonomySearchText} from './taxonomy-labels.js';

export function renderAnimalFacets({view, hierarchy, fields, active}) {
  const views = Object.entries(ANIMAL_VIEW_LABELS).map(([value, label]) => `
    <button type="button" data-animal-view="${value}" aria-pressed="${view === value}">${h(label)}</button>
  `).join('');
  return `<div class="classification-facets animal-facets" data-class-facets="${ANIMAL_SCHEME}">
    <fieldset class="animal-view"><legend>Tierbezug</legend>
      <div role="group" aria-label="Art des Tierbezugs">${views}</div>
    </fieldset>
    ${hierarchy}
    <details class="animal-facet-details" ${active ? 'open' : ''}>
      <summary>Weitere Tierfilter${active ? ' · Auswahl aktiv' : ''}</summary>
      ${fields || '<p class="help">Aktuell keine zusätzlichen unterscheidbaren Werte.</p>'}
    </details>
    <p class="help">Mehrere Werte pro Feld: ODER. Verschiedene Felder müssen im selben Belegzusammenhang passen.</p>
  </div>`;
}

function animalOption(definition, selected, language) {
  const {id, code, label, count} = definition;
  const checked = selected.includes(id);
  const indent = Math.min(definition.depth || 0, 4) * 8;
  return `<button type="button" role="option" data-select-class="${ANIMAL_SCHEME}"
      data-class-value="${h(id)}" data-class-search="${h(norm(taxonomySearchText(definition)))}"
      class="${count === 0 ? 'zero-count' : ''}" aria-selected="${checked}">
    <span class="animal-selection-mark" aria-hidden="true">${checked ? '✓' : ''}</span>
    <span class="classification-option-text" lang="${language}" style="padding-left:${indent}px">
      <strong>${h(code)}</strong> · ${h(label)}
    </span>
    <span class="classification-count" aria-label="${count} Maßnahmen">${DE.format(count)}</span>
  </button>`;
}

export function renderAnimalPicker({state, definitions, language, languageToggle, hierarchyGlyph, facets}) {
  const scheme = ANIMAL_SCHEME;
  const selected = selectedAnimalClasses(state[scheme]);
  const chosen = definitions.filter(row => selected.includes(row.id) || selected.includes(row.code));
  let caption = 'Alle Tierkategorien';
  if (chosen.length === 1) caption = chosen[0].code + ' · ' + chosen[0].label;
  else if (chosen.length) caption = chosen.length + ' Tierkategorien ausgewählt';
  const options = definitions.map(row => animalOption(row, selected, language)).join('');
  const nativeOptions = definitions.map(row => `
    <option value="${h(row.id)}" ${selected.includes(row.id) ? 'selected' : ''}>${h(row.code + ' · ' + row.label)}</option>
  `).join('');

  return `<div class="classification-picker animal-picker" data-class-picker="${scheme}">
    <div class="classification-picker-head">
      <span id="picker-label-${scheme}">Eurostat – Tierkategorien</span>
      <div class="classification-picker-actions">${languageToggle}
        <button type="button" data-open-taxonomy="${scheme}" title="Vollständiger Tieratlas · 2D / 3D"
            aria-label="Eurostat-Tieratlas öffnen">${hierarchyGlyph}</button>
      </div>
    </div>
    <select class="classification-native" multiple data-filter="${scheme}" tabindex="-1" aria-hidden="true">${nativeOptions}</select>
    <details>
      <summary aria-labelledby="picker-label-${scheme}">
        <span lang="${language}">${h(caption)}</span><span class="classification-count">${chosen.length || ''}</span>
      </summary>
      <input class="class-search" type="search" data-search-class="${scheme}" aria-label="Eurostat-Tierkategorien durchsuchen"
          placeholder="Code / Tier · Deutsch & English …">
      <p class="help animal-picker-help">Mehrfachauswahl: ausgewählte Klassen gelten als ODER.</p>
      <div class="classification-options" role="listbox" aria-multiselectable="true" aria-labelledby="picker-label-${scheme}">
        <button type="button" role="option" data-select-class="${scheme}" data-class-value="" aria-selected="${!selected.length}">
          <span class="classification-option-text">Klassenauswahl aufheben</span>
        </button>
        ${options}
      </div>
    </details>
  </div>${facets}`;
}
